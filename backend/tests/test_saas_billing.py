import os
import secrets
import time
from datetime import timedelta
from decimal import Decimal
from urllib.parse import urlsplit

import pytest
from django.core import mail
from django.db import transaction
from django.test import Client, override_settings
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.access.models import ServicePoint
from apps.billing import asaas
from apps.billing.entitlements import require_capacity, require_operation
from apps.billing.jobs import cancel_provider, queue_notifications, send_account_email
from apps.billing.models import (
    AccountEmail,
    BillingCustomer,
    BillingNotification,
    CheckoutSession,
    OnboardingProgress,
    OwnerRegistration,
    Payment,
    Plan,
    Subscription,
    WebhookEvent,
)
from apps.billing.reconcile import billing_today, persist_payment, reconcile_subscription
from apps.billing.webhooks import process_event
from apps.identity.mfa import token_cipher, totp
from apps.identity.models import MfaChallenge, MfaCredential

API = "/api/v1"
WEBHOOK = API + "/billing/webhooks/asaas/"
PIX_PNG_FIXTURE = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8+x8AAwMCAO+aSNsAAAAASUVORK5CYII="
)


def post(client, path, payload):
    csrf = client.get(API + "/csrf/").json()["csrf_token"]
    return client.post(API + path, payload, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)


@pytest.fixture
def sandbox(settings):
    settings.ASAAS_ENVIRONMENT = "sandbox"
    settings.ASAAS_API_URL = asaas.BASE
    settings.ASAAS_API_KEY = "$aact_hmlg_" + secrets.token_hex(14)
    settings.ASAAS_WEBHOOK_TOKEN = secrets.token_urlsafe(32)
    return settings.ASAAS_WEBHOOK_TOKEN


@pytest.fixture
def managed(identity_data):
    unit, owner, *_ = identity_data
    OwnerRegistration.objects.create(
        user=owner.user,
        company=unit.company,
        email="billing@example.test",
        name="Owner",
        phone="11912341234",
        terms_version="test",
        privacy_version="test",
        verified_at=timezone.now(),
    )
    OnboardingProgress.objects.create(
        company=unit.company,
        unit=unit,
        city="São Paulo",
        state="SP",
        mode="TABLE",
        initial_tables=1,
        completed_at=timezone.now(),
    )
    return unit, owner


def subscription(unit, *, method="PIX", external_id="sub_billing"):
    return Subscription.objects.create(
        company=unit.company,
        plan=Plan.objects.get(pk="ESSENTIAL"),
        method=method,
        monthly_cents=15990,
        external_id=external_id,
    )


def provider_row(sub, *, external_id="pay_billing", status="CONFIRMED", due=None, value="159.90"):
    return {
        "id": external_id,
        "subscription": sub.external_id,
        "customer": "cus_billing",
        "billingType": "CREDIT_CARD" if sub.method == "CARD" else "PIX",
        "value": Decimal(value),
        "dueDate": (due or billing_today()).isoformat(),
        "status": status,
        "invoiceUrl": "https://sandbox.asaas.com/i/example",
    }


def verified_owner(client, owner):
    credential = MfaCredential.objects.create(user=owner.user, confirmed_at=timezone.now())
    client.force_login(owner.user)
    session = client.session
    session.update(
        {
            "tapserve_staff_id": str(owner.id),
            "tapserve_credential_version": owner.credential_version,
            "tapserve_auth_strength": "password",
            "tapserve_mfa_version": credential.version,
            "tapserve_issued_at": int(time.time()),
            "tapserve_seen_at": int(time.time()),
        }
    )
    session.save()


@pytest.mark.django_db
@override_settings(
    SAAS_SELF_SERVICE_ENABLED=True,
    SAAS_TERMS_VERSION="test-terms",
    SAAS_PRIVACY_VERSION="test-privacy",
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
def test_owner_registration_verification_recovery_provision_and_existing_mfa():
    client = Client(enforce_csrf_checks=True)
    password = secrets.token_urlsafe(24)
    payload = {
        "email": "Proprietario@example.test",
        "password": password,
        "confirmation": password,
        "accepted": True,
    }
    assert (
        client.post(API + "/auth/register/", payload, content_type="application/json").status_code
        == 403
    )
    assert post(client, "/auth/register/", {**payload, "confirmation": "divergente"}).status_code == 400
    assert post(client, "/auth/register/", payload).status_code == 202
    assert (
        post(client, "/auth/register/", {**payload, "email": payload["email"].lower()}).status_code
        == 202
    )
    owner = OwnerRegistration.objects.get()
    assert owner.terms_version == "test-terms" and owner.privacy_version == "test-privacy"
    assert not owner.name and not owner.phone
    assert not owner.user.is_active
    credentials = {"email": owner.email, "password": password}
    assert post(client, "/auth/login/", credentials).json() == {"needs_verification": True}
    assert client.get(API + "/onboarding/company/").status_code == 403
    send_account_email(AccountEmail.objects.filter(kind="verify").first().pk)
    token = urlsplit(mail.outbox[-1].body.splitlines()[2]).fragment.removeprefix("token=")
    stranger = Client(enforce_csrf_checks=True)
    assert post(stranger, "/auth/verify-email/", {"token": token}).status_code == 400
    assert post(client, "/auth/verify-email/", {"token": token}).status_code == 204
    assert post(client, "/auth/verify-email/", {"token": token}).status_code == 400
    assert post(client, "/auth/login/", {"email": owner.email, "password": password}).json() == {
        "needs_company": True
    }
    assert client.get(API + "/staff/me/").status_code == 401
    assert client.get(API + "/onboarding/company/").json() == {"owner_name": "", "phone": ""}
    assert post(client, "/onboarding/logout/", {}).status_code == 204
    assert client.get(API + "/onboarding/company/").status_code == 403
    assert post(client, "/auth/login/", credentials).json() == {"needs_company": True}
    company = {
        "name": "Café",
        "unit_name": "Centro",
        "city": "São Paulo",
        "state": "SP",
        "mode": "BOTH",
        "tables": 2,
    }
    assert post(client, "/onboarding/company/", company).status_code == 400
    company.update(owner_name="Proprietário Teste", phone="+5511912341234")
    assert (
        post(client, "/onboarding/company/", {**company, "phone": "20912341234"}).status_code == 400
    )
    result = post(client, "/onboarding/company/", company)
    assert result.status_code == 201 and result.json()["staff"]["role"] == "OWNER"
    assert not MfaChallenge.objects.exists()
    assert post(client, "/onboarding/company/", company).status_code == 403
    assert client.get(API + "/auth/contexts/").status_code == 200
    assert client.get(API + "/billing/subscription/").json()["subscription"] is None
    assert client.get(API + "/staff/me/").json()["financial_access"] is False
    assert client.get(API + "/admin/service-points/").status_code == 403
    assert client.get(API + "/onboarding/status/").json()["tables"] == 2
    owner.refresh_from_db()
    assert owner.name == company["owner_name"] and owner.phone == company["phone"]
    prepared = list(ServicePoint.objects.filter(unit__company=owner.company).order_by("number"))
    assert [point.label for point in prepared] == ["Mesa 01", "Mesa 02", "Balcão"]
    assert all(not point.access_enabled and len(point.token_digest) == 64 for point in prepared)
    factor = MfaCredential.objects.create(user=owner.user)
    result = post(stranger, "/auth/login/", credentials)
    assert result.status_code == 200
    assert result.json()["staff"]["id"] == str(owner.user.staff_assignments.get().pk)
    assert result.json()["financial_access"] is False
    assert stranger.get(API + "/staff/operation/").status_code == 403
    secret = secrets.token_bytes(20)
    factor.confirmed_at = timezone.now()
    factor.secret_ciphertext = token_cipher().encrypt(secret)
    factor.save(update_fields=["confirmed_at", "secret_ciphertext"])
    assert client.get(API + "/staff/me/").status_code == 401
    result = post(client, "/auth/login/", credentials)
    assert result.json()["mfa_required"] and not result.json()["enrollment_required"]
    assert client.get(API + "/billing/subscription/").status_code == 401
    code = totp(secret).generate(int(time.time())).decode()
    result = post(client, "/staff/mfa/challenge/", {"code": code})
    assert result.status_code == 200 and result.json()["staff"]["role"] == "OWNER"
    assert post(client, "/auth/password/recovery/", {"email": owner.email}).status_code == 202
    send_account_email(AccountEmail.objects.get(kind="reset").pk)
    token = urlsplit(mail.outbox[-1].body.splitlines()[2]).fragment.removeprefix("token=")
    assert (
        post(
            stranger,
            "/auth/password/reset/",
            {"token": token, "password": secrets.token_urlsafe(24)},
        ).status_code
        == 204
    )
    assert client.get(API + "/staff/me/").status_code == 401


@pytest.mark.django_db
def test_webhook_authentication_durable_dedupe_and_whitelist(client, sandbox):
    payload = {
        "id": "evt_123",
        "event": "PAYMENT_CONFIRMED",
        "payment": {
            "id": "pay_example",
            "subscription": "sub_example",
            "creditCard": {"creditCardNumber": "discard"},
        },
    }
    assert client.get(WEBHOOK).status_code == 405
    assert client.post(WEBHOOK, payload, content_type="application/json").status_code == 403
    assert (
        client.post(
            WEBHOOK, payload, content_type="application/json", HTTP_ASAAS_ACCESS_TOKEN="wrong"
        ).status_code
        == 403
    )
    for _ in range(2):
        assert (
            client.post(
                WEBHOOK, payload, content_type="application/json", HTTP_ASAAS_ACCESS_TOKEN=sandbox
            ).status_code
            == 200
        )
    event = WebhookEvent.objects.get()
    assert event.processed_at is None
    assert event.payload == {"payment": {"id": "pay_example", "subscription": "sub_example"}}
    assert (
        client.post(
            WEBHOOK,
            {"id": [], "event": "PAYMENT_CONFIRMED"},
            content_type="application/json",
            HTTP_ASAAS_ACCESS_TOKEN=sandbox,
        ).status_code
        == 400
    )
    assert (
        client.post(
            WEBHOOK,
            " " * (256 * 1024 + 1),
            content_type="application/json",
            HTTP_ASAAS_ACCESS_TOKEN=sandbox,
        ).status_code
        == 413
    )


@pytest.mark.django_db
def test_pix_price_server_side_retry_and_confirmation(client, managed, sandbox, monkeypatch):
    from apps.billing.checkout import create_checkout

    unit, owner = managed
    verified_owner(client, owner)
    calls = []
    raw = {}
    pix = {
        "encodedImage": PIX_PNG_FIXTURE,
        "payload": "PIX-COPIA-E-COLA-FIXTURE-SINTETICA",
        "expirationDate": (billing_today() + timedelta(days=1)).isoformat() + " 23:59:59",
    }

    def api(method, route, body=None, **query):
        calls.append((method, route, body, query))
        if route == "/customers":
            return {"data": []} if method == "GET" else {"id": "cus_billing"}
        if route == "/subscriptions":
            return {"id": "sub_billing"}
        if route == "/subscriptions/sub_billing":
            return {"id": "sub_billing", "customer": "cus_billing"}
        if route == "/subscriptions/sub_billing/payments":
            return {"data": [raw], "hasMore": False}
        if route == "/payments/pay_billing/pixQrCode":
            return pix
        assert route == "/payments/pay_billing"
        return raw

    monkeypatch.setattr(asaas, "api", api)
    args = {"plan": "ESSENTIAL", "method": "PIX", "extra_blocks": 0, "tax_id": "12345678901"}
    with pytest.raises(ValidationError):
        create_checkout(owner, {**args, "plan": "INTERNAL_TEST"})
    attempt = create_checkout(owner, args)
    assert create_checkout(owner, args).pk == attempt.pk
    subscription_calls = [entry for entry in calls if entry[:2] == ("POST", "/subscriptions")]
    assert len(subscription_calls) == 1
    assert subscription_calls[0][2]["pixAutomaticAuthorizationMode"] == "DISABLED"
    assert subscription_calls[0][2]["value"] == Decimal("159.90")
    sub = Subscription.objects.get(company=unit.company)
    assert client.get(API + "/staff/me/").json()["financial_access"] is False
    assert client.get(API + "/admin/menus/").status_code == 403
    assert client.get(API + "/staff/tables/").status_code == 403
    assert client.get(API + "/billing/payments/").status_code == 200
    assert client.get(API + "/billing/subscription/").json()["pix_payment"] is None
    with transaction.atomic(), pytest.raises(PermissionDenied):
        require_operation(unit.company_id)
    raw.update(provider_row(sub, status="PENDING"))
    recovered = post(client, "/billing/subscription/", {}).json()
    assert recovered["financial_access"] is False
    assert recovered["pix_payment"]["cents"] == 15990
    assert recovered["pix_payment"]["due_date"] == raw["dueDate"]
    pix_path = API + f"/billing/payments/{recovered['pix_payment']['id']}/pix/"
    assert Client().get(pix_path).status_code == 401
    for _ in range(2):
        reply = client.get(pix_path)
        assert reply.status_code == 200
        assert set(reply.json()) == {"encodedImage", "payload", "expirationDate"}
        assert reply.json()["payload"] == pix["payload"]
        assert reply.json()["encodedImage"] == PIX_PNG_FIXTURE
        assert reply.json()["expirationDate"].endswith("-03:00")
    assert len([call for call in calls if call[:2] == ("POST", "/subscriptions")]) == 1
    assert client.get(API + "/admin/menus/").status_code == 403

    raw["status"] = "RECEIVED"
    event = {
        "id": "evt_payment",
        "event": "PAYMENT_RECEIVED",
        "payment": {"id": "pay_billing", "subscription": sub.external_id},
    }
    for _ in range(2):
        assert (
            client.post(
                WEBHOOK, event, content_type="application/json", HTTP_ASAAS_ACCESS_TOKEN=sandbox
            ).status_code
            == 200
        )
    sub.refresh_from_db()
    assert sub.status == "PENDING_PAYMENT"
    assert client.get(API + "/staff/me/").json()["financial_access"] is False
    process_event(WebhookEvent.objects.get().pk)
    sub.refresh_from_db()
    assert sub.status == "ACTIVE"
    assert Payment.objects.count() == 1
    assert client.get(pix_path).status_code == 404
    assert client.get(API + "/billing/subscription/").json()["pix_payment"] is None
    assert client.get(API + "/staff/me/").json()["financial_access"] is True
    assert client.get(API + "/admin/menus/").status_code == 200
    assert client.get(API + "/staff/tables/").status_code == 200
    with transaction.atomic():
        require_operation(unit.company_id)


@pytest.mark.django_db
def test_pix_renewal_recovers_overdue_charge_and_handles_bad_qr(
    client, managed, sandbox, monkeypatch
):
    unit, owner = managed
    verified_owner(client, owner)
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    persist_payment(sub, provider_row(sub, due=billing_today() - timedelta(days=32)))
    renewal = provider_row(
        sub, external_id="pay_renewal", due=billing_today() - timedelta(days=2), status="OVERDUE"
    )
    future = provider_row(
        sub, external_id="pay_future", due=billing_today() + timedelta(days=28), status="PENDING"
    )
    qr = {}

    def api(method, path, **query):
        assert method == "GET"
        if path == "/subscriptions/sub_billing":
            return {"id": sub.external_id, "customer": "cus_billing"}
        if path == "/subscriptions/sub_billing/payments":
            return {"data": [future, renewal]}
        assert path == "/payments/pay_renewal/pixQrCode"
        return qr

    monkeypatch.setattr(asaas, "api", api)
    billing = post(client, "/billing/subscription/", {}).json()
    assert billing["subscription"]["status"] == "PAST_DUE"
    assert billing["pix_payment"]["status"] == "OVERDUE"
    assert billing["pix_payment"]["due_date"] == renewal["dueDate"]
    pix_path = API + f"/billing/payments/{billing['pix_payment']['id']}/pix/"
    assert client.get(pix_path).status_code == 503
    qr.update(encodedImage=PIX_PNG_FIXTURE, payload="FIXTURE-SINTETICA-RENOVACAO")
    assert client.get(pix_path).json()["payload"] == qr["payload"]
    renewal["status"] = "RECEIVED"
    Subscription.objects.filter(pk=sub.pk).update(last_polled_at=None)
    updated = post(client, "/billing/subscription/", {}).json()
    assert updated["financial_access"] is True and updated["pix_payment"] is None
    assert client.get(pix_path).status_code == 404
    assert Subscription.objects.count() == 1 and Payment.objects.count() == 3


@pytest.mark.django_db
@pytest.mark.skipif(
    os.environ.get("TAPSERVE_ASAAS_SANDBOX_LIVE") != "1", reason="Opt-in Asaas Sandbox"
)
def test_live_sandbox_pix_checkout(client, managed, settings):
    tax_id = os.environ.get("ASAAS_SANDBOX_TEST_TAX_ID", "")
    assert asaas.configured() and asaas.webhook_configured()
    assert tax_id.isascii() and tax_id.isdecimal() and len(tax_id) in {11, 14}
    # Verify connectivity before creating any synthetic Sandbox resources.
    asaas.api("GET", "/customers", limit=1)
    unit, owner = managed
    verified_owner(client, owner)
    args = {"plan": "ESSENTIAL", "method": "PIX", "extra_blocks": 0, "tax_id": tax_id}
    path = "/billing/checkouts/"
    assert post(client, path, args).status_code == 201
    sub = Subscription.objects.get(company=unit.company)
    external = asaas.resource(sub.external_id)
    try:
        remote = asaas.api("GET", f"/subscriptions/{external}")
        assert remote["cycle"] == "MONTHLY"
        assert post(client, path, args).status_code == 201
        assert sub.checkouts.count() == 1
        bill = post(client, "/billing/subscription/", {}).json()
        assert bill["financial_access"] is False
        payment = Payment.objects.get(pk=bill["pix_payment"]["id"], subscription=sub)
        pix_path = API + f"/billing/payments/{payment.pk}/pix/"
        assert client.get(pix_path).status_code == 200
        assert client.get(API + "/admin/service-points/").status_code == 403
        paid = asaas.api("POST", f"/sandbox/payment/{asaas.resource(payment.external_id)}/confirm")
        assert paid["status"] in {"CONFIRMED", "RECEIVED"}
        event = {
            "id": f"tapserve_sandbox_{sub.checkouts.get().pk.hex}",
            "event": "PAYMENT_" + paid["status"],
            "payment": {"id": payment.external_id, "subscription": external},
        }
        for _ in range(2):
            assert (
                client.post(
                    WEBHOOK,
                    event,
                    content_type="application/json",
                    HTTP_ASAAS_ACCESS_TOKEN=settings.ASAAS_WEBHOOK_TOKEN,
                ).status_code
                == 200
            )
        process_event(WebhookEvent.objects.get(external_id=event["id"]).pk)
        assert client.get(API + "/staff/me/").json()["financial_access"] is True
        assert client.get(pix_path).status_code == 404
    finally:
        asaas.api("DELETE", f"/subscriptions/{external}")
        customer = BillingCustomer.objects.get(company=unit.company)
        asaas.api("DELETE", f"/customers/{asaas.resource(customer.external_id)}")


@pytest.mark.django_db
def test_access_uses_selected_company_and_requires_financial_confirmation(
    client, managed, identity_data
):
    unit, owner = managed
    foreign = identity_data[3][1]
    verified_owner(client, owner)
    foreign_sub = subscription(foreign.unit, external_id="sub_other")
    BillingCustomer.objects.create(company=foreign.unit.company, external_id="cus_billing")
    persist_payment(foreign_sub, provider_row(foreign_sub))
    sub = subscription(unit)
    Subscription.objects.filter(pk=sub.pk).update(status="ACTIVE")

    assert client.get(API + "/staff/me/").json()["financial_access"] is False
    assert client.get(API + "/billing/subscription/").json()["financial_access"] is False
    assert post(client, "/auth/contexts/", {"id": str(foreign.pk)}).status_code == 404
    response = client.get(API + "/admin/service-points/", {"company_id": foreign.unit.company_id})
    assert response.status_code == 403


@pytest.mark.django_db
def test_card_paid_checkout_requires_provider_payment(managed, sandbox, monkeypatch, settings):
    from apps.billing.checkout import create_checkout

    unit, owner = managed
    captured = {}
    payments = []

    def api(method, route, body=None, **query):
        if route == "/checkouts":
            captured.update(body)
            return {"id": "checkout_sandbox"}
        assert route == "/payments" and query["checkoutSession"] == "checkout_sandbox"
        return {"data": payments}

    monkeypatch.setattr(asaas, "api", api)
    attempt = create_checkout(owner, {"plan": "PRO", "method": "CARD", "extra_blocks": 1})
    assert (
        captured["chargeTypes"] == ["RECURRENT"] and captured["subscription"]["cycle"] == "MONTHLY"
    )
    assert captured["items"][0]["value"] == Decimal("289.80")
    assert set(captured["callback"].values()) == {settings.PUBLIC_APP_ORIGIN + "/assinatura/status"}
    sub = Subscription.objects.get(company=unit.company)
    event = WebhookEvent.objects.create(
        external_id="evt_card",
        event_type="CHECKOUT_PAID",
        payload={"checkout": {"id": attempt.external_id, "externalReference": str(attempt.pk)}},
        retry_at=timezone.now(),
    )
    process_event(event.pk)
    event.refresh_from_db()
    assert event.error == "checkout_payment_not_visible"
    sub.refresh_from_db()
    assert not sub.paid_until and sub.external_id is None
    sub.external_id = "sub_card"
    payments.append(provider_row(sub, value="289.80"))
    WebhookEvent.objects.filter(pk=event.pk).update(retry_at=timezone.now())
    process_event(event.pk)
    sub.refresh_from_db()
    assert sub.status == "ACTIVE"
    assert sub.external_id == "sub_card"


@pytest.mark.django_db
def test_out_of_order_amount_debt_regularization_and_cancel(client, managed, sandbox, monkeypatch):
    unit, owner = managed
    verified_owner(client, owner)
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    old = billing_today() - timedelta(days=40)
    persist_payment(sub, provider_row(sub, due=old))
    persist_payment(sub, provider_row(sub, due=old, status="PENDING"))
    assert Payment.objects.get().status == "CONFIRMED"
    overdue = billing_today() - timedelta(days=8)
    mismatch = provider_row(sub, external_id="pay_current", due=overdue, value="1")
    persist_payment(sub, mismatch)
    assert Payment.objects.get(external_id="pay_current").status == "AMOUNT_MISMATCH"
    current = provider_row(sub, external_id="pay_current", due=overdue, status="OVERDUE")
    persist_payment(sub, current)
    assert sub.status == "PAST_DUE"
    assert client.get(API + "/staff/me/").json()["financial_access"] is True
    monkeypatch.setattr(
        asaas,
        "api",
        lambda method, route, **kwargs: (
            {"id": sub.external_id, "customer": "cus_billing"}
            if route == f"/subscriptions/{sub.external_id}"
            else {"data": [current]}
        ),
    )
    reconcile_subscription(sub)
    sub.refresh_from_db()
    assert sub.status == "SUSPENDED"
    assert client.get(API + "/staff/me/").json()["financial_access"] is False
    assert client.get(API + "/staff/operation/").status_code == 403
    assert client.get(API + "/billing/subscription/").status_code == 200
    current["status"] = "RECEIVED"
    persist_payment(sub, current)
    assert sub.status == "ACTIVE"
    assert client.get(API + "/staff/me/").json()["financial_access"] is True
    queue_notifications()
    queue_notifications()
    assert (
        BillingNotification.objects.filter(
            kind="CONFIRMED", payment__external_id="pay_current"
        ).count()
        == 1
    )
    monkeypatch.setattr(asaas, "api", lambda *args, **kwargs: {"deleted": True})
    cancel_provider(sub)
    sub.refresh_from_db()
    assert sub.status == "CANCEL_SCHEDULED"
    assert sub.provider_canceled_at
    assert client.get(API + "/staff/me/").json()["financial_access"] is True
    Subscription.objects.filter(pk=sub.pk).update(paid_until=billing_today())
    assert client.get(API + "/staff/me/").json()["financial_access"] is False


@pytest.mark.django_db
def test_pix_authorization_refusal_does_not_revoke_entitlement(managed, sandbox):
    unit, _ = managed
    sub = subscription(unit, method="PIX_OFFER")
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    persist_payment(sub, provider_row(sub))
    for action, status in [("REFUSED", "REFUSED"), ("CREATED", "CREATED")]:
        event = WebhookEvent.objects.create(
            external_id=f"evt_pix_{status}",
            event_type=f"PIX_AUTOMATIC_RECURRING_AUTHORIZATION_{action}",
            payload={
                "authorization": {
                    "id": "pix_1",
                    "customerId": "cus_billing",
                    "subscriptionId": sub.external_id,
                    "status": status,
                }
            },
            retry_at=timezone.now(),
        )
        process_event(event.pk)
    sub.refresh_from_db()
    assert sub.status == "ACTIVE"
    assert sub.authorizations.get().status == "REFUSED"


@pytest.mark.django_db
def test_ambiguous_provider_write_never_creates_a_second_checkout(managed, sandbox, monkeypatch):
    from apps.billing.checkout import create_checkout

    _, owner = managed
    calls = []

    def timeout(method, path, *args, **kwargs):
        calls.append((method, path))
        raise asaas.AsaasUnavailable()

    monkeypatch.setattr(asaas, "api", timeout)
    data = {"plan": "ESSENTIAL", "method": "CARD", "extra_blocks": 0}
    with pytest.raises(asaas.AsaasUnavailable):
        create_checkout(owner, data)
    assert create_checkout(owner, data).status == "REVIEW"
    assert CheckoutSession.objects.count() == 1
    assert len(calls) == 1


@pytest.mark.django_db
def test_limits_cover_the_company(managed):
    unit, _ = managed
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    persist_payment(sub, provider_row(sub))
    ServicePoint.objects.bulk_create(
        [
            ServicePoint(
                unit=unit,
                type="TABLE",
                number=index + 1,
                token_digest=f"point-{index}",
                token_ciphertext=b"",
            )
            for index in range(50)
        ]
    )
    with transaction.atomic(), pytest.raises(ValidationError):
        require_capacity(unit.company_id, "tables")


@pytest.mark.django_db
def test_internal_test_with_optional_pix_stays_separate(managed, sandbox, settings, monkeypatch):
    from apps.billing.checkout import create_checkout
    from apps.organizations.models import Company

    settings.ASAAS_PIX_OFFER_ENABLED = True
    unit, owner = managed
    unit.company.units.exclude(pk=unit.pk).update(company=Company.objects.get(slug="company-b"))
    OwnerRegistration.objects.filter(company_id=unit.company_id).update(internal_test=True)
    captured = {}

    def api(method, route, body=None, **query):
        if route == "/customers":
            return {"data": []} if method == "GET" else {"id": "cus_billing"}
        captured.update(body)
        return {"id": "sub_internal"}

    monkeypatch.setattr(asaas, "api", api)
    attempt = create_checkout(
        owner,
        {
            "plan": "INTERNAL_TEST",
            "method": "PIX_OFFER",
            "extra_blocks": 0,
            "tax_id": "12345678901",
        },
    )
    assert attempt.cents == 100
    assert captured["value"] == Decimal("1.00")
    assert captured["pixAutomaticAuthorizationMode"] == "OPTIONAL"
    assert attempt.plan.unit_limit == 1
    assert Plan.objects.get(pk="ESSENTIAL").monthly_cents == 15990
    assert Plan.objects.get(pk="PRO").monthly_cents == 22990


@pytest.mark.django_db
def test_payment_details_cannot_cross_owner_company_boundary(client, managed, sandbox):
    from apps.organizations.models import Company

    unit, owner = managed
    verified_owner(client, owner)
    sub = subscription(unit)
    other = Company.objects.create(name="Another company", slug="another-company")
    other_sub = Subscription.objects.create(
        company=other, plan=sub.plan, method="PIX", monthly_cents=15990
    )
    payment = Payment.objects.create(
        subscription=other_sub,
        external_id="pay_other",
        cents=15990,
        due_date=billing_today(),
        status="PENDING",
    )
    assert client.get(API + "/billing/payments/").json()["results"] == []
    assert client.get(API + f"/billing/payments/{payment.pk}/").status_code == 404
    assert client.get(API + f"/billing/payments/{payment.pk}/pix/").status_code == 404
    assert client.get(API + "/platform/billing/payments/").status_code == 401
    assert (
        post(client, "/billing/subscription/", {"subscription_id": other_sub.pk}).status_code == 400
    )


@pytest.mark.django_db
def test_owner_reconciliation_recovers_missing_payments_without_webhooks(
    client, managed, sandbox, monkeypatch
):
    unit, owner = managed
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    verified_owner(client, owner)
    provider = {"id": sub.external_id, "customer": "cus_billing", "status": "ACTIVE"}
    rows = []
    calls = []

    def api(method, route, **query):
        assert method == "GET"
        calls.append(route)
        if route == f"/subscriptions/{sub.external_id}":
            return provider
        assert route == f"/subscriptions/{sub.external_id}/payments"
        return {"data": rows}

    monkeypatch.setattr(asaas, "api", api)

    def sync():
        Subscription.objects.filter(pk=sub.pk).update(last_polled_at=None)
        response = post(client, "/billing/subscription/", {})
        assert response.status_code == 200
        return response.json()["subscription"]["status"]

    assert sync() == "PENDING_PAYMENT"
    assert not Payment.objects.exists()
    assert post(client, "/billing/subscription/", {}).status_code == 429
    rows[:] = [provider_row(sub, status="PENDING")]
    assert sync() == "PENDING_PAYMENT"
    with transaction.atomic(), pytest.raises(PermissionDenied):
        require_operation(unit.company_id)
    rows[0]["status"] = "CONFIRMED"
    assert sync() == "ACTIVE"
    with transaction.atomic():
        require_operation(unit.company_id)
    rows[0]["status"] = "RECEIVED"
    assert sync() == sync() == "ACTIVE"
    assert Payment.objects.get().status == "RECEIVED"
    assert len(calls) == 10
    assert not WebhookEvent.objects.exists()
    provider["deleted"] = True
    assert sync() == "CANCEL_SCHEDULED"
    provider.pop("deleted")
    assert sync() == "CANCEL_SCHEDULED"
    rows[0]["status"] = "REFUNDED"
    assert sync() == "CANCELED"
    rows[0]["status"] = "RECEIVED"
    assert sync() == "CANCELED"
    assert Payment.objects.get().status == "REFUNDED"


@pytest.mark.django_db
def test_sync_failure_preserves_existing_financial_state(client, managed, sandbox, monkeypatch):
    unit, owner = managed
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    verified_owner(client, owner)
    keep = provider_row(sub)
    persist_payment(sub, keep)

    def api(method, path, **query):
        if path == f"/subscriptions/{sub.external_id}":
            return {"id": sub.external_id, "customer": "cus_billing"}
        if query["offset"] == 0:
            return {"data": [{**keep, "status": "REFUNDED"}], "hasMore": True}
        raise asaas.AsaasUnavailable()

    monkeypatch.setattr(asaas, "api", api)
    assert post(client, "/billing/subscription/", {}).status_code == 503
    sub.refresh_from_db()
    assert sub.status == "ACTIVE"
    assert Payment.objects.get().status == "CONFIRMED"


@pytest.mark.django_db
def test_webhook_retries_persistence_and_processing(client, managed, sandbox, monkeypatch):
    from django.db import OperationalError

    unit, _ = managed
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    row = provider_row(sub, status="RECEIVED")
    payload = {
        "id": "evt_retried",
        "event": "PAYMENT_RECEIVED",
        "payment": {"id": row["id"], "subscription": sub.external_id},
    }

    def deliver(data):
        return client.post(
            WEBHOOK, data, content_type="application/json", HTTP_ASAAS_ACCESS_TOKEN=sandbox
        )

    def fail(*args, **kwargs):
        raise OperationalError()

    assert (
        deliver({key: value for key, value in payload.items() if key != "payment"}).status_code
        == 400
    )
    with monkeypatch.context() as patch:
        patch.setattr(WebhookEvent.objects, "get_or_create", fail)
        assert deliver(payload).status_code == 503
    assert not WebhookEvent.objects.exists()
    assert deliver(payload).status_code == 200
    event = WebhookEvent.objects.get()
    with monkeypatch.context() as patch:
        patch.setattr(asaas, "api", fail)
        process_event(event.pk)
    event.refresh_from_db()
    assert event.processed_at is None and event.attempts == 1
    assert deliver(payload).status_code == 200
    monkeypatch.setattr(asaas, "api", lambda *args: row)
    WebhookEvent.objects.filter(pk=event.pk).update(retry_at=timezone.now())
    process_event(event.pk)
    process_event(event.pk)
    event.refresh_from_db()
    assert event.processed_at and event.attempts == 2
    assert Payment.objects.get().status == "RECEIVED"
    assert deliver({"id": "evt_other", "event": "FUTURE_EVENT"}).status_code == 200
    unknown = WebhookEvent.objects.get(external_id="evt_other")
    process_event(unknown.pk)
    unknown.refresh_from_db()
    assert unknown.processed_at


@pytest.mark.django_db
@pytest.mark.parametrize("reversal", ["REFUNDED", "CHARGEBACK_DISPUTE"])
def test_in_flight_poll_cannot_undo_webhook_reversal(managed, sandbox, monkeypatch, reversal):
    unit, _ = managed
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    paid = provider_row(sub, status="RECEIVED")
    persist_payment(sub, paid)
    event = WebhookEvent.objects.create(
        external_id="evt_concurrent_refund",
        event_type=f"PAYMENT_{reversal}",
        payload={"payment": {"id": paid["id"], "subscription": sub.external_id}},
        retry_at=timezone.now(),
    )

    def api(method, path, **query):
        assert method == "GET"
        if path == f"/subscriptions/{sub.external_id}":
            return {"id": sub.external_id, "customer": "cus_billing"}
        if path == f"/payments/{paid['id']}":
            return {**paid, "status": reversal}
        assert path == f"/subscriptions/{sub.external_id}/payments"
        process_event(event.pk)
        return {"data": [paid]}

    monkeypatch.setattr(asaas, "api", api)
    reconcile_subscription(sub)
    assert Payment.objects.get().status == reversal
    with transaction.atomic(), pytest.raises(PermissionDenied):
        require_operation(unit.company_id)


@pytest.mark.django_db(transaction=True)
def test_concurrent_creation_of_last_table_serializes_across_units(managed):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from django.db import connections

    unit, _ = managed
    other_unit = unit.company.units.exclude(pk=unit.pk).get()
    Plan.objects.get_or_create(
        code="ESSENTIAL",
        defaults={"name": "Essencial", "monthly_cents": 15990, "unit_limit": 5, "table_limit": 50},
    )
    sub = subscription(unit)
    BillingCustomer.objects.create(company=unit.company, external_id="cus_billing")
    persist_payment(sub, provider_row(sub))
    ServicePoint.objects.bulk_create(
        [
            ServicePoint(
                unit=unit,
                type="TABLE",
                number=index + 1,
                token_digest=f"table-lock-{index}",
                token_ciphertext=b"",
            )
            for index in range(49)
        ]
    )
    start = Barrier(2)

    def add_table(current_unit_id, number):
        start.wait(timeout=5)
        try:
            with transaction.atomic():
                require_capacity(unit.company_id, "tables")
                ServicePoint.objects.create(
                    unit_id=current_unit_id,
                    type="TABLE",
                    number=number,
                    token_digest=f"limited-{number}",
                    token_ciphertext=b"",
                )
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(add_table, unit.pk, 50)
        second = pool.submit(add_table, other_unit.pk, 51)
        assert sorted([first.result(timeout=12), second.result(timeout=12)]) == [False, True]
    assert ServicePoint.objects.filter(unit__company_id=unit.company_id, type="TABLE").count() == 50
