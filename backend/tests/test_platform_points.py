import uuid
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from threading import Barrier
from urllib.parse import urlsplit
from zipfile import ZipFile

import pytest
from django.db import close_old_connections
from django.test import Client

from apps.access.models import DeviceAccess, DeviceAdmission, ServicePoint
from apps.billing.models import OwnerRegistration, Payment, Subscription
from apps.catalog.models import Menu
from apps.commerce.models import PhysicalOrder, Shipment, Tag
from apps.identity.models import AuditEvent, PlatformAuditEvent
from apps.orders.models import OrderItem, ServiceSession
from apps.organizations.models import Company, Unit
from tests.test_activation_codes import generate, operator, registration
from tests.test_identity import owner_client, pin_client
from tests.test_saas_billing import API, post
from tests.test_settlement import command, receipt


@pytest.fixture(autouse=True)
def activation_mode(settings):
    settings.REGISTRATION_MODE = "ACTIVATION_CODE"
    settings.SAAS_TERMS_VERSION = "test-terms"
    settings.SAAS_PRIVACY_VERSION = "test-privacy"


def route(unit):
    return f"/platform/companies/{unit.company_id}/units/{unit.pk}/service-points/"


def new_company(slug):
    company = Company.objects.create(slug=slug, name=slug)
    return Unit.objects.create(company=company, slug="principal", name="Centro")


def create(client, path, data):
    response = post(client, path, data)
    assert response.status_code == 201, response.content
    return response.json()


def patch(client, path, data):
    csrf = client.get(API + "/csrf/").json()["csrf_token"]
    return client.patch(API + path, data, content_type="application/json", HTTP_X_CSRFTOKEN=csrf)


def plate(client, detail, action, row=None, **fields):
    return post(client, detail + "nfc/", {
        "action": action,
        **({"code": row["code"], "version": row["version"]} if row else {}),
        **fields,
    })


def scanner(url):
    customer = Client(enforce_csrf_checks=True)
    token = urlsplit(url).path.split("/")[-1]
    response = post(customer, "/public/access/", {"public_token": token})
    assert response.status_code == 200, response.content
    return customer, response.json()


@pytest.mark.django_db
def test_platform_points_require_global_admin_and_tenant_scope(identity_data):
    unit = new_company("restaurante")
    admin = operator()
    other = new_company("outra")
    path = route(unit)
    payload = {"type": "TABLE", "number": 1, "idempotency_key": str(uuid.uuid4())}
    for client in (Client(enforce_csrf_checks=True), operator("INVENTORY"), owner_client(identity_data), pin_client()):
        assert client.get(API + path).status_code in {401, 403}
        assert post(client, path, payload).status_code in {401, 403}
    point = create(admin, path, {**payload, "name": "Varanda", "active": False})["points"][0]
    point_path = path + point["id"] + "/"
    assert not point["active"]
    assert point["menu"] is None
    assert admin.get(API + route(other) + point["id"] + "/").status_code == 404
    assert patch(admin, route(other) + point["id"] + "/", {"active": True}).status_code == 404
    assert admin.get(API + path.replace(str(unit.company_id), str(other.company_id))).status_code == 404
    assert admin.get(API + "/platform/units/?company=" + str(unit.company_id)).json()["count"] == 1
    assert patch(admin, point_path, {"active": True, "name": "Perto da janela"}).status_code == 200
    assert admin.get(API + path + "?search=01&active=true").json()["count"] == 1
    operations = PlatformAuditEvent.objects.filter(resource_id=point["id"]).values_list("action", flat=True)
    assert set(operations) == {"POINT_CREATED", "POINT_UPDATED"}
    assert admin.post(API + point_path + "nfc/", {"action": "PREPARE"}, content_type="application/json").status_code == 403


@pytest.mark.django_db
def test_restaurant_batch_creates_active_points_in_the_selected_unit(identity_data):
    unit, staff, _, other_staff, _ = identity_data
    owner = owner_client(identity_data)
    other_unit = other_staff[-1].unit
    Menu.objects.create(unit=unit, name="Almoço")
    Menu.objects.create(unit=unit, name="Jantar")
    foreign_menu = Menu.objects.create(unit=other_unit, name="Outro cardápio")
    route_name = "/admin/service-points/batch/"
    payload = {"quantity": 3, "start": 4, "prefix": "Varanda", "idempotency_key": str(uuid.uuid4())}
    assert post(pin_client(), route_name, payload).status_code == 403
    assert post(owner, route_name, {**payload, "unit_id": str(other_unit.pk)}).status_code == 400
    assert post(owner, route_name, {**payload, "menu": str(foreign_menu.pk)}).status_code == 400
    assert post(owner, route_name, {**payload, "start": 999999}).status_code == 400
    assert post(owner, route_name, {**payload, "quantity": 101}).status_code == 400
    assert not ServicePoint.objects.exists()

    batch = create(owner, route_name, payload)["points"]
    assert [(point["number"], point["name"]) for point in batch] == [
        (4, "Varanda 04"), (5, "Varanda 05"), (6, "Varanda 06"),
    ]
    assert all(point["active"] and point["qr_enabled"] and point["nfc_enabled"] for point in batch)
    assert all(point["menu"] is None for point in batch)
    assert create(owner, route_name, payload)["points"] == batch
    assert post(owner, route_name, {**payload, "start": 7}).status_code == 409
    overlap = {**payload, "start": 3, "idempotency_key": str(uuid.uuid4())}
    assert post(owner, route_name, overlap).status_code == 409
    assert ServicePoint.objects.count() == unit.servicepoint_set.count() == 3
    assert AuditEvent.objects.filter(unit=unit, staff=staff, action="POINT_CREATED").count() == 3
    assert owner.get(API + f"/admin/service-points/{batch[0]['id']}/qr/").status_code == 200
    single = create(owner, "/admin/service-points/", {
        "type": "TABLE", "number": 8, "idempotency_key": str(uuid.uuid4()),
    })
    assert single["menu"] is None
    match = owner.get(API + "/admin/service-points/", {"search": "Mesa 08"}).json()["results"]
    assert [point["id"] for point in match] == [single["id"]]


@pytest.mark.django_db
def test_fresh_restaurant_platform_batch_qr_nfc_and_order():
    admin = operator()
    invite = generate(admin)[0]
    owner = Client(enforce_csrf_checks=True)
    response = post(owner, "/auth/register/", registration(invite["code"]))
    assert response.status_code == 201
    assert response.json()["staff"]["role"] == "OWNER"
    unit = OwnerRegistration.objects.get().company.units.get()
    path = route(unit)
    assert admin.get(API + "/platform/companies/").json()["results"][0]["id"] == str(unit.company_id)
    body = {"quantity": 10, "prefix": "Mesa", "start": 1, "idempotency_key": str(uuid.uuid4())}
    batch = create(admin, path + "batch/", body)
    assert create(admin, path + "batch/", body) == batch
    assert post(admin, path + "batch/", {**body, "quantity": 11}).status_code == 409
    assert post(admin, path + "batch/", {**body, "start": 10, "idempotency_key": str(uuid.uuid4())}).status_code == 409
    assert post(admin, path + "batch/", {**body, "quantity": 101, "idempotency_key": str(uuid.uuid4())}).status_code == 400
    assert unit.servicepoint_set.count() == 10
    owner_points = owner.get(API + "/admin/service-points/").json()["results"]
    assert {point["id"] for point in owner_points} == {point["id"] for point in batch["points"]}
    assert all(point["menu"] is None for point in owner_points)
    assert batch["points"][0]["name"] == "Mesa 01"
    assert batch["points"][-1]["name"] == "Mesa 10"
    first, second = batch["points"][:2]
    detail = path + first["id"] + "/"
    target = path + second["id"] + "/"
    first_data = admin.get(API + detail).json()
    assert first_data["url"].startswith("http://")
    qr_response = admin.get(API + detail + "qr/svg/")
    assert qr_response.status_code == 200 and b"<svg" in qr_response.content
    assert admin.get(API + detail + "qr/png/").content.startswith(b"\x89PNG")
    assert "Mesa 01" in admin.get(API + detail + "qr/print/").content.decode()
    with ZipFile(BytesIO(admin.get(API + path + "qr.zip").content)) as archive:
        assert len(archive.namelist()) == 10
        assert archive.namelist()[0].startswith("restaurante/centro/mesa-01-")

    prepared = plate(admin, detail, "PREPARE")
    assert prepared.status_code == 200, prepared.content
    tag = prepared.json()["plate"]
    assert tag["url"] == first_data["url"] and tag["written_at"] is None and not tag["verified"]
    assert plate(admin, detail, "PREPARE").json()["plate"]["code"] == tag["code"]
    state = admin.get(API + path).json()["stats"]
    assert state == {"tables": 10, "active": 10, "qr": 10, "linked": 1, "verified": 0, "pending": 1}
    written = plate(admin, detail, "MANUAL", tag, expected_url=tag["url"]).json()["plate"]
    assert written["write_source"] == "MANUAL" and written["written_at"] and not written["verified"]
    wrong = plate(admin, detail, "VERIFY", tag, expected_url=tag["url"], read_url=tag["url"] + "-wrong").json()["plate"]
    assert wrong["checked_at"] and not wrong["verified"]
    verified = plate(admin, detail, "VERIFY", tag, expected_url=tag["url"], read_url=tag["url"]).json()["plate"]
    assert verified["verified"]
    assert admin.get(API + path).json()["stats"]["verified"] == 1
    rewritten = plate(admin, detail, "BROWSER", tag, expected_url=tag["url"]).json()["plate"]
    assert rewritten["write_source"] == "BROWSER" and not rewritten["verified"]
    assert plate(admin, detail, "VERIFY", tag, expected_url=first_data["url"] + "-stale", read_url=tag["url"]).status_code == 409

    menu = create(owner, "/admin/menus/", {"name": "Cardápio"})["id"]
    category = create(owner, "/admin/categories/", {"name": "Pratos", "menu": menu})["id"]
    sector = create(owner, "/admin/sectors/", {"name": "Cozinha"})["id"]
    product = create(owner, "/admin/products/", {
        "name": "Prato", "base_price": "25.00", "category": category, "production_sector": sector,
    })["id"]
    assert patch(owner, "/admin/service-points/" + first["id"] + "/", {"menu": menu}).status_code == 200
    extra = create(owner, "/admin/service-points/", {
        "type": "TABLE", "number": 11, "menu": menu, "idempotency_key": str(uuid.uuid4()),
    })
    assert admin.get(API + path + "?search=11").json()["results"][0]["id"] == extra["id"]
    assert post(owner, "/admin/service-shift/", {"action": "OPEN", "expected_id": None}).status_code == 200
    customer, nfc_context = scanner(tag["url"])
    qr_client, qr_context = scanner(first_data["url"])
    assert nfc_context["point"]["id"] == qr_context["point"]["id"] == first["id"]
    second_url = admin.get(API + target).json()["url"]
    conflict = post(qr_client, "/public/access/", {"public_token": urlsplit(second_url).path.split("/")[-1]})
    assert conflict.status_code == 409 and "conectado a outra mesa" in conflict.content.decode()
    assert qr_client.get(API + "/public/context/").json()["point"]["id"] == first["id"]
    ordered = create(customer, "/public/orders/", {"idempotency_key": str(uuid.uuid4()), "items": [
        {"product_id": product, "quantity": 1, "option_ids": [], "participant_name": "Cliente"},
    ]})
    session = ServiceSession.objects.get(pk=ordered["batch"]["session_id"])
    item = OrderItem.objects.get(batch__session=session)

    other = new_company("outra")
    foreign = create(admin, route(other), {"type": "TABLE", "number": 1, "idempotency_key": str(uuid.uuid4())})["points"][0]
    assert plate(admin, route(other) + foreign["id"] + "/", "LINK", tag).status_code == 404
    moved = plate(admin, target, "LINK", tag)
    assert moved.status_code == 200, moved.content
    moved_tag = moved.json()["plate"]
    assert moved_tag["url"] == second_url and moved_tag["version"] == tag["version"] + 1
    assert plate(admin, target, "REVOKE", tag).status_code == 409
    assert not DeviceAccess.objects.get(id=nfc_context["device_id"]).revoked_at
    assert not DeviceAccess.objects.get(id=qr_context["device_id"]).revoked_at
    assert not DeviceAdmission.objects.filter(tag_id=tag["code"], status="APPROVED").exists()
    assert admin.get(API + detail + "qr/svg/").content == qr_response.content
    assert customer.get(API + "/public/menu/").status_code == 200
    assert qr_client.get(API + "/public/menu/").status_code == 200
    _, fresh_context = scanner(moved_tag["url"])
    assert fresh_context["point"]["id"] == second["id"]
    assert not DeviceAccess.objects.get(id=fresh_context["device_id"]).session_id

    assert plate(admin, target, "UNLINK", moved_tag).json()["plate"] is None
    option = admin.get(API + path + "plates/").json()["results"][0]
    assert option["location"] is None
    linked_again = plate(admin, target, "LINK", option).json()["plate"]
    assert linked_again["url"] == second_url
    assert plate(admin, target, "REVOKE", linked_again).json()["plate"] is None
    token = urlsplit(tag["url"]).path.split("/")[-1]
    assert post(Client(enforce_csrf_checks=True), "/public/access/", {"public_token": token}).status_code == 200
    assert admin.get(API + detail + "qr/svg/").status_code == 200
    assert Tag.objects.get(pk=tag["code"]).shipment is None

    states = ["NEW", "ACCEPTED", "PREPARING", "READY", "DELIVERING", "DELIVERED"]
    for before, after in zip(states[:-1], states[1:], strict=True):
        response = post(owner, f"/staff/items/{item.pk}/status/", {
            "expected_status": before, "status": after, "idempotency_key": str(uuid.uuid4()),
        })
        assert response.status_code == 200, response.content
    assert receipt(owner, session, ServicePoint.objects.get(pk=first["id"]), "25.00").status_code == 200
    assert post(owner, f"/staff/sessions/{session.pk}/close/", command(session)).status_code == 200
    assert all(not model.objects.exists() for model in (Subscription, Payment, PhysicalOrder, Shipment))


@pytest.mark.django_db(transaction=True)
def test_concurrent_platform_batches_do_not_overwrite_or_duplicate():
    unit = new_company("concorrencia")
    path = route(unit) + "batch/"
    admins = [operator(), operator()]
    barrier = Barrier(2, timeout=10)

    def submit(client):
        close_old_connections()
        try:
            barrier.wait()
            return post(client, path, {
                "quantity": 10, "prefix": "Mesa", "start": 1, "idempotency_key": str(uuid.uuid4()),
            }).status_code
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(submit, admins)) == [201, 409]
    assert unit.servicepoint_set.count() == 10
