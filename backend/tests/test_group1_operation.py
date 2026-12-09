import secrets
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from django.db import connections
from django.test import Client

from apps.access.models import DeviceAccess, DeviceAdmission
from apps.access.platform_nfc import plate_data
from apps.access.services import cipher, digest, point_url
from apps.billing.models import Payment, Plan, Subscription
from apps.billing.reconcile import billing_today
from apps.commerce.models import Tag
from apps.orders.models import ExternalReceipt, OrderBatch, OrderItem, ServiceSession, ServiceShift
from tests.test_access import customer
from tests.test_identity import owner_client, pin_client, post_with_csrf
from tests.test_orders import payload

API = "/api/v1"


def exchange(token, browser=None):
    return post_with_csrf(browser or Client(enforce_csrf_checks=True), API + "/public/access/", {
        "public_token": token,
    })


def shift(owner, action):
    path = API + "/admin/service-shift/"
    current = owner.get(path).json()
    return post_with_csrf(owner, path, {"action": action, "expected_id": current["id"]})


def rotate(owner, point):
    return post_with_csrf(owner, API + f"/admin/service-points/{point.pk}/identifier/", {
        "action": "ROTATE", "confirmed": True, "expected_version": point.token_version,
        "idempotency_key": str(uuid4()), "reason": "Substituição de placa",
    })


@pytest.mark.parametrize("mode", ["COMMERCIAL", "ACTIVATION_CODE"])
def test_shared_identifier_and_legacy_alias_rotate_together(settings, identity_data, point_data, mode):
    settings.REGISTRATION_MODE = mode
    point, token = point_data
    owner = owner_client(identity_data)
    legacy = secrets.token_urlsafe(32)
    tag = Tag.objects.create(
        code="NFC-OLD", point=point, operational_company=point.unit.company,
        state=Tag.State.NUMBERED, token_digest=digest(legacy),
        token_ciphertext=cipher().encrypt(legacy.encode()), legacy_point_version=point.token_version,
    )
    assert plate_data(tag, with_url=True)["url"] == point_url(point)
    qr, nfc = customer(token), customer(legacy)
    assert not DeviceAdmission.objects.exists()
    assert qr.get(API + "/staff/me/").status_code == 401
    assert rotate(owner, point).status_code == 200
    assert qr.get(API + "/public/context/").status_code == 401
    assert nfc.get(API + "/public/context/").status_code == 401
    assert exchange(token).status_code == exchange(legacy).status_code == 404
    point.refresh_from_db()
    tag.refresh_from_db()
    assert plate_data(tag, with_url=True)["url"] == point_url(point)
    assert exchange(point_url(point).rsplit("/", 1)[1]).status_code == 200
    preview = owner.get(API + f"/admin/service-points/{point.pk}/qr/?print=1")
    assert preview.status_code == 200
    assert "img-src data:" in preview["Content-Security-Policy"]


def test_shift_scoped_closure_preserves_only_occupied_devices(identity_data, point_data, catalog_data):
    unit = identity_data[0]
    point, token = point_data
    owner, ordered = owner_client(identity_data), customer(token)
    idle_token = secrets.token_urlsafe(32)
    idle = type(point).objects.create(
        unit=unit, name="Empty", type="COUNTER", token_digest=digest(idle_token),
        token_ciphertext=cipher().encrypt(idle_token.encode()),
    )
    idle_browser = customer(idle_token)
    shift_id = ServiceShift.objects.get(unit=unit).pk
    assert post_with_csrf(pin_client(), API + "/admin/service-shift/", {
        "action": "CLOSE", "expected_id": shift_id,
    }).status_code == 403
    body = payload(catalog_data)
    assert post_with_csrf(ordered, API + "/public/orders/", body).status_code == 201
    session = ServiceSession.objects.get(unit=unit)
    assert shift(owner, "CLOSE").json()["closing_count"] == 1
    assert ServiceShift.objects.exclude(unit=unit).filter(closed_at__isnull=True).count() == 2
    session.refresh_from_db()
    assert session.status == "CLOSING"
    assert idle_browser.get(API + "/public/context/").status_code == 401
    assert DeviceAccess.objects.get(point=idle).revoked_at
    assert exchange(token).status_code == 409
    assert exchange(token, ordered).status_code == 200
    assert ordered.get(API + "/public/session/").json()["ordering_open"] is False
    assert post_with_csrf(ordered, API + "/public/orders/", body).status_code == 201
    assert post_with_csrf(ordered, API + "/public/orders/", payload(catalog_data)).status_code == 409
    call = {"kind": "CHECK", "idempotency_key": str(uuid4())}
    assert post_with_csrf(ordered, API + "/public/service-requests/", call).status_code == 201
    assert shift(owner, "OPEN").json()["open"]
    assert exchange(token).status_code == 409
    assert ServiceSession.objects.count() == OrderBatch.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_direct_access_is_limited(point_data):
    point, token = point_data
    barrier = Barrier(7)

    def enter(_):
        try:
            barrier.wait(timeout=15)
            return exchange(token).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=7) as pool:
        assert sorted(pool.map(enter, range(7))) == [200] * 5 + [409] * 2
    assert DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).count() == 5


@pytest.mark.django_db(transaction=True)
def test_intake_and_shift_close_share_a_serial_order(identity_data, point_data, catalog_data):
    owner, browser = owner_client(identity_data), customer(point_data[1])
    barrier = Barrier(2)

    def send():
        try:
            barrier.wait(timeout=15)
            return post_with_csrf(browser, API + "/public/orders/", payload(catalog_data)).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor() as pool:
        result = pool.submit(send)
        barrier.wait(timeout=15)
        assert shift(owner, "CLOSE").status_code == 200
        assert result.result(timeout=20) in {201, 401, 403, 409}
    assert not ServiceSession.objects.exclude(status="CLOSING").exists()
    assert post_with_csrf(browser, API + "/public/orders/", payload(catalog_data)).status_code in {
        401, 403, 409,
    }
    assert OrderBatch.objects.count() <= 1


def test_suspension_allows_only_existing_operations(identity_data, point_data, catalog_data):
    unit = identity_data[0]
    owner, client = owner_client(identity_data), customer(point_data[1])
    assert post_with_csrf(client, API + "/public/orders/", payload(catalog_data)).status_code == 201
    subscription = Subscription.objects.create(
        company=unit.company, plan=Plan.objects.first(), method="PIX", monthly_cents=1000,
        status=Subscription.Status.SUSPENDED,
    )
    session, item = ServiceSession.objects.get(unit=unit), OrderItem.objects.get()
    assert owner.get(API + "/staff/me/").json()["continuation_only"]
    assert owner.get(API + "/staff/operation/").json()["count"] == 1
    assert exchange(point_data[1]).status_code == 403
    assert shift(owner, "OPEN").status_code == 403
    assert post_with_csrf(client, API + "/public/orders/", payload(catalog_data)).status_code == 403
    prefix = API + f"/staff/sessions/{session.pk}/"
    assert owner.get(prefix + "statement/").status_code == 200
    assert pin_client().get(prefix + "statement/").status_code == 200
    assert post_with_csrf(owner, prefix + "reopen/", {}).status_code == 403
    subscription.provider_inactive = True
    subscription.save(update_fields=["provider_inactive"])
    assert owner.get(prefix + "settlement/").status_code == 403
    subscription.provider_inactive = False
    subscription.save(update_fields=["provider_inactive"])
    contested = Payment.objects.create(
        subscription=subscription, external_id="synthetic-dispute", cents=1000,
        due_date=billing_today(), status="CHARGEBACK_DISPUTE",
    )
    assert owner.get(prefix + "settlement/").status_code == 403
    contested.delete()
    for target in ("ACCEPTED", "PREPARING", "READY", "DELIVERING", "DELIVERED"):
        item.refresh_from_db()
        response = post_with_csrf(owner, API + f"/staff/items/{item.pk}/status/", {
            "status": target, "expected_status": item.status, "idempotency_key": str(uuid4()),
        })
        assert response.status_code == 200, response.content
    session.refresh_from_db()
    receipt = {
        "amount": str(item.line_total), "method": "PIX", "point_id": str(point_data[0].pk),
        "idempotency_key": str(uuid4()), "expected_version": session.version, "reason": "",
    }
    assert post_with_csrf(pin_client(), prefix + "external-receipts/", receipt).status_code == 403
    partial = {**receipt, "amount": "10.00"}
    assert post_with_csrf(owner, prefix + "external-receipts/", partial).status_code == 200
    assert post_with_csrf(owner, prefix + "external-receipts/", partial).status_code == 200
    assert ExternalReceipt.objects.count() == 1
    original = ExternalReceipt.objects.get()
    session.refresh_from_db()
    reversal = {
        "idempotency_key": str(uuid4()), "expected_version": session.version,
        "reason": "Conferência do caixa",
    }
    path = prefix + f"external-receipts/{original.pk}/reverse/"
    assert post_with_csrf(pin_client(), path, reversal).status_code == 403
    assert post_with_csrf(owner, path, reversal).status_code == 200
    assert ExternalReceipt.objects.filter(reverses=original).exists()
    session.refresh_from_db()
    final = {**receipt, "idempotency_key": str(uuid4()), "expected_version": session.version}
    assert post_with_csrf(owner, prefix + "external-receipts/", final).status_code == 200
    session.refresh_from_db()
    assert post_with_csrf(owner, prefix + "close/", {
        "idempotency_key": str(uuid4()), "expected_version": session.version, "reason": "",
    }).status_code == 200
    assert client.get(API + "/public/context/").status_code == 401
    assert not owner.get(API + "/staff/me/").json()["continuation_only"]
    subscription.provider_inactive = True
    subscription.save(update_fields=["provider_inactive"])
    assert owner.get(prefix + "settlement/").status_code == 403
