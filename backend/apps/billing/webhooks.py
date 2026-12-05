import json
import logging
import re
import uuid
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.db import DatabaseError, transaction
from django.http import JsonResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.utils.dateparse import parse_datetime
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.organizations.models import Company

from . import asaas
from .models import (
    BillingCustomer,
    CheckoutSession,
    Payment,
    PixAuthorization,
    Subscription,
    WebhookEvent,
)
from .reconcile import (
    OPEN,
    ZONE,
    Unmatched,
    attach_card,
    checkout_payments,
    persist_payment,
    refresh_state,
)

logger = logging.getLogger("tapserve.billing")
MAX_BODY = 256 * 1024
EVENT_ID = re.compile(r"[A-Za-z0-9_&.:-]{1,160}")
EVENT_TYPE = re.compile(r"[A-Z0-9_]{1,90}")
PIX_PREFIX = "PIX_AUTOMATIC_RECURRING_"
SUBSCRIPTION_EVENTS = {
    "SUBSCRIPTION_CREATED",
    "SUBSCRIPTION_UPDATED",
    "SUBSCRIPTION_INACTIVATED",
    "SUBSCRIPTION_DELETED",
}
CHECKOUT_EVENTS = {"CHECKOUT_CREATED", "CHECKOUT_PAID", "CHECKOUT_CANCELED", "CHECKOUT_EXPIRED"}
PROJECT = {
    "checkout": {"id", "status", "externalReference"},
    "subscription": {"id", "status", "externalReference", "customer", "deleted"},
    "payment": {"id", "subscription", "checkoutSession", "externalReference"},
    "authorization": {"id", "subscriptionId", "customerId", "status"},
    "paymentInstruction": {"id", "paymentId", "status"},
    "eligibility": {"status"},
}


@csrf_exempt
@require_POST
@never_cache
def asaas_webhook(request):
    token = settings.ASAAS_WEBHOOK_TOKEN
    if not asaas.webhook_configured() or not constant_time_compare(
        token, request.headers.get("asaas-access-token", "")
    ):
        return JsonResponse({}, status=403)
    if settings.AUTHENTICATION_REQUIRE_HTTPS and not request.is_secure():
        return JsonResponse({}, status=403)
    if request.content_type != "application/json":
        return JsonResponse({}, status=415)
    try:
        if int(request.META.get("CONTENT_LENGTH") or 0) > MAX_BODY:
            return JsonResponse({}, status=413)
        body = request.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            return JsonResponse({}, status=413)
        incoming = json.loads(body)
        if not isinstance(incoming, dict):
            raise ValueError()
        external_id, event_type = incoming.get("id"), incoming.get("event")
        if not (
            isinstance(external_id, str)
            and EVENT_ID.fullmatch(external_id)
            and isinstance(event_type, str)
            and EVENT_TYPE.fullmatch(event_type)
        ):
            raise ValueError()
        payload: dict[str, Any] = {}
        date_created = incoming.get("dateCreated")
        if (
            isinstance(date_created, str)
            and len(date_created) <= 40
            and parse_datetime(date_created)
        ):
            payload["dateCreated"] = date_created
        resource_id = ""
        # Store only the fields needed to correlate and replay. Card details and payer PII are excluded.
        for name, fields in PROJECT.items():
            resource = incoming.get(name)
            if resource is None:
                continue
            if not isinstance(resource, dict):
                raise ValueError()
            payload[name] = {
                key: value
                for key, value in resource.items()
                if key in fields
                and (type(value) is bool or isinstance(value, str) and len(value) <= 100)
            }
            if payload[name].get("id"):
                resource_id = asaas.resource(payload[name]["id"])
        if (
            event_type.startswith("PAYMENT_")
            and not payload.get("payment", {}).get("id")
            or event_type in SUBSCRIPTION_EVENTS
            and not payload.get("subscription", {}).get("id")
            or event_type in CHECKOUT_EVENTS
            and not payload.get("checkout", {}).get("id")
        ):
            raise ValueError()
    except (ValueError, RecursionError):
        return JsonResponse({}, status=400)
    try:
        WebhookEvent.objects.get_or_create(
            external_id=external_id,
            defaults={
                "event_type": event_type,
                "resource_id": resource_id,
                "payload": payload,
                "retry_at": timezone.now(),
            },
        )
    except DatabaseError as error:
        logger.warning(
            "billing_event_persistence_failed",
            extra={
                "request_id": request.META.get("tapserve.request_id", ""),
                "error_type": type(error).__name__,
            },
        )
        return JsonResponse({}, status=503)
    return JsonResponse({})


def attempt_by_reference(reference):
    try:
        key = uuid.UUID(reference) if reference else None
    except (ValueError, TypeError):
        return None
    return (
        CheckoutSession.objects.select_related("subscription").filter(pk=key).first()
        if key
        else None
    )


def process_checkout(event_type, raw):
    from apps.commerce.payments import provider_checkout

    if provider_checkout(event_type, raw):
        return
    external_id = asaas.resource(raw.get("id"))
    attempt = (
        CheckoutSession.objects.select_related("subscription")
        .filter(external_id=external_id, method="CARD")
        .first()
    )
    attempt = attempt or attempt_by_reference(raw.get("externalReference"))
    if not attempt or attempt.method != "CARD":
        raise Unmatched("checkout_not_linked")
    company_id = attempt.subscription.company_id
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=company_id)
        attempt.refresh_from_db()
        if attempt.external_id and attempt.external_id != external_id:
            raise Unmatched("checkout_id_conflict")
        attempt.external_id = external_id
        if event_type == "CHECKOUT_PAID":
            attempt.status = "PAID"
        elif attempt.status != "PAID":
            if event_type == "CHECKOUT_CREATED" and attempt.status in {"CREATING", "REVIEW"}:
                attempt.status = "OPEN"
            elif event_type == "CHECKOUT_EXPIRED":
                attempt.status = "EXPIRED"
            elif event_type == "CHECKOUT_CANCELED":
                attempt.status = "CANCELED"
        attempt.save(update_fields=["status", "external_id"])
    if event_type == "CHECKOUT_PAID":
        observed_since = timezone.now()
        payments = checkout_payments(attempt)
        if not payments:
            raise Unmatched("checkout_payment_not_visible")
        for raw_payment in payments:
            sub = attach_card(attempt, raw_payment)
            persist_payment(sub, raw_payment, observed_since=observed_since)


def process_subscription(event_type, raw):
    external_id = asaas.resource(raw.get("id"))
    sub = Subscription.objects.filter(external_id=external_id).first()
    attempt = attempt_by_reference(raw.get("externalReference")) if not sub else None
    if not sub and attempt and attempt.method != "CARD":
        sub = attempt.subscription
    if not sub:
        from apps.commerce.payments import SUB_PREFIX

        if (raw.get("externalReference") or "").startswith(SUB_PREFIX):
            # The worker verifies the provider resource before attaching the new contract.
            return
        raise Unmatched("subscription_not_linked")
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=sub.company_id)
        sub.refresh_from_db()
        if not BillingCustomer.objects.filter(
            company_id=sub.company_id, external_id=raw.get("customer")
        ).exists():
            raise Unmatched("subscription_customer_conflict")
        if attempt:
            if sub.checkouts.order_by("-created_at").first() != attempt or (
                sub.external_id and sub.external_id != external_id
            ):
                raise Unmatched("subscription_id_conflict")
            attempt.external_id = external_id
            attempt.status = "OPEN"
            attempt.save(update_fields=["external_id", "status"])
            sub.external_id = external_id
        if event_type == "SUBSCRIPTION_DELETED" or raw.get("deleted") is True:
            sub.provider_canceled_at = sub.provider_canceled_at or timezone.now()
            sub.payments.filter(status__in=OPEN).update(
                status="DELETED", reconciled_at=timezone.now()
            )
        else:
            sub.provider_inactive = raw.get("status") == "INACTIVE"
        sub.save(update_fields=["external_id", "provider_canceled_at", "provider_inactive"])
        refresh_state(sub)


def process_payment(event_type, raw):
    external_id = asaas.resource(raw.get("id"))
    observed_since = timezone.now()
    try:
        current = asaas.api("GET", f"/payments/{external_id}")
    except asaas.AsaasRejected as error:
        if error.provider_status == 404 and event_type == "PAYMENT_DELETED":
            # The Asaas delete notification is authoritative where the resource no longer exists.
            prior = Payment.objects.filter(external_id=external_id).first()
            if prior:
                with transaction.atomic():
                    Company.objects.select_for_update().get(pk=prior.subscription.company_id)
                    deleted = Payment.objects.filter(
                        pk=prior.pk, reconciled_at__lte=observed_since, status__in=OPEN
                    ).update(status="DELETED", reconciled_at=timezone.now())
                    if deleted:
                        refresh_state(prior.subscription)
            return
        raise
    if current.get("id") != external_id:
        raise Unmatched("payment_id_conflict")
    from apps.commerce.payments import provider_payment

    if provider_payment(current, observed_since=observed_since):
        return
    subscription_id = asaas.resource(current.get("subscription"))
    sub = Subscription.objects.filter(external_id=subscription_id).first()
    if not sub:
        checkout_id = raw.get("checkoutSession") or current.get("checkoutSession")
        attempt = (
            CheckoutSession.objects.select_related("subscription")
            .filter(
                external_id=checkout_id,
                method="CARD",
            )
            .first()
            if checkout_id
            else None
        )
        if not attempt or not any(
            row.get("id") == external_id for row in checkout_payments(attempt)
        ):
            raise Unmatched("payment_not_linked")
        sub = attach_card(attempt, current)
    persist_payment(sub, current, observed_since=observed_since)


def process_pix(event_type, payload):
    if event_type.endswith("ELIGIBILITY_UPDATED"):
        if payload.get("eligibility", {}).get("status") not in {"ELIGIBLE", "INELIGIBLE"}:
            raise ValueError("eligibility_invalid")
        return
    if "_AUTHORIZATION_" in event_type:
        raw = payload["authorization"]
        external_id = asaas.resource(raw.get("id"))
        sub = Subscription.objects.filter(
            external_id=raw.get("subscriptionId"), method="PIX_OFFER"
        ).first()
        if (
            not sub
            or not BillingCustomer.objects.filter(
                company_id=sub.company_id,
                external_id=raw.get("customerId"),
            ).exists()
        ):
            raise Unmatched("pix_authorization_not_linked")
        status = raw.get("status")
        if status not in {"CREATED", "ACTIVE", "CANCELLED", "EXPIRED", "REFUSED"}:
            raise ValueError("pix_authorization_status")
        observed = parse_datetime(payload.get("dateCreated", ""))
        if observed and timezone.is_naive(observed):
            observed = timezone.make_aware(observed, ZONE)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=sub.company_id)
            existing = PixAuthorization.objects.filter(external_id=external_id).first()
            if existing and existing.subscription_id != sub.pk:
                raise Unmatched("pix_authorization_conflict")
            if existing and (
                existing.event_time
                and observed
                and existing.event_time > observed
                or existing.status in {"CANCELLED", "EXPIRED", "REFUSED"}
                and status in {"CREATED", "ACTIVE"}
                or existing.status == "ACTIVE"
                and status == "CREATED"
            ):
                return
            PixAuthorization.objects.update_or_create(
                external_id=external_id,
                defaults={"subscription": sub, "status": status, "event_time": observed},
            )
    elif "_PAYMENT_INSTRUCTION_" in event_type:
        raw = payload["paymentInstruction"]
        status = raw.get("status")
        if status not in {"AWAITING_REQUEST", "SCHEDULED", "CANCELLED", "REFUSED", "DONE"}:
            raise ValueError("pix_instruction_status")
        payment = Payment.objects.filter(
            external_id=asaas.resource(raw.get("paymentId")),
            subscription__method="PIX_OFFER",
        ).first()
        if not payment:
            raise Unmatched("pix_instruction_not_linked")
        if payment.instruction_status in {"CANCELLED", "REFUSED", "DONE"} and status in {
            "AWAITING_REQUEST",
            "SCHEDULED",
        }:
            return
        if payment.instruction_status != "SCHEDULED" or status != "AWAITING_REQUEST":
            Payment.objects.filter(pk=payment.pk).update(instruction_status=status)


def process_event(event_id):
    with transaction.atomic():
        event = (
            WebhookEvent.objects.select_for_update(skip_locked=True)
            .filter(
                pk=event_id,
                processed_at__isnull=True,
                retry_at__lte=timezone.now(),
            )
            .first()
        )
        if event is None:
            return
        event.attempts += 1
        name, payload = event.event_type, event.payload
        try:
            with transaction.atomic():
                if name in CHECKOUT_EVENTS:
                    process_checkout(name, payload["checkout"])
                elif name in SUBSCRIPTION_EVENTS:
                    process_subscription(name, payload["subscription"])
                elif name.startswith(PIX_PREFIX):
                    process_pix(name, payload)
                elif name.startswith("PAYMENT_"):
                    from apps.commerce.models import PhysicalOrder
                    from apps.commerce.payments import ORDER_PREFIX

                    payment = payload.get("payment", {})
                    if (
                        payment.get("subscription")
                        or payment.get("checkoutSession")
                        or (payment.get("externalReference") or "").startswith(ORDER_PREFIX)
                        or PhysicalOrder.objects.filter(payment_id=payment.get("id")).exclude(
                            payment_id=None
                        ).exists()
                        or (
                            payment.get("id")
                            and Payment.objects.filter(external_id=payment["id"]).exists()
                        )
                    ):
                        process_payment(name, payment)
            event.processed_at = timezone.now()
            event.error = ""
        except (
            asaas.AsaasRejected,
            asaas.AsaasUnavailable,
            DatabaseError,
            KeyError,
            TypeError,
            ValueError,
        ) as error:
            event.error = str(error) if isinstance(error, Unmatched) else type(error).__name__
            event.retry_at = timezone.now() + timedelta(
                minutes=min(2 ** min(event.attempts, 10), 1440)
            )
            logger.warning("billing_event_pending", extra={"error_type": event.error})
        event.save(update_fields=["attempts", "error", "retry_at", "processed_at"])
