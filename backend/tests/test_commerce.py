import base64
import hmac
import json
import secrets
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.db import close_old_connections, transaction
from django.test import Client, RequestFactory
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.access.services import active_device, cipher, digest, exchange
from apps.billing import asaas, reconcile
from apps.billing.entitlements import company_has_financial_access, require_operation
from apps.billing.models import BillingCustomer, Plan, PlanChangeRequest, Subscription, WebhookEvent
from apps.billing.webhooks import process_event
from apps.commerce import logistics, payments, services, shipping
from apps.commerce.models import (
    CommercialSettings,
    PhysicalOrder,
    ServiceCase,
    Shipment,
    ShippingConnection,
    ShippingEvent,
    Tag,
    UnitActivation,
)
from apps.identity.models import MfaCredential, PlatformOperator
from apps.organizations.models import Unit
from common.idempotency import Conflict
from tests.test_access import approve_request
from tests.test_saas_billing import managed, post, sandbox, verified_owner  # noqa: F401

pytestmark = pytest.mark.django_db

ADDRESS = {
    "name": "Destinatário Teste",
    "phone": "11912341234",
    "email": "test@example.test",
    "postal_code": "01018020",
    "address": "Rua Teste",
    "number": "1",
    "district": "Centro",
    "complement": "",
    "city": "São Paulo",
    "state_abbr": "SP",
    "country_id": "BR",
    "company_document": "00000000000191",
}


@pytest.fixture
def commercial(settings, managed):  # noqa: F811
    settings.TAPSERVE_PHYSICAL_CHECKOUT_ENABLED = True
    return managed


@pytest.fixture
def rep():
    return PlatformOperator.objects.create(
        user=get_user_model().objects.create_user(username="rep"),
        role="REPRESENTATIVE",
    )


def payload(unit, code, **fields):
    return {
        "key": uuid.uuid4(),
        "channel": "REPRESENTATIVE",
        "units": [{"unit": unit.pk, "quantity": 2}],
        "representative_code": code,
        "plan": "COMMERCIAL",
        "method": "PIX",
        "tax_id": "00000000000",
        "extra_blocks": 1,
        "accepted": True,
        **fields,
    }


def tag(shipment, point, state=Tag.State.NUMBERED):
    token = secrets.token_urlsafe(32)
    point.access_enabled = True
    point.save(update_fields=["access_enabled"])
    return Tag.objects.create(
        code=secrets.token_hex(8),
        batch="test",
        point=point,
        shipment=shipment,
        state=state,
        token_digest=digest(token),
        token_ciphertext=cipher().encrypt(token.encode()),
    ), token


def ready(shipment, *, online=False):
    shipment.representative_delivered_at = timezone.now()
    shipment.save(update_fields=["representative_delivered_at"])
    result = []
    for point in shipment.unit.servicepoint_set.order_by("number")[: shipment.quantity]:
        result.append(tag(shipment, point, Tag.State.PACKED if online else Tag.State.NUMBERED))
    return result


@pytest.mark.usefixtures("sandbox")
def test_activation_mode_keeps_existing_nfc_without_commercial_clearance(commercial, rep, settings):
    unit, owner = commercial
    _, invite = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, invite))
    shipment = order.shipments.get(unit=unit)
    point = unit.servicepoint_set.order_by("number").first()
    attached, token = tag(shipment, point)
    with pytest.raises(PermissionDenied):
        require_operation(unit.company_id, unit_id=unit.pk)

    settings.REGISTRATION_MODE = "ACTIVATION_CODE"
    require_operation(unit.company_id, unit_id=unit.pk)
    request = RequestFactory().post("/api/v1/public/access/")
    request.session = {"tapserve_browser_nonce": "legacy-nfc-client"}
    device, capability = exchange(request, token)
    assert active_device(capability).pk == device.pk and device.tag_id == attached.pk
    assert not UnitActivation.objects.filter(unit=unit).exists()
    services.revoke_tag(attached, "LOST")
    assert active_device(capability) is None


def test_commercial_plans_and_contracted_capacity(commercial, rep):
    unit, owner = commercial
    values = set(
        Plan.objects.filter(pk__in=services.PLANS).values_list(
            "name",
            "monthly_cents",
            "unit_limit",
            "table_limit",
        )
    )
    assert values == {
        ("Inicial", 15990, 1, 60),
        ("Comercial", 22990, 5, 250),
        ("Profissional", 44990, 15, 825),
    }
    _, raw = services.issue_code(rep)
    with pytest.raises(Conflict, match="contrato comercial vigente"):
        services.create_order(owner, payload(unit, raw), additional=True)
    with pytest.raises(ValidationError):
        services.create_order(owner, payload(unit, raw, plan="INITIAL"))
    with pytest.raises(ValidationError):
        services.create_order(owner, payload(unit, raw, units=[{"unit": unit.pk, "quantity": 271}]))
    row = services.create_order(owner, payload(unit, raw))
    assert row.contract.subscription.monthly_cents == 28980
    assert row.plate_cents is None and row.total_cents is None and row.freight_cents == 0
    assert row.contract.subscription.status == "PENDING_ACTIVATION"


def test_code_reservation_expires_and_cannot_cross_company(commercial, rep):
    unit, owner = commercial
    row, raw = services.issue_code(rep)
    assert (
        timedelta(minutes=14, seconds=59)
        <= row.expires_at - timezone.now()
        <= timedelta(minutes=15)
    )
    other = Unit.objects.exclude(company=unit.company).get()
    key = uuid.uuid4()
    with transaction.atomic():
        services.reserve_code(unit.company, key, raw)
        with pytest.raises(ValidationError):
            services.reserve_code(other.company, key, raw)
    type(row).objects.filter(pk=row.pk).update(expires_at=timezone.now() - timedelta(minutes=1))
    request = payload(unit, raw, key=key)
    order = services.create_order(owner, request)
    assert services.create_order(owner, request).pk == order.pk
    with pytest.raises(Conflict):
        services.create_order(owner, {**request, "extra_blocks": 2})
    row.refresh_from_db()
    assert row.state == "USED" and row.digest != raw
    another, raw = services.issue_code(rep)
    type(another).objects.filter(pk=another.pk).update(expires_at=timezone.now())
    services.expire_codes(timezone.now())
    with transaction.atomic(), pytest.raises(ValidationError):
        services.reserve_code(unit.company, uuid.uuid4(), raw)


def test_representative_cannot_access_finance_or_other_operator_codes(commercial, rep):
    unit, owner = commercial
    _, raw = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, raw))
    other_rep = PlatformOperator.objects.create(
        user=get_user_model().objects.create_user(username="other_rep"),
        role="REPRESENTATIVE",
    )
    other_code, _ = services.issue_code(other_rep)
    client = Client(enforce_csrf_checks=True)
    credential = MfaCredential.objects.create(user=rep.user, confirmed_at=timezone.now())
    client.force_login(rep.user)
    session = client.session
    session.update(
        {
            "tapserve_platform": True,
            "platform_issued_at": int(time.time()),
            "platform_seen_at": int(time.time()),
            "tapserve_mfa_version": credential.version,
        }
    )
    session.save()
    assert client.get("/api/v1/platform/me/").json()["role"] == "REPRESENTATIVE"
    assert client.get("/api/v1/platform/companies/").status_code == 403
    assert client.get("/api/v1/platform/commerce/settings/").status_code == 403
    denied = post(
        client,
        f"/platform/commerce/orders/{order.pk}/finance/",
        {"action": "BONIFY", "reason": "teste"},
    )
    assert denied.status_code == 403
    assert post(client, f"/platform/commerce/codes/{other_code.pk}/revoke/", {}).status_code == 404
    assert (
        client.get(f"/api/v1/platform/commerce/orders/{order.pk}/").json()["checkout_url"] is None
    )


def test_online_quote_and_financial_snapshot(commercial, rep, settings, monkeypatch):
    unit, owner = commercial
    settings.MELHOR_ENVIO_CLIENT_ID = "test"
    monkeypatch.setattr(shipping, "connected", lambda: True)
    request = payload(unit, "", channel="SHIPPING", payment_method="PIX")
    del request["representative_code"]
    with pytest.raises(shipping.ShippingUnavailable):
        services.create_order(owner, request)
    config = CommercialSettings.objects.create(
        plate_cents=1279,
        sender=ADDRESS,
        package={
            "height": 10,
            "width": 12,
            "length": 18,
            "tare_grams": 100,
            "plate_grams": 25,
            "capacity": 20,
        },
        services=[1],
    )

    def fake(method, path, body):
        assert method == "POST" and path == "/shipment/calculate"
        assert body["volumes"][0]["insurance"] == 25.58
        assert body["volumes"][0]["weight"] == 0.15
        return [
            {
                "id": 1,
                "name": "Envio teste",
                "custom_price": "17.23",
                "delivery_time": 3,
                "packages": [
                    {"dimensions": {"height": 10, "width": 12, "length": 18}, "weight": "0.15"}
                ],
            }
        ]

    monkeypatch.setattr(shipping, "api", fake)
    quote = services.make_quotes(unit, ADDRESS, 2)[0]
    request["units"][0].update(address=ADDRESS, quote=quote.pk)
    order = services.create_order(owner, request)
    assert (order.plate_cents, order.freight_cents, order.total_cents) == (1279, 1723, 4281)
    config.plate_cents = 1700
    config.save(update_fields=["plate_cents"])
    assert services.create_order(owner, request).plate_cents == 1279
    assert not company_has_financial_access(unit.company_id)
    assert order.contract.subscription.external_id is None


@pytest.mark.usefixtures("sandbox")
def test_activation_billing_anchor_and_capability_revocation(commercial, rep, monkeypatch):
    unit, owner = commercial
    other = unit.company.units.exclude(pk=unit.pk).get()
    _, raw = services.issue_code(rep)
    data = payload(
        unit, raw, units=[{"unit": unit.pk, "quantity": 2}, {"unit": other.pk, "quantity": 2}]
    )
    order = services.create_order(owner, data)
    first, second = (order.shipments.get(unit=current) for current in (unit, other))
    rows = ready(first)
    ready(second)
    with pytest.raises(Conflict):
        services.activate(first.pk, "MANUAL", owner)
    PhysicalOrder.objects.filter(pk=order.pk).update(financial_state="BONIFIED")
    assert company_has_financial_access(unit.company_id)
    with pytest.raises(PermissionDenied):
        require_operation(unit.company_id, unit_id=unit.pk)
    activation = services.activate(first.pk, "MANUAL", owner)
    assert services.activate(first.pk, "MANUAL", owner).pk == activation.pk
    contract = order.contract
    contract.refresh_from_db()
    anchor = contract.first_due
    assert anchor == reconcile.next_month(
        timezone.localdate(activation.activated_at, reconcile.ZONE)
    )
    assert UnitActivation.objects.count() == 1
    assert services.activate(second.pk, "MANUAL", owner).unit_id == other.pk
    contract.refresh_from_db()
    assert contract.first_due == anchor and Subscription.objects.count() == 1
    with pytest.raises(PermissionDenied):
        require_operation(unit.company_id, unit_id=unit.pk)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_physical")
    calls = []

    def provider(method, path, body=None, **params):
        calls.append((method, path))
        if method == "GET":
            return {"data": []}
        assert path == "/subscriptions" and body["nextDueDate"] == anchor.isoformat()
        assert body["pixAutomaticAuthorizationMode"] == "DISABLED"
        return {**body, "id": "sub_physical", "status": "ACTIVE"}

    monkeypatch.setattr(asaas, "api", provider)
    payments.provision(contract)
    payments.provision(contract)
    assert calls.count(("POST", "/subscriptions")) == 1
    require_operation(unit.company_id, unit_id=unit.pk)
    request = RequestFactory().post("/api/v1/public/access/", REMOTE_ADDR="127.0.0.1")
    request.session = {"tapserve_browser_nonce": "nfc-client"}
    attached, token = rows[0]
    device, capability = exchange(request, token)
    assert active_device(capability).pk == device.pk and device.tag_id == attached.pk
    request.session = {"tapserve_browser_nonce": "qr-client"}
    qr_token = cipher().decrypt(bytes(attached.point.token_ciphertext)).decode()
    admission, _ = exchange(request, qr_token)
    approve_request(admission.pk)
    qr_device, qr_capability = exchange(request, qr_token)
    assert qr_device.point_id == device.point_id and qr_device.tag_id is None
    services.revoke_tag(attached, "LOST")
    assert active_device(capability) is None
    assert active_device(qr_capability).pk == qr_device.pk
    with pytest.raises(NotFound):
        exchange(request, token)


@pytest.mark.usefixtures("sandbox")
def test_authenticated_duplicate_webhook_confirms_only_physical_payment(
    commercial,
    rep,
    settings,
    monkeypatch,
):
    unit, owner = commercial
    CommercialSettings.objects.create(plate_cents=1299)
    _, raw = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, raw))
    PhysicalOrder.objects.filter(pk=order.pk).update(payment_method="PIX", financial_state="OPEN")
    BillingCustomer.objects.create(company=unit.company, external_id="cus_physical")
    reference = payments.ORDER_PREFIX + str(order.pk)
    incoming = {
        "id": "evt_physical",
        "event": "PAYMENT_RECEIVED",
        "payment": {"id": "pay_physical", "externalReference": reference},
    }
    monkeypatch.setattr(
        asaas,
        "api",
        lambda *args, **kwargs: {
            "id": "pay_physical",
            "externalReference": reference,
            "value": "25.98",
            "status": "RECEIVED",
            "billingType": "PIX",
            "customer": "cus_physical",
        },
    )
    client = Client(enforce_csrf_checks=True)
    target = "/api/v1/billing/webhooks/asaas/"
    assert client.post(target, incoming, content_type="application/json").status_code == 403
    for _ in range(2):
        assert (
            client.post(
                target,
                incoming,
                content_type="application/json",
                HTTP_ASAAS_ACCESS_TOKEN=settings.ASAAS_WEBHOOK_TOKEN,
            ).status_code
            == 200
        )
    record = WebhookEvent.objects.get()
    process_event(record.pk)
    process_event(record.pk)
    order.refresh_from_db()
    assert order.financial_state == "PAID" and order.payment_id == "pay_physical"
    assert not UnitActivation.objects.exists()
    assert order.contract.subscription.external_id is None


def test_melhor_envio_requires_signature_and_provider_delivery(
    commercial, rep, settings, monkeypatch
):
    unit, owner = commercial
    settings.PUBLIC_APP_ORIGIN = "https://testserver"
    settings.MELHOR_ENVIO_REDIRECT_URI = settings.PUBLIC_APP_ORIGIN + shipping.CALLBACK
    settings.MELHOR_ENVIO_CLIENT_ID = "test"
    settings.MELHOR_ENVIO_CLIENT_SECRET = secrets.token_urlsafe(24)
    settings.MELHOR_ENVIO_CONTACT_EMAIL = "support@example.test"
    _, raw = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, raw))
    PhysicalOrder.objects.filter(pk=order.pk).update(channel="SHIPPING", financial_state="PAID")
    order.refresh_from_db()
    row = order.shipments.get()
    row.external_id = uuid.uuid4()
    row.quote = {
        "environment": settings.MELHOR_ENVIO_ENVIRONMENT,
        "client_id": settings.MELHOR_ENVIO_CLIENT_ID,
    }
    row.save(update_fields=["external_id", "quote"])
    ready(row, online=True)
    request = {
        "event": "order.delivered",
        "data": {"id": str(row.external_id), "status": "delivered"},
    }
    raw = json.dumps(request).encode()
    signature = base64.b64encode(
        hmac.digest(settings.MELHOR_ENVIO_CLIENT_SECRET.encode(), raw, "sha256")
    ).decode()
    url = "/api/v1/commerce/webhooks/melhor-envio/"
    client = Client(enforce_csrf_checks=True)
    assert client.post(url, raw, content_type="application/json", secure=True).status_code == 403
    assert (
        client.post(
            url,
            raw + b" ",
            content_type="application/json",
            secure=True,
            HTTP_X_ME_SIGNATURE=signature,
        ).status_code
        == 403
    )
    for _ in range(2):
        assert (
            client.post(
                url,
                raw,
                content_type="application/json",
                secure=True,
                HTTP_X_ME_SIGNATURE=signature,
            ).status_code
            == 200
        )
    monkeypatch.setattr(shipping, "connected", lambda: True)
    current = {"id": str(row.external_id), "status": "posted"}
    monkeypatch.setattr(shipping, "api", lambda *args: current)
    event = ShippingEvent.objects.get()
    logistics.process_event(event.pk)
    assert not UnitActivation.objects.exists()
    current.update(status="delivered", delivered_at=timezone.now().isoformat())
    logistics.reconcile_shipment(row)
    logistics.reconcile_shipment(row)
    assert UnitActivation.objects.get().unit_id == unit.pk


def test_new_contract_grace_includes_d7_and_financial_recovery(commercial, rep, monkeypatch):
    unit, owner = commercial
    _, code = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, code))
    contract = order.contract
    due = date(2028, 2, 29)
    contract.first_due = due
    contract.save(update_fields=["first_due"])
    sub = contract.subscription
    sub.external_id = "sub_commerce"
    sub.status = "TRIAL_ACTIVE"
    sub.save(update_fields=["external_id", "status"])
    sub.payments.create(
        external_id="pay_recurring", cents=sub.monthly_cents, status="OVERDUE", due_date=due
    )
    monkeypatch.setattr(reconcile, "billing_today", lambda: due + timedelta(days=7))
    reconcile.refresh_state(sub, verified=True)
    assert sub.status == "PAST_DUE"
    monkeypatch.setattr(reconcile, "billing_today", lambda: due + timedelta(days=8))
    reconcile.refresh_state(sub)
    assert sub.status == "PAST_DUE"
    reconcile.refresh_state(sub, verified=True)
    assert sub.status == "SUSPENDED"
    sub.payments.update(status="RECEIVED")
    reconcile.refresh_state(sub, verified=True)
    assert sub.status == "ACTIVE"
    assert reconcile.next_month(date(2028, 1, 31)) == due
    assert reconcile.next_month(date(2026, 12, 31)) == date(2027, 1, 31)
    assert reconcile.next_month(date(2027, 1, 30)) == date(2027, 2, 28)


def test_owner_contract_api_with_mfa_and_retry(commercial, rep):
    unit, owner = commercial
    _, code = services.issue_code(rep)
    me = Client(enforce_csrf_checks=True)
    verified_owner(me, owner)
    one = payload(unit, code)
    one["key"] = str(one["key"])
    one["units"][0]["unit"] = str(unit.pk)
    assert me.get("/api/v1/billing/plans/").json()["plans"][1]["featured"]
    path = "/commerce/orders/"
    first = post(me, path, one)
    assert first.status_code == 201, first.json()
    assert post(me, path, one).json()["id"] == first.json()["id"]
    assert PhysicalOrder.objects.count() == 1


def test_partial_delivery_waits_for_each_parcel(commercial, rep):
    unit, owner = commercial
    _, code = services.issue_code(rep)
    order = services.create_order(
        owner, payload(unit, code, units=[{"unit": unit.pk, "quantity": 4}])
    )
    order.channel, order.financial_state = "SHIPPING", "PAID"
    order.save(update_fields=["channel", "financial_state"])
    first = order.shipments.get()
    first.quantity, first.delivered_at = 2, timezone.now()
    first.save(update_fields=["quantity", "delivered_at"])
    second = Shipment.objects.create(order=order, unit=unit, quantity=2, parcel=2)
    points = list(unit.servicepoint_set.order_by("number"))
    for parcel, plates in ((first, points[:2]), (second, points[2:])):
        for point in plates:
            tag(parcel, point, Tag.State.PACKED)
    assert services.activate(first.pk, "CARRIER") is None
    assert not UnitActivation.objects.exists()
    result = services.activate(second.pk, "MANUAL", owner)
    assert result.unit_id == unit.pk
    first.disputed_at = timezone.now()
    first.save(update_fields=["disputed_at"])
    assert not services.unit_active(unit.pk)


@pytest.mark.django_db(transaction=True)
def test_concurrent_reservation_has_one_winner(commercial, rep):
    unit, _ = commercial
    other = Unit.objects.exclude(company=unit.company).get()
    row, code = services.issue_code(rep)

    def reserve(company_id):
        try:
            from apps.organizations.models import Company

            with transaction.atomic():
                company = Company.objects.select_for_update().get(pk=company_id)
                services.reserve_code(company, uuid.uuid4(), code)
            return True
        except ValidationError:
            return False
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(reserve, [unit.company_id, other.company_id])) == [False, True]
    row.refresh_from_db()
    assert row.state == "RESERVED"


def test_partial_refund_is_confirmed_once_by_provider(commercial, rep, monkeypatch):
    unit, owner = commercial
    CommercialSettings.objects.create(plate_cents=1299)
    _, code = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, code))
    order.payment_method, order.financial_state, order.payment_id = "PIX", "PAID", "pay_refund"
    order.save(update_fields=["payment_method", "financial_state", "payment_id"])
    BillingCustomer.objects.create(company=unit.company, external_id="cus_refund")
    case = ServiceCase.objects.create(
        shipment=order.shipments.get(), kind="RETURN", state="RETURNED"
    )
    provider = {
        "id": order.payment_id,
        "externalReference": payments.ORDER_PREFIX + str(order.pk),
        "value": "25.98",
        "billingType": "PIX",
        "status": "REFUND_IN_PROGRESS",
        "customer": "cus_refund",
    }
    finance = PlatformOperator.objects.create(
        user=get_user_model().objects.create_user(username="finance"),
        role="FINANCE",
    )

    def refund(method, path, body=None):
        assert method == "POST" and path == "/payments/pay_refund/refund"
        assert body["value"] == asaas.money(1299)
        provider["refunds"] = [
            {"description": body["description"], "status": "PENDING", "value": "12.99"}
        ]
        return provider

    monkeypatch.setattr(asaas, "api", refund)
    payments.issue_refund(case, finance, 1299)
    case.refresh_from_db()
    assert case.state == "REFUND_PENDING"
    provider["status"] = "PARTIALLY_REFUNDED"
    provider["refunds"][0]["status"] = "DONE"
    payments.persist_payment(order, provider)
    case.refresh_from_db()
    assert case.state == "REFUNDED"
    with pytest.raises(Conflict):
        payments.issue_refund(case, finance, 1299)


def test_melhor_envio_oauth_refresh_rotates_encrypted_tokens(settings, monkeypatch):
    settings.PUBLIC_APP_ORIGIN = "https://testserver"
    settings.MELHOR_ENVIO_REDIRECT_URI = settings.PUBLIC_APP_ORIGIN + shipping.CALLBACK
    settings.MELHOR_ENVIO_CLIENT_ID = "test"
    settings.MELHOR_ENVIO_CLIENT_SECRET = secrets.token_urlsafe(24)
    settings.MELHOR_ENVIO_CONTACT_EMAIL = "support@example.test"
    calls = []

    def fake(method, path, body=None, *, token=""):
        calls.append((method, path, body, token))
        if path == "/oauth/token":
            assert body["client_secret"] == settings.MELHOR_ENVIO_CLIENT_SECRET
            name = body["grant_type"]
            return {
                "token_type": "Bearer",
                "expires_in": 2_592_000,
                "access_token": name + "-access",
                "refresh_token": name + "-refresh",
            }
        if token == "authorization_code-access":
            raise shipping.ShippingRejected(401)
        return {"status": "posted"}

    monkeypatch.setattr(shipping, "transport", fake)
    shipping.exchange_code("authorization")
    row = ShippingConnection.objects.get()
    assert b"authorization_code-access" not in bytes(row.access)
    assert shipping.api("GET", "/orders/" + uuid.uuid4().hex) == {"status": "posted"}
    assert calls[-2][2]["refresh_token"] == "authorization_code-refresh"
    row.refresh_from_db()
    assert cipher().decrypt(bytes(row.access)) == b"refresh_token-access"


def test_plan_change_updates_only_future_unissued_charges(commercial, rep, monkeypatch):
    unit, owner = commercial
    _, code = services.issue_code(rep)
    order = services.create_order(owner, payload(unit, code))
    contract = order.contract
    today = reconcile.billing_today()
    contract.first_due = today - timedelta(days=5)
    contract.save(update_fields=["first_due"])
    sub = contract.subscription
    sub.external_id, sub.status = "sub_change", "ACTIVE"
    sub.save(update_fields=["external_id", "status"])
    BillingCustomer.objects.create(company=unit.company, external_id="cus_change")
    admin = PlatformOperator.objects.create(
        user=get_user_model().objects.create_user(username="admin")
    )
    change = PlanChangeRequest.objects.create(
        subscription=sub,
        actor=owner,
        target=Plan.objects.get(pk="PROFESSIONAL"),
        requested_blocks=1,
        requested_cents=50980,
        reason="Expansão",
    )
    upcoming = (today + timedelta(days=25)).isoformat()
    remote = {
        "id": sub.external_id,
        "status": "ACTIVE",
        "customer": "cus_change",
        "value": "289.80",
        "nextDueDate": upcoming,
    }
    writes = []

    def provider(method, path, body=None):
        assert path == "/subscriptions/sub_change"
        if method == "PUT":
            assert body == {"value": asaas.money(50980), "updatePendingPayments": False}
            writes.append(body)
            remote["value"] = "509.80"
        return remote

    monkeypatch.setattr(asaas, "api", provider)
    payments.apply_plan_change(change.pk, admin, "Aprovado")
    payments.apply_plan_change(change.pk, admin, "Repetição")
    sub.refresh_from_db()
    change.refresh_from_db()
    assert len(writes) == 1 and sub.monthly_cents == 50980 and sub.plan_id == "PROFESSIONAL"
    assert change.effective_due.isoformat() == upcoming
    assert change.previous_cents == 28980
    previous_charge = {
        "id": "pay_before",
        "value": "289.80",
        "dueDate": contract.first_due.isoformat(),
        "subscription": sub.external_id,
        "customer": "cus_change",
        "billingType": "PIX",
        "status": "RECEIVED",
    }
    reconcile.persist_payment(sub, previous_charge)
    assert sub.payments.get(external_id="pay_before").status == "RECEIVED"
    reconcile.persist_payment(
        sub, {**previous_charge, "id": "pay_after", "value": "509.80", "dueDate": upcoming}
    )
    assert sub.payments.get(external_id="pay_after").status == "RECEIVED"
