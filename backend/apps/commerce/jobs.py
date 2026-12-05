import logging
from datetime import timedelta

from cryptography.fernet import InvalidToken
from django.db.models import F, Q
from django.utils import timezone
from rest_framework.exceptions import APIException

from apps.billing import checkout

from . import logistics, payments, shipping
from .models import Contract, FreightQuote, PhysicalOrder, Shipment, ShippingEvent
from .services import expire_codes

logger = logging.getLogger("tapserve.commerce")


def attempt(handler, row):
    try:
        handler(row)
    except (APIException, InvalidToken, KeyError, TypeError, ValueError) as error:
        logger.warning("commerce_provider_job_pending", extra={"error_type": type(error).__name__})


def run():
    now = timezone.now()
    expire_codes(now)
    FreightQuote.objects.filter(expires_at__lte=now).delete()
    if shipping.connected():
        attempt(lambda _: shipping.access_token(), None)
        for key in (
            ShippingEvent.objects.filter(
                processed_at=None,
                retry_at__lte=now,
                attempts__lt=12,
            )
            .order_by("retry_at")
            .values_list("pk", flat=True)[:30]
        ):
            logistics.process_event(key)
        for shipment in (
            Shipment.objects.exclude(external_id=None)
            .filter(
                Q(checked_at__isnull=True) | Q(checked_at__lte=now - timedelta(minutes=30)),
                Q(delivered_at__isnull=True) | Q(label_state="GENERATED", accepted_at__isnull=True),
            )
            .order_by(F("checked_at").asc(nulls_first=True), "pk")[:20]
        ):
            attempt(logistics.reconcile_shipment, shipment)
    if not checkout.checkout_available():
        return
    cutoff = now - timedelta(minutes=15)
    for contract in (
        Contract.objects.filter(
            first_due__isnull=False,
            subscription__external_id=None,
            sync_state__in=["PENDING", "REVIEW"],
        )
        .filter(Q(sync_checked_at__isnull=True) | Q(sync_checked_at__lte=cutoff))
        .order_by(
            F("sync_checked_at").asc(nulls_first=True),
            "pk",
        )[:15]
    ):
        attempt(payments.provision, contract)
    for order in (
        PhysicalOrder.objects.filter(
            Q(financial_state="PENDING", payment_method__in=["PIX", "CARD"])
            | Q(financial_state__in=["CREATING", "REVIEW", "OPEN", "PAYMENT_DISPUTED"])
            | Q(shipments__cases__state__in=["REFUND_PENDING", "REFUND_REVIEW"]),
        )
        .filter(Q(provider_checked_at__isnull=True) | Q(provider_checked_at__lte=cutoff))
        .order_by(
            F("provider_checked_at").asc(nulls_first=True),
            "pk",
        )
        .distinct()[:20]
    ):
        if order.financial_state == "PENDING":
            attempt(payments.create_payment, order)
        else:
            attempt(payments.reconcile_order, order)
