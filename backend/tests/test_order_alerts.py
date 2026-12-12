import asyncio
from decimal import Decimal

import pytest
from channels.db import database_sync_to_async
from django.test import Client

from apps.catalog.models import Product, ProductionSector
from apps.identity.models import Permission
from apps.orders.models import DomainEvent, OrderItem, ProductionAssignment
from apps.orders.realtime import Audience
from tests.test_access import customer
from tests.test_identity import owner_client, pin_client, post_with_csrf
from tests.test_orders import payload
from tests.test_production import mutate, status_body
from tests.test_realtime import assert_no_refresh, next_message, socket


def test_print_reads_the_selected_order_and_respects_unit_and_sector(
    point_data, catalog_data, identity_data
):
    unit, _, employee, others, _ = identity_data
    bar = ProductionSector.objects.create(unit=unit, name="Bar")
    drink = Product.objects.create(
        unit=unit, category=catalog_data[1], production_sector=bar, name="Suco",
        base_price=Decimal("5.00"),
    )
    client = customer(point_data[1])
    other_order = post_with_csrf(client, "/api/v1/public/orders/", payload(catalog_data))
    body = payload(catalog_data)
    body["notes"] = "Observação da comanda"
    body["items"][0]["notes"] = "Sem cebola\nSem gelo"
    body["items"].append({"product_id": str(drink.id), "quantity": 1, "option_ids": []})
    order = post_with_csrf(client, "/api/v1/public/orders/", body).json()["batch"]
    admin = owner_client(identity_data)
    kitchen = pin_client()
    employee.permissions.remove(Permission.objects.get(code="VIEW_ALL_TABLES"))
    employee.permissions.add(Permission.objects.get(code="UPDATE_PRODUCTION_STATUS"))
    url = f"/api/v1/staff/orders/{order['id']}/print/"
    assert kitchen.get(url).status_code == 404
    ProductionAssignment.objects.create(staff=employee, sector=catalog_data[2])
    production = kitchen.get("/api/v1/staff/production/items/").json()["results"]
    assert {row["order_id"] for row in production} == {order["id"], other_order.json()["batch"]["id"]}
    ticket = kitchen.get(url).json()
    assert ticket["id"] == order["id"] and ticket["point_names"] == ["Mesa 07"]
    assert ticket["notes"] == body["notes"]
    assert [item["id"] for item in ticket["items"]] == [order["items"][0]["id"]]
    assert ticket["items"][0]["notes"] == "Sem cebola\nSem gelo"
    assert ticket["items"][0]["snapshot"]["options"][0]["name"] == "Grande"
    full_ticket = admin.get(url).json()
    assert {item["id"] for item in full_ticket["items"]} == {item["id"] for item in order["items"]}
    assert admin.get(url).json() == full_ticket
    assert set(OrderItem.objects.values_list("status", flat=True)) == {"NEW"}
    foreign = other_unit_client(others[0])
    assert foreign.get(url).status_code == 404


def other_unit_client(staff):
    staff.permissions.set(staff.role.suggested_permissions.all())
    client = Client(enforce_csrf_checks=True)
    response = post_with_csrf(client, "/api/v1/staff/login/", {
        "company": staff.unit.company.slug,
        "unit": staff.unit.slug,
        "login_code": staff.login_code,
        "pin": "123456",
    })
    assert response.status_code == 200
    return client


@pytest.mark.django_db(transaction=True)
def test_only_recipient_gets_one_notice_when_the_whole_order_is_ready(
    point_data, catalog_data, identity_data
):
    _, _, waiter, others, _ = identity_data
    admin = owner_client(identity_data)
    recipient = pin_client()
    foreign = other_unit_client(others[0])
    endpoint = "/api/v1/admin/delivery-recipient/"
    assert recipient.get(endpoint).status_code == 403
    assert admin.get(endpoint).json()["staff_id"] is None
    token = admin.get("/api/v1/csrf/").json()["csrf_token"]

    def assign(staff):
        return admin.put(
            endpoint, {"staff_id": str(staff.id)}, content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )

    assert assign(others[0]).status_code == 400
    assert assign(waiter).status_code == 200
    assert admin.get(endpoint).json() == {"staff_id": str(waiter.id), "name": waiter.name}

    body = payload(catalog_data)
    body["items"] *= 2
    device = customer(point_data[1])
    order = post_with_csrf(device, "/api/v1/public/orders/", body).json()["batch"]
    first, second = OrderItem.objects.order_by("created_at", "id")
    for item in (first, second):
        assert mutate(admin, item, "NEW", "ACCEPTED").status_code == 200
        assert mutate(admin, item, "ACCEPTED", "PREPARING").status_code == 200

    async def scenario():
        target, coworker, other_unit = (
            socket(recipient, "/ws/v1/staff/"),
            socket(admin, "/ws/v1/staff/"),
            socket(foreign, "/ws/v1/staff/"),
        )
        connected = []
        try:
            for ws in (target, coworker, other_unit):
                assert (await ws.connect(timeout=10))[0]
                connected.append(ws)
                assert (await next_message(ws))["kind"] == "SNAPSHOT_REQUIRED"
            path = f"/api/v1/staff/items/{second.id}/status/"
            ready = status_body("PREPARING", "READY")
            assert (await database_sync_to_async(mutate)(admin, first, "PREPARING", "READY")).status_code == 200
            for ws in (target, coworker):
                assert (await next_message(ws))["kind"] == "ITEM_STATUS_CHANGED"
            await assert_no_refresh(target)
            result = await database_sync_to_async(post_with_csrf)(admin, path, ready)
            assert result.status_code == 200
            for ws in (target, coworker):
                assert (await next_message(ws))["kind"] == "ITEM_STATUS_CHANGED"
            notice = await next_message(target)
            assert notice["kind"] == "ORDER_READY_FOR_DELIVERY"
            assert notice["payload"] == {"order_id": order["id"], "point_label": "Mesa 07"}
            repeated = await database_sync_to_async(post_with_csrf)(admin, path, ready)
            assert repeated.json() == result.json()
            event = await database_sync_to_async(DomainEvent.objects.get)(kind=notice["kind"])
            assert event.recipient_id == waiter.id
            public = Audience(event.unit_id, "D:customer", event.session_id, None, False, frozenset())
            assert not public.permits(event)
            for ws in (target, coworker, other_unit):
                await assert_no_refresh(ws)
        finally:
            for ws in connected:
                await ws.disconnect()

    asyncio.run(scenario())
