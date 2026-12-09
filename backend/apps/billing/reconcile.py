from calendar import monthrange
from contextlib import contextmanager
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

from django.db import connection, transaction
from django.db.models import Q
from django.utils import timezone

from apps.identity.models import AuditEvent
from apps.organizations.models import Company

from . import asaas
from .entitlements import grace_days
from .models import BillingCustomer, OnboardingProgress, Payment, Subscription

ZONE = ZoneInfo("America/Sao_Paulo")
PAID = {"CONFIRMED", "RECEIVED"}
OPEN = {"PENDING", "OVERDUE", "AUTHORIZED", "AWAITING_RISK_ANALYSIS", "DUNNING_REQUESTED"}
PIX_PAYABLE = {"PENDING", "OVERDUE"}
REVERSED = {
    "REFUNDED",
    "REFUND_REQUESTED",
    "REFUND_IN_PROGRESS",
    "CHARGEBACK_REQUESTED",
    "CHARGEBACK_DISPUTE",
    "AWAITING_CHARGEBACK_REVERSAL",
}


class Unmatched(ValueError):
    pass


def billing_today():
    return timezone.localdate(timezone=ZONE)


def next_month(day):
    year = day.year + (day.month == 12)
    month = day.month % 12 + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def provider_cents(value):
    try:
        cents = Decimal(str(value)) * 100
        if not cents.is_finite() or cents != cents.to_integral_value() or not 0 < cents < 2**31:
            raise ValueError("invalid_amount")
        return int(cents)
    except (InvalidOperation, TypeError) as error:
        raise ValueError("invalid_amount") from error


def compromised_payment(payments, today):
    return payments.filter(
        status__in=REVERSED | {"AMOUNT_MISMATCH"},
        due_date__gt=today - timedelta(days=32),
        due_date__lte=today,
    ).exists()


def refresh_state(sub, *, verified=False):
    today = billing_today()
    contract = getattr(sub, "commercial_contract", None)
    payments = sub.payments.order_by("due_date", "pk")
    paid = list(
        payments.filter(status__in=PAID, due_date__lte=today).values_list("due_date", flat=True)
    )
    paid_until = next_month(paid[-1]) if paid else None
    open_debt = payments.filter(status__in=OPEN | {"AMOUNT_MISMATCH"}, due_date__lte=today)
    oldest = open_debt.order_by("due_date").values_list("due_date", flat=True).first()
    compromised = compromised_payment(payments, today)
    next_collection = payments.filter(status__in=OPEN).values_list("due_date", flat=True).first()
    previous = sub.status
    if contract and sub.provider_canceled_at:
        state = "CANCELED"
    elif sub.provider_canceled_at:
        state = (
            "CANCEL_SCHEDULED"
            if paid_until and today < paid_until and not compromised
            else "CANCELED"
        )
    elif compromised and verified:
        state = "SUSPENDED"
    elif contract and sub.external_id and not paid_until and contract.first_due:
        if previous == "SUSPENDED" or (
            verified and (sub.provider_inactive or oldest and today > oldest + timedelta(days=7))
        ):
            state = "SUSPENDED"
        elif today > contract.first_due:
            state = "PAST_DUE"
        else:
            state = "TRIAL_ACTIVE"
    elif not paid_until:
        state = "SUSPENDED" if previous == "SUSPENDED" else "PENDING_PAYMENT"
    elif oldest and today > oldest + timedelta(days=7 if contract else grace_days()) and verified:
        state = "SUSPENDED"
    elif oldest and today > oldest:
        state = "SUSPENDED" if previous == "SUSPENDED" else "PAST_DUE"
    elif today < paid_until:
        state = "CANCEL_SCHEDULED" if sub.cancel_requested_at else "ACTIVE"
    elif verified and (
        sub.provider_inactive or (not contract and today > paid_until + timedelta(days=grace_days()))
    ):
        state = "SUSPENDED"
    else:
        state = "SUSPENDED" if previous == "SUSPENDED" else "PAST_DUE"
    if sub.plan.internal_test and not asaas.configured():
        state = "SUSPENDED"
    sub.paid_until, sub.next_due_date, sub.status = (
        paid_until, next_collection or paid_until or (contract.first_due if contract else None), state,
    )
    sub.save(update_fields=["paid_until", "next_due_date", "status"])
    if state != previous:
        unit_id = (
            OnboardingProgress.objects.filter(company_id=sub.company_id)
            .values_list("unit_id", flat=True)
            .first()
        )
        if unit_id:
            AuditEvent.objects.create(
                unit_id=unit_id,
                action="BILLING_STATUS_CHANGED",
                details={"from": previous, "to": state},
            )


def checkout_payments(attempt):
    external = asaas.resource(attempt.external_id)
    data = asaas.api("GET", "/payments", checkoutSession=external, limit=100)
    if data.get("hasMore"):
        raise Unmatched("checkout_has_extra_payments")
    return data["data"]


@contextmanager
def claim_reconciliation(sub, interval):
    # A nonblocking session lock also covers slow provider requests beyond the cooldown.
    lock_id = -sub.pk
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_try_advisory_lock(%s)", [lock_id])
        acquired = cursor.fetchone()[0]
    if not acquired:
        yield False
        return
    try:
        now = timezone.now()
        claimed = (
            Subscription.objects.filter(pk=sub.pk)
            .filter(Q(last_polled_at__isnull=True) | Q(last_polled_at__lte=now - interval))
            .update(last_polled_at=now)
        )
        yield claimed == 1
    finally:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_unlock(%s)", [lock_id])


def attach_card(attempt, raw):
    candidate = attempt.subscription
    external_id = asaas.resource(raw.get("subscription"))
    customer_id = asaas.resource(raw.get("customer"))
    if raw.get("billingType") != "CREDIT_CARD" or provider_cents(raw["value"]) != attempt.cents:
        raise Unmatched("checkout_amount_or_method")
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=candidate.company_id)
        candidate.refresh_from_db()
        active_attempt = candidate.checkouts.order_by("-created_at").first()
        if (
            active_attempt is None
            or active_attempt.pk != attempt.pk
            or (candidate.external_id and candidate.external_id != external_id)
        ):
            raise Unmatched("checkout_subscription_conflict")
        customer, _ = BillingCustomer.objects.get_or_create(
            company_id=candidate.company_id, defaults={"external_id": customer_id}
        )
        if customer.external_id != customer_id:
            raise Unmatched("checkout_customer_conflict")
        candidate.external_id = external_id
        candidate.save(update_fields=["external_id"])
        return candidate


def persist_payment(sub, raw, *, update_state=True, observed_since=None):
    external_id = asaas.resource(raw.get("id"))
    cents = provider_cents(raw["value"])
    due_date = date.fromisoformat(raw["dueDate"])
    provider_status = raw.get("status")
    if not isinstance(provider_status, str) or len(provider_status) > 40:
        raise ValueError("invalid_status")
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=sub.company_id)
        sub.refresh_from_db()
        contract = getattr(sub, "commercial_contract", None)
        if contract and (not contract.first_due or due_date < contract.first_due):
            raise Unmatched("payment_precedes_activation_schedule")
        expected_type = "CREDIT_CARD" if sub.method == "CARD" else "PIX"
        if (
            raw.get("subscription") != sub.external_id
            or raw.get("billingType") != expected_type
            or not BillingCustomer.objects.filter(
                company_id=sub.company_id, external_id=raw.get("customer")
            ).exists()
        ):
            raise Unmatched("payment_ownership_conflict")
        prior = Payment.objects.filter(external_id=external_id).first()
        if prior and prior.subscription_id != sub.pk:
            raise Unmatched("payment_subscription_conflict")
        expected_cents = sub.monthly_cents
        if contract:
            revision = sub.planchangerequest_set.filter(
                resolved_at__isnull=False, effective_due__gt=due_date, previous_cents__isnull=False,
            ).order_by("effective_due", "pk").values_list("previous_cents", flat=True).first()
            if revision is not None:
                expected_cents = revision
        status = (
            "DELETED"
            if raw.get("deleted") is True or sub.provider_canceled_at and provider_status in OPEN
            else "AMOUNT_MISMATCH"
            if cents != expected_cents
            else provider_status
        )
        # Preserve a write that landed during this read, while retaining confirmed advances.
        if (
            prior
            and observed_since
            and prior.reconciled_at > observed_since
            and status != "REFUNDED"
            and not (prior.status in OPEN and status in PAID)
        ):
            return
        if prior and (
            prior.status == "REFUNDED"
            and status != "REFUNDED"
            or prior.status in PAID
            and status in OPEN
            or prior.status == "RECEIVED"
            and status == "CONFIRMED"
        ):
            return
        Payment.objects.update_or_create(
            external_id=external_id,
            defaults={
                "subscription": sub,
                "cents": cents,
                "due_date": due_date,
                "status": status,
                "confirmed_at": (prior.confirmed_at if prior else None)
                or (timezone.now() if status in PAID else None),
                "invoice_url": asaas.hosted_document(raw.get("invoiceUrl")),
                "receipt_url": asaas.hosted_document(raw.get("transactionReceiptUrl")),
            },
        )
        if update_state:
            refresh_state(sub, verified=status in REVERSED)


def reconcile_subscription(sub):
    observed_since = timezone.now()
    external_id = asaas.resource(sub.external_id)
    was_inactive = sub.provider_inactive
    current = asaas.api("GET", f"/subscriptions/{external_id}")
    if (
        current.get("id") != external_id
        or not BillingCustomer.objects.filter(
            company_id=sub.company_id, external_id=current.get("customer")
        ).exists()
    ):
        raise Unmatched("subscription_ownership_conflict")
    offset = 0
    payments = []
    while True:
        listing = asaas.api(
            "GET",
            f"/subscriptions/{external_id}/payments",
            offset=offset,
            limit=100,
        )
        rows = listing["data"]
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise ValueError("invalid_payment_list")
        payments.extend(rows)
        if not listing.get("hasMore"):
            break
        if not rows or offset >= 1000:
            raise ValueError("incomplete_payment_list")
        offset += len(rows)
    # The account must be reached and current dues reconciled before suspension.
    # A missing charge in a paginated provider response never becomes a confirmed debt.
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=sub.company_id)
        sub.refresh_from_db()
        if sub.external_id != external_id:
            raise Unmatched("subscription_id_conflict")
        remote_status = current.get("status")
        if sub.provider_inactive == was_inactive and remote_status in {
            "ACTIVE",
            "INACTIVE",
            "EXPIRED",
        }:
            sub.provider_inactive = remote_status != "ACTIVE"
        if current.get("deleted") is True:
            sub.provider_canceled_at = sub.provider_canceled_at or timezone.now()
            sub.payments.filter(status__in=OPEN, reconciled_at__lte=observed_since).update(
                status="DELETED", reconciled_at=timezone.now()
            )
        sub.save(update_fields=["provider_canceled_at", "provider_inactive"])
        for raw in payments:
            persist_payment(sub, raw, update_state=False, observed_since=observed_since)
        refresh_state(sub, verified=True)
    if getattr(sub, "commercial_contract", None):
        from apps.commerce.payments import reconcile_authorizations

        reconcile_authorizations(sub)
