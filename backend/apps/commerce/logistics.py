import logging
from datetime import timedelta
from urllib.parse import urlsplit
from uuid import UUID

from django.conf import settings
from django.db import DatabaseError, transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.organizations.models import Company
from common.idempotency import Conflict

from . import shipping
from .models import CommerceEvent, Shipment, ShippingEvent
from .services import CLEARED, activate, prepared_shipment

logger = logging.getLogger("tapserve.commerce")
STATUS = {
    "pending",
    "released",
    "generated",
    "received",
    "posted",
    "delivered",
    "cancelled",
    "canceled",
    "undelivered",
    "paused",
    "suspended",
    "expired",
}
PACKING_ACTIONS = {
    "CART": ("", "CART_REVIEW"),
    "BUY": ("CART", "BUY_REVIEW"),
    "GENERATE": ("RELEASED", "GENERATE_REVIEW"),
}


def require_context(shipment):
    if (
        shipment.order.channel != "SHIPPING"
        or shipment.quote.get("environment") != settings.MELHOR_ENVIO_ENVIRONMENT
        or shipment.quote.get("client_id") != settings.MELHOR_ENVIO_CLIENT_ID
        or not shipping.connected()
    ):
        raise shipping.ShippingUnavailable()


def label_command(shipment, action, operator, fiscal_reference=""):
    company_id = shipment.unit.company_id
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=company_id)
        shipment = Shipment.objects.select_for_update().select_related("order").get(pk=shipment.pk)
        require_context(shipment)
        start, pending = PACKING_ACTIONS[action]
        if (
            shipment.order.financial_state not in CLEARED
            or shipment.disputed_at
            or not prepared_shipment(shipment, packaging=True)
            or shipment.label_state != start
        ):
            raise Conflict("Confira a produção, o pagamento e o estado da etiqueta.")
        if fiscal_reference:
            shipment.fiscal_reference = fiscal_reference
        if action == "CART" and not shipment.fiscal_reference:
            raise Conflict("Informe a chave da NF-e aplicável à remessa.")
        shipment.label_state = pending
        shipment.save(update_fields=["label_state", "fiscal_reference"])
        CommerceEvent.objects.create(
            operator=operator,
            order=shipment.order,
            shipment=shipment,
            kind="LABEL_" + action,
        )
    try:
        if action == "CART":
            quote = shipment.quote
            price = shipment.order.plate_cents / 100
            address = {"from": quote["sender"], "to": shipment.address}
            result = shipping.api(
                "POST",
                "/cart",
                {
                    "service": quote["service"],
                    **address,
                    **({"agency": quote["agency"]} if quote.get("agency") else {}),
                    "products": [
                        {
                            "name": "Plaquinha NFC TapServe",
                            "quantity": shipment.quantity,
                            "unitary_value": price,
                        }
                    ],
                    "volumes": [quote["volume"]],
                    "options": {
                        "insurance_value": price * shipment.quantity,
                        "invoice": {"key": shipment.fiscal_reference},
                        "receipt": False,
                        "own_hand": False,
                        "reverse": False,
                        "tags": [{"tag": str(shipment.pk), "url": None}],
                    },
                },
            )
            identifier = UUID(result["id"])
            Shipment.objects.filter(pk=shipment.pk, label_state=pending).update(
                external_id=identifier,
                label_state="CART",
            )
        else:
            path = "checkout" if action == "BUY" else "generate"
            shipping.api("POST", "/shipment/" + path, {"orders": [str(shipment.external_id)]})
    except shipping.ShippingRejected:
        Shipment.objects.filter(pk=shipment.pk, label_state=pending).update(label_state=start)
        raise
    except (ValueError, TypeError, KeyError):
        raise shipping.ShippingUnavailable() from None
    shipment.refresh_from_db()
    reconcile_shipment(shipment)


def attach_label(shipment, identifier):
    require_context(shipment)
    if shipment.label_state != "CART_REVIEW" or shipment.external_id:
        raise Conflict("A remessa não está em conciliação de carrinho.")
    result = shipping.api("GET", f"/orders/{identifier}")
    if result.get("id") != str(identifier) or not any(
        tag.get("tag") == str(shipment.pk) for tag in result.get("tags", [])
    ):
        raise Conflict("O Melhor Envio não vinculou esta etiqueta à remessa.")
    Shipment.objects.filter(pk=shipment.pk, label_state="CART_REVIEW", external_id=None).update(
        external_id=identifier,
        label_state="CART",
    )


def print_label(shipment):
    require_context(shipment)
    if (
        shipment.order.financial_state not in CLEARED
        or shipment.label_state != "GENERATED"
        or shipment.disputed_at
    ):
        raise Conflict("A etiqueta ainda não está disponível para impressão.")
    reply = shipping.api(
        "POST",
        "/shipment/print",
        {
            "orders": [str(shipment.external_id)],
            "mode": "private",
        },
    )
    url = urlsplit(reply.get("url", ""))
    if url.scheme != "https" or url.netloc not in {
        "melhorenvio.com.br",
        "www.melhorenvio.com.br",
        "sandbox.melhorenvio.com.br",
    }:
        raise shipping.ShippingUnavailable()
    return url.geturl()


def cancel_label(shipment, operator, reason):
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=shipment.unit.company_id)
        row = Shipment.objects.select_for_update().select_related("order").get(pk=shipment.pk)
        require_context(row)
        previous = row.label_state
        if (
            not row.external_id
            or row.delivered_at
            or previous not in {"CART", "RELEASED", "GENERATED"}
        ):
            raise Conflict("A etapa da remessa não permite solicitar cancelamento da etiqueta.")
        row.label_state = "CANCEL_REVIEW"
        row.save(update_fields=["label_state"])
        CommerceEvent.objects.create(
            operator=operator,
            order=row.order,
            shipment=row,
            kind="LABEL_CANCEL_REQUESTED",
            detail={"reason": reason},
        )
    try:
        shipping.api(
            "POST",
            "/shipment/cancel",
            {
                "order": {"id": str(row.external_id), "reason_id": 2, "description": reason},
            },
        )
    except shipping.ShippingRejected:
        Shipment.objects.filter(pk=row.pk, label_state="CANCEL_REVIEW").update(label_state=previous)
        raise
    reconcile_shipment(row)


def reconcile_shipment(shipment):
    require_context(shipment)
    if not shipment.external_id:
        return
    observed = timezone.now()
    raw = shipping.api("GET", f"/orders/{shipment.external_id}")
    status = raw.get("status")
    if raw.get("id") != str(shipment.external_id) or status not in STATUS:
        raise shipping.ShippingUnavailable()
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=shipment.unit.company_id)
        row = Shipment.objects.select_for_update().select_related("order").get(pk=shipment.pk)
        if row.checked_at and row.checked_at > observed:
            return
        if status == "delivered":
            delivered = parse_datetime(raw.get("delivered_at") or "")
            if not delivered or timezone.is_naive(delivered) or delivered > timezone.now():
                raise shipping.ShippingUnavailable()
            row.delivered_at = row.delivered_at or delivered
        elif row.delivered_at and status in {"undelivered", "cancelled", "canceled", "suspended"}:
            row.disputed_at = row.disputed_at or timezone.now()
        settled = raw.get("paid_at") or status == "released"
        generated = raw.get("generated_at") or status in {
            "generated",
            "received",
            "posted",
            "delivered",
        }
        if status in {"cancelled", "canceled", "expired"}:
            row.label_state = "CANCELED"
        elif generated and row.label_state != "CANCEL_REVIEW":
            row.label_state = "GENERATED"
        elif settled and row.label_state not in {"GENERATE_REVIEW", "CANCEL_REVIEW"}:
            row.label_state = "RELEASED"
        tracking = raw.get("tracking") or raw.get("self_tracking") or ""
        if isinstance(tracking, str) and len(tracking) <= 100 and tracking:
            row.tracking = tracking
        if row.provider_status != status:
            CommerceEvent.objects.create(
                order=row.order,
                shipment=row,
                kind="SHIPPING_STATUS",
                detail={"from": row.provider_status, "to": status},
            )
        row.provider_status, row.checked_at = status, timezone.now()
        row.save(
            update_fields=[
                "delivered_at",
                "disputed_at",
                "provider_status",
                "checked_at",
                "tracking",
                "label_state",
            ]
        )
        if status == "delivered" and not row.disputed_at:
            try:
                activate(row.pk, "CARRIER")
            except Conflict:
                pass


def process_event(key):
    with transaction.atomic():
        row = (
            ShippingEvent.objects.select_for_update(skip_locked=True)
            .filter(
                pk=key,
                processed_at=None,
                retry_at__lte=timezone.now(),
                attempts__lt=12,
            )
            .first()
        )
        if not row:
            return
        row.attempts += 1
        try:
            with transaction.atomic():
                shipment = Shipment.objects.filter(external_id=row.resource_id).first()
                if shipment:
                    reconcile_shipment(shipment)
                elif (
                    row.kind == "order.created"
                    and Shipment.objects.filter(label_state="CART_REVIEW").exists()
                ):
                    raise shipping.ShippingUnavailable()
            row.processed_at, row.error = timezone.now(), ""
        except (
            shipping.ShippingUnavailable,
            shipping.ShippingRejected,
            DatabaseError,
            ValueError,
            KeyError,
            TypeError,
        ) as exc:
            row.error = type(exc).__name__
            row.retry_at = timezone.now() + timedelta(minutes=min(2**row.attempts, 1440))
            logger.warning("shipping_event_pending", extra={"error_type": row.error})
        row.save(update_fields=["attempts", "processed_at", "error", "retry_at"])
