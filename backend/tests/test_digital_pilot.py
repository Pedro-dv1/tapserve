import secrets
import uuid
from urllib.parse import urlsplit

import pytest
from django.core import mail
from django.test import Client
from django.utils import timezone

from apps.billing import asaas, reconcile
from apps.billing.jobs import send_account_email
from apps.billing.models import AccountEmail, OwnerRegistration, Subscription
from apps.commerce import payments
from apps.commerce.models import PhysicalOrder, UnitActivation
from apps.orders.models import OrderItem, ServiceSession
from tests.test_saas_billing import API, post, sandbox  # noqa: F401
from tests.test_settlement import command, receipt


@pytest.mark.django_db
@pytest.mark.usefixtures("sandbox")
def test_new_owner_can_publish_and_operate_without_plates(settings, monkeypatch):
    settings.SAAS_SELF_SERVICE_ENABLED = True
    settings.SAAS_TERMS_VERSION = "pilot-terms"
    settings.SAAS_PRIVACY_VERSION = "pilot-privacy"
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    admin = Client(enforce_csrf_checks=True)
    customer = Client(enforce_csrf_checks=True)
    credentials = {"email": "new-owner@example.test", "password": secrets.token_urlsafe(24)}
    assert (
        post(
            admin,
            "/auth/register/",
            {
                **credentials,
                "confirmation": credentials["password"],
                "accepted": True,
            },
        ).status_code
        == 202
    )
    send_account_email(AccountEmail.objects.get(kind="verify").pk)
    verification = urlsplit(mail.outbox[-1].body.splitlines()[2]).fragment.removeprefix("token=")
    assert post(admin, "/auth/verify-email/", {"token": verification}).status_code == 204
    assert post(admin, "/auth/login/", credentials).json() == {"needs_company": True}
    assert (
        post(
            admin,
            "/onboarding/company/",
            {
                "name": "Restaurante Novo",
                "unit_name": "Centro",
                "owner_name": "Responsável do piloto",
                "phone": "11912341234",
                "city": "São Paulo",
                "state": "SP",
                "mode": "TABLE",
                "tables": 1,
            },
        ).status_code
        == 201
    )
    owner = OwnerRegistration.objects.select_related("user").get(email=credentials["email"])
    assert not owner.user.is_staff and not owner.user.is_superuser
    point = owner.company.units.get().servicepoint_set.get()
    checkout = {
        "digital": True,
        "plan": "INITIAL",
        "method": "PIX",
        "tax_id": "00000000000",
        "accepted": True,
    }
    assert post(admin, "/billing/checkouts/", checkout).status_code == 403
    settings.TAPSERVE_DIGITAL_PILOT_ENABLED = True
    assert admin.get(API + "/billing/plans/").json()["digital_pilot"]
    assert post(admin, "/billing/checkouts/", {**checkout, "accepted": False}).status_code == 400
    assert post(admin, "/billing/checkouts/", checkout).status_code == 201
    assert post(admin, "/billing/checkouts/", checkout).status_code == 201
    subscription = Subscription.objects.get(company=owner.company)
    contract = subscription.commercial_contract
    assert not PhysicalOrder.objects.exists() and contract.first_due is None
    assert post(admin, "/staff/logout/", {}).status_code == 204
    assert post(admin, "/auth/login/", credentials).json()["financial_access"] is True
    assert post(admin, "/onboarding/complete/", {}).status_code == 400

    def create(path, payload):
        response = post(admin, path, payload)
        assert response.status_code == 201, response.content
        return response.json()["id"]

    menu = create("/admin/menus/", {"name": "Cardápio"})
    category = create("/admin/categories/", {"name": "Pratos", "menu": menu})
    sector = create("/admin/sectors/", {"name": "Cozinha"})
    product = create(
        "/admin/products/",
        {
            "name": "Prato",
            "base_price": "24.70",
            "category": category,
            "production_sector": sector,
        },
    )
    csrf = admin.get(API + "/csrf/").json()["csrf_token"]
    assert (
        admin.patch(
            API + f"/admin/service-points/{point.pk}/",
            {"menu": menu, "access_enabled": True},
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        ).status_code
        == 200
    )
    token = urlsplit(
        admin.get(API + f"/admin/service-points/{point.pk}/url/").json()["url"]
    ).path.split("/")[-1]
    assert admin.get(API + f"/admin/service-points/{point.pk}/qr/").status_code == 200
    assert post(customer, "/public/access/", {"public_token": token}).status_code == 404
    first = post(admin, "/onboarding/complete/", {})
    assert first.status_code == 200, first.content
    assert post(admin, "/onboarding/complete/", {}).json() == first.json()
    activation = UnitActivation.objects.get(unit=point.unit)
    contract.refresh_from_db()
    assert contract.first_due == reconcile.next_month(
        timezone.localdate(activation.activated_at, reconcile.ZONE)
    )
    assert post(customer, "/public/access/", {"public_token": token}).status_code == 404

    provider_posts = []

    def provider(method, path, data=None, **query):
        if method == "GET":
            return {"data": []}
        if path == "/customers":
            return {**data, "id": "cus_pilot"}
        assert path == "/subscriptions" and data["nextDueDate"] == contract.first_due.isoformat()
        provider_posts.append(data)
        return {**data, "id": "sub_pilot", "status": "ACTIVE"}

    monkeypatch.setattr(asaas, "api", provider)
    payments.provision(contract)
    payments.provision(contract)
    assert len(provider_posts) == 1
    access = post(customer, "/public/access/", {"public_token": token})
    assert access.status_code == 202, access.content
    admission = access.json()["admission_id"]
    assert (
        post(
            admin,
            f"/staff/admissions/{admission}/decision/",
            {
                "status": "APPROVED",
                "idempotency_key": str(uuid.uuid4()),
            },
        ).status_code
        == 200
    )
    assert post(customer, f"/public/admissions/{admission}/claim/", {}).status_code == 200
    assert customer.get(API + "/public/menu/").json()["results"][0]["id"] == product

    order = {
        "idempotency_key": str(uuid.uuid4()),
        "items": [
            {"product_id": product, "quantity": 1, "option_ids": [], "participant_name": "Cliente"},
        ],
    }
    ordered = post(customer, "/public/orders/", order)
    assert ordered.status_code == 201, ordered.content
    assert post(customer, "/public/orders/", order).json() == ordered.json()
    session = ServiceSession.objects.get(pk=ordered.json()["batch"]["session_id"])
    item = OrderItem.objects.get(batch__session=session)
    statement_url = API + f"/staff/sessions/{session.pk}/statement/"
    assert customer.get(statement_url).status_code == 401
    statement = admin.get(statement_url).json()
    assert statement["company"] == "Restaurante Novo" and statement["points"] == ["Mesa 01"]
    assert statement["items"][0]["total"] == "24.70" and statement["remaining"] == "24.70"
    csrf = admin.get(API + "/csrf/").json()["csrf_token"]
    paused = admin.put(
        API + "/admin/order-policy/",
        {
            "idempotency_key": str(uuid.uuid4()),
            "expected_window_minutes": 3,
            "customer_edit_window_minutes": 3,
            "new_orders_paused": True,
        },
        content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf,
    )
    assert paused.status_code == 200, paused.content
    assert post(customer, "/public/orders/", order).json() == ordered.json()
    assert (
        post(
            customer, "/public/orders/", {**order, "idempotency_key": str(uuid.uuid4())}
        ).status_code
        == 400
    )
    assert customer.get(API + "/public/menu/").status_code == 200
    for before, after in zip(
        ["NEW", "ACCEPTED", "PREPARING", "READY", "DELIVERING"],
        ["ACCEPTED", "PREPARING", "READY", "DELIVERING", "DELIVERED"],
        strict=True,
    ):
        changed = post(
            admin,
            f"/staff/items/{item.pk}/status/",
            {
                "idempotency_key": str(uuid.uuid4()),
                "expected_status": before,
                "status": after,
            },
        )
        assert changed.status_code == 200, changed.content
    assert receipt(admin, session, point, "10.00").status_code == 200
    report_url = API + "/admin/reports/sales/"
    partial = admin.get(report_url).json()
    assert partial["sales"] == "0.00" and partial["received"] == "10.00"
    assert partial["consumption"] == "24.70" and partial["pending"] == "14.70"
    assert receipt(admin, session, point, "14.70").status_code == 200
    assert post(admin, f"/staff/sessions/{session.pk}/close/", command(session)).status_code == 200
    closed = admin.get(statement_url).json()
    assert closed["closed_at"] and closed["received"] == "24.70" and closed["remaining"] == "0.00"
    report = admin.get(report_url).json()
    assert report["received"] == report["sales"] == report["average"] == "24.70"
    assert report["orders"] == report["closed"] == 1
    assert report["products"] == [
        {"product_id": product, "name": "Prato", "quantity": 1, "total": "24.70"}
    ]
    assert report["categories"] == [{"name": "Pratos", "total": "24.70"}]
    assert admin.get(report_url + "?period=yesterday").json()["sales"] == "0.00"
    assert (
        admin.get(report_url + "?period=custom&start=2026-02-10&end=2026-01-01").status_code == 400
    )
    assert customer.get(report_url).status_code == 401
    assert customer.get(API + "/public/orders/").status_code == 401
    assert (
        post(
            Client(enforce_csrf_checks=True), "/public/access/", {"public_token": token}
        ).status_code
        == 202
    )
