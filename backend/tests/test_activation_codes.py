import re
import secrets
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from urllib.parse import urlsplit

import pytest
from django.contrib.auth import get_user_model
from django.core import mail
from django.db import close_old_connections
from django.test import Client
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.billing import accounts
from apps.billing.activation import FORMAT, digest_code
from apps.billing.jobs import send_account_email
from apps.billing.management.commands.run_billing import Command
from apps.billing.models import (
    AccountEmail,
    ActivationCode,
    OwnerRegistration,
    Payment,
    Subscription,
)
from apps.commerce.models import PhysicalOrder, UnitActivation
from apps.identity.models import PlatformAuditEvent, PlatformOperator
from apps.orders.models import OrderItem, ServiceSession
from apps.organizations.models import Company
from tests.test_identity import complete_mfa, owner_client, pin_client
from tests.test_saas_billing import API, post
from tests.test_settlement import command, receipt

REGISTER = "/auth/register/"
CODES = "/platform/activation-codes/"


@pytest.fixture(autouse=True)
def code_mode(settings):
    settings.REGISTRATION_MODE = "ACTIVATION_CODE"
    settings.SAAS_SELF_SERVICE_ENABLED = False
    settings.SAAS_TERMS_VERSION = "test-terms"
    settings.SAAS_PRIVACY_VERSION = "test-privacy"


def operator(role="ADMIN"):
    password = secrets.token_urlsafe(32)
    user = get_user_model().objects.create_user(username=uuid.uuid4().hex, password=password)
    PlatformOperator.objects.create(user=user, role=role)
    client = Client(enforce_csrf_checks=True)
    login = post(client, "/platform/login/", {"username": user.username, "password": password})
    assert login.status_code == 200
    complete_mfa(client, login, realm="platform")
    return client


def generate(admin, quantity=1, **kwargs):
    response = post(admin, CODES, {"quantity": quantity, **kwargs})
    assert response.status_code == 201, response.content
    assert response["Cache-Control"] == "no-store"
    return response.json()["codes"]


def registration(code, *, email="merchant@example.test", **company):
    password = secrets.token_urlsafe(32)
    return {
        "activation_code": code, "email": email, "password": password,
        "confirmation": password, "accepted": True,
        "company": {
            "name": "Restaurante", "unit_name": "Centro", "owner_name": "Responsável",
            "city": "São Paulo", "state": "SP", "mode": "TABLE", "phone": "11912341234",
            **company,
        },
    }


@pytest.mark.django_db
def test_global_management_filters_and_never_reveals_plaintext(identity_data):
    admin = operator()
    assert admin.get(API + "/platform/me/").json()["activation_code"] is True
    for client in (Client(enforce_csrf_checks=True), owner_client(identity_data), pin_client(), operator("FINANCE")):
        assert client.get(API + CODES).status_code in {401, 403}
        assert post(client, CODES, {"quantity": 1}).status_code in {401, 403}
    assert admin.post(API + CODES, {"quantity": 1}, content_type="application/json").status_code == 403
    batch = generate(admin, 3, notes="Piloto")
    values = {entry["code"] for entry in batch}
    assert len(values) == 3 and all(re.fullmatch(FORMAT, code) for code in values)
    for item in batch:
        row = ActivationCode.objects.get(pk=item["id"])
        assert row.digest == digest_code(item["code"]) and row.suffix == item["code"][-4:]
    assert PlatformAuditEvent.objects.filter(action="ACTIVATION_CODE_CREATED").count() == 3
    revocation = CODES + batch[0]["id"] + "/revoke/"
    assert post(admin, revocation, {}).status_code == 204
    assert post(admin, revocation, {}).status_code == 204
    assert PlatformAuditEvent.objects.filter(action="ACTIVATION_CODE_REVOKED").count() == 1
    ActivationCode.objects.filter(pk=batch[1]["id"]).update(expires_at=timezone.now() - timedelta(seconds=1))
    records = admin.get(API + CODES + "?status=EXPIRED")
    assert records.json()["counts"] == {"total": 3, "AVAILABLE": 1, "USED": 0, "EXPIRED": 1, "REVOKED": 1}
    assert records.json()["results"][0]["id"] == batch[1]["id"]
    assert records.json()["results"][0]["notes"] == "Piloto"
    assert all(code not in records.content.decode() for code in values)
    assert "digest" not in records.content.decode()


@pytest.mark.django_db
def test_registration_refuses_unavailable_codes_and_throttles_validation():
    client = Client(enforce_csrf_checks=True)
    assert client.get(API + REGISTER).json() == {"available": True, "activation_code": True}
    admin = operator()
    expired, revoked = generate(admin, 2, expires_at=(timezone.now() + timedelta(hours=1)).isoformat())
    ActivationCode.objects.filter(pk=expired["id"]).update(expires_at=timezone.now())
    assert post(admin, CODES + revoked["id"] + "/revoke/", {}).status_code == 204
    cases = ["bad", "TS-AAAA-BBBB-CCCC-DDDD", expired["code"], revoked["code"]]
    for index, code in enumerate(cases):
        denied = post(client, REGISTER, registration(code, email=f"denied-{index}@example.test"))
        assert denied.status_code == 400, denied.content
        assert "não está disponível" in str(denied.json()["error"]["fields"]["activation_code"])
    missing = registration(revoked["code"])
    del missing["activation_code"]
    assert post(client, REGISTER, missing).status_code == 400
    for _ in range(3):
        assert post(client, REGISTER, missing).status_code == 400
    assert post(client, REGISTER, missing).status_code == 429
    assert not OwnerRegistration.objects.exists()


@pytest.mark.django_db
def test_code_is_rolled_back_after_provisioning_and_routes_stay_closed(monkeypatch):
    admin = operator()
    item = generate(admin)[0]
    client = Client(enforce_csrf_checks=True)
    assert post(client, "/onboarding/company/", {}).status_code == 404
    assert post(client, "/auth/google/resume/", {}).status_code == 403
    for route in ("/billing/webhooks/asaas/", "/commerce/webhooks/melhor-envio/", "/commerce/orders/",
                  "/billing/checkouts/", "/commerce/quotes/", "/billing/subscription/"):
        assert post(client, route, {}).status_code == 404
    command = Command()
    monkeypatch.setattr(command, "run_commerce", lambda _: pytest.fail("Commercial worker ran"))
    command.run()
    provision = accounts.provision_owner

    def fail_after_creation(owner, data):
        provision(owner, data)
        raise ValidationError("Falha após criar a unidade.")

    monkeypatch.setattr(accounts, "provision_owner", fail_after_creation)
    response = post(client, REGISTER, registration(item["code"]))
    assert response.status_code == 400
    assert not OwnerRegistration.objects.exists()
    assert not Company.objects.exists()
    assert ActivationCode.objects.get(pk=item["id"]).used_at is None


@pytest.mark.django_db(transaction=True)
def test_concurrent_redemption_creates_exactly_one_company():
    item = generate(operator())[0]
    barrier = Barrier(2, timeout=10)

    def redeem(index):
        close_old_connections()
        try:
            client = Client(enforce_csrf_checks=True, REMOTE_ADDR=f"192.0.2.{index + 1}")
            barrier.wait()
            return post(client, REGISTER, registration(item["code"], email=f"race-{index}@example.test")).status_code
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(redeem, range(2))) == [201, 400]
    code = ActivationCode.objects.get(pk=item["id"])
    assert code.company.units.count() == 1
    assert OwnerRegistration.objects.count() == 1


@pytest.mark.django_db
def test_owner_operates_without_billing_or_delivery(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    platform = operator()
    item = generate(platform)[0]
    admin = Client(enforce_csrf_checks=True)
    customer = Client(enforce_csrf_checks=True)
    payload = registration(item["code"])
    response = post(admin, REGISTER, payload)
    assert response.status_code == 201, response.content
    assert response.json()["mfa_required"] is True
    complete_mfa(admin, response)
    owner = OwnerRegistration.objects.get(email=payload["email"])
    code = ActivationCode.objects.get(pk=item["id"])
    assert code.company_id == owner.company_id and code.used_by_id == owner.user_id
    assert owner.verified_at is None and owner.user.is_active
    assert not owner.user.is_staff and not owner.user.is_superuser
    assert owner.terms_version == "test-terms" and owner.privacy_version == "test-privacy"
    assert post(admin, REGISTER, registration(item["code"], email="replay@example.test")).status_code == 400
    assert post(platform, CODES + item["id"] + "/revoke/", {}).status_code == 409
    assert platform.get(API + CODES + "?status=USED").json()["results"][0]["used_by"] == owner.email
    assert admin.get(API + "/staff/me/").json()["operation_access"] is True
    assert post(admin, "/staff/logout/", {}).status_code == 204
    credentials = {"email": owner.email, "password": payload["password"]}
    complete_mfa(admin, post(admin, "/auth/login/", credentials))
    send_account_email(AccountEmail.objects.get(owner=owner, kind="verify").pk)
    verification = urlsplit(mail.outbox[-1].body.splitlines()[2]).fragment.removeprefix("token=")
    assert post(admin, "/auth/verify-email/", {"token": verification}).status_code == 204
    assert post(admin, "/auth/password/recovery/", {"email": owner.email}).status_code == 202

    def create(route, data):
        result = post(admin, route, data)
        assert result.status_code == 201, result.content
        return result.json()["id"]

    create("/onboarding/units/", {"name": "Filial"})
    assert len(admin.get(API + "/auth/contexts/").json()) == 2
    assert post(admin, "/onboarding/complete/", {}).status_code == 400
    menu = create("/admin/menus/", {"name": "Cardápio"})
    category = create("/admin/categories/", {"name": "Pratos", "menu": menu})
    sector = create("/admin/sectors/", {"name": "Cozinha"})
    product = create("/admin/products/", {
        "name": "Prato", "base_price": "24.70", "category": category, "production_sector": sector,
    })
    point_id = create("/admin/service-points/", {
        "type": "TABLE", "number": 1, "menu": menu, "idempotency_key": str(uuid.uuid4()),
    })
    point = owner.company.units.get(name="Centro").servicepoint_set.get(pk=point_id)
    assert admin.get(API + f"/admin/service-points/{point.pk}/qr/").status_code == 200
    assert post(admin, "/admin/service-shift/", {"action": "OPEN", "expected_id": None}).status_code == 200
    nfc = post(admin, f"/admin/service-points/{point.pk}/nfc-authorize/", {
        "action": "WRITE", "expected_version": point.token_version,
    })
    assert nfc.status_code == 200, nfc.content
    token = urlsplit(nfc.json()["url"]).path.split("/")[-1]
    access = post(customer, "/public/access/", {"public_token": token})
    assert access.status_code == 200, access.content
    assert access.json()["point"]["id"] == str(point.pk)
    first = post(admin, "/onboarding/complete/", {})
    assert first.status_code == 200, first.content
    assert first.json() == post(admin, "/onboarding/complete/", {}).json()
    order = {"idempotency_key": str(uuid.uuid4()), "items": [
        {"product_id": product, "quantity": 1, "option_ids": [], "participant_name": "Cliente"},
    ]}
    ordered = post(customer, "/public/orders/", order)
    assert ordered.status_code == 201, ordered.content
    assert post(customer, "/public/orders/", order).json() == ordered.json()
    session = ServiceSession.objects.get(pk=ordered.json()["batch"]["session_id"])
    item_row = OrderItem.objects.get(batch__session=session)
    states = ["NEW", "ACCEPTED", "PREPARING", "READY", "DELIVERING", "DELIVERED"]
    for before, after in zip(states[:-1], states[1:], strict=True):
        status = post(admin, f"/staff/items/{item_row.pk}/status/", {
            "expected_status": before, "status": after, "idempotency_key": str(uuid.uuid4()),
        })
        assert status.status_code == 200, status.content
    assert receipt(admin, session, point, "24.70").status_code == 200
    assert post(admin, f"/staff/sessions/{session.pk}/close/", command(session)).status_code == 200
    for model in (Subscription, Payment, PhysicalOrder, UnitActivation):
        assert not model.objects.exists()
