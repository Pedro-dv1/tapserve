import json
from datetime import date, timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound

from apps.access.services import cipher
from apps.billing import asaas
from apps.billing.checkout import checkout_available, pix_offer_enabled, provider_customer
from apps.billing.entitlements import EXTRA_TABLES, usage_for
from apps.billing.models import (
    BillingCustomer,
    OwnerRegistration,
    PixAuthorization,
    PlanChangeRequest,
)
from apps.billing.reconcile import OPEN, PAID, REVERSED, Unmatched, billing_today, provider_cents
from apps.identity.models import PlatformAuditEvent
from apps.organizations.models import Company
from common.idempotency import Conflict

from .models import CommerceEvent, Contract, PhysicalOrder, ServiceCase

ORDER_PREFIX = "tapserve-physical-"
SUB_PREFIX = "tapserve-activation-"


def customer(contract):
    company_id = contract.subscription.company_id
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=company_id)
        owner = OwnerRegistration.objects.get(company_id=company_id)
        return provider_customer(owner, cipher().decrypt(bytes(contract.tax_ciphertext)).decode())


def lookup(path, **filters):
    response = asaas.api("GET", path, limit=2, **filters)
    rows = response["data"]
    if not isinstance(rows, list) or len(rows) > 1 or response.get("hasMore"):
        raise Unmatched("provider_reference_ambiguous")
    return rows[0] if rows else None


def create_payment(order):
    if not checkout_available():
        raise asaas.AsaasUnavailable()
    with transaction.atomic():
        row = (
            PhysicalOrder.objects.select_for_update(of=("self",))
            .select_related(
                "contract__subscription",
            )
            .get(pk=order.pk)
        )
        if row.financial_state != "PENDING" or row.payment_id or row.checkout_id:
            return
        if not row.total_cents or row.payment_method not in {"CARD", "PIX"}:
            raise Conflict("Defina a condição comercial antes da cobrança.")
        row.financial_state = "CREATING"
        row.provider_checked_at = timezone.now()
        row.save(update_fields=["financial_state", "provider_checked_at"])
    reference = ORDER_PREFIX + str(row.pk)
    try:
        customer_id = customer(row.contract)
    except (asaas.AsaasRejected, asaas.AsaasUnavailable, ValueError, KeyError, TypeError):
        PhysicalOrder.objects.filter(pk=row.pk, financial_state="CREATING").update(
            financial_state="PENDING"
        )
        raise
    try:
        if row.payment_method == "PIX":
            reply = lookup("/payments", externalReference=reference, customer=customer_id)
            if reply is None:
                reply = asaas.api(
                    "POST",
                    "/payments",
                    {
                        "customer": customer_id,
                        "billingType": "PIX",
                        "value": asaas.money(row.total_cents),
                        "dueDate": (billing_today() + timedelta(days=3)).isoformat(),
                        "externalReference": reference,
                        "description": "TapServe • plaquinhas NFC e frete",
                    },
                )
            persist_payment(row, reply)
        else:
            callback = settings.PUBLIC_APP_ORIGIN + "/assinatura/status"
            reply = asaas.api(
                "POST",
                "/checkouts",
                {
                    "customer": customer_id,
                    "chargeTypes": ["DETACHED"],
                    "billingTypes": ["CREDIT_CARD"],
                    "minutesToExpire": 60,
                    "externalReference": reference,
                    "callback": {
                        key: callback for key in ("successUrl", "cancelUrl", "expiredUrl")
                    },
                    "items": [
                        {
                            "name": "Plaquinhas TapServe",
                            "description": "Pedido físico e frete",
                            "quantity": 1,
                            "value": asaas.money(row.total_cents),
                        }
                    ],
                },
            )
            identifier = asaas.resource(reply["id"])
            PhysicalOrder.objects.filter(pk=row.pk, financial_state="CREATING").update(
                financial_state="OPEN",
                checkout_id=identifier,
                checkout_expires_at=timezone.now() + timedelta(minutes=60),
            )
    except asaas.AsaasRejected:
        PhysicalOrder.objects.filter(pk=row.pk, financial_state="CREATING").update(
            financial_state="PENDING"
        )
        raise
    except (asaas.AsaasUnavailable, ValueError, KeyError, TypeError):
        PhysicalOrder.objects.filter(pk=row.pk, financial_state="CREATING").update(
            financial_state="REVIEW"
        )
        raise asaas.AsaasUnavailable() from None


def order_for_reference(value):
    if not isinstance(value, str) or not value.startswith(ORDER_PREFIX):
        return None
    from uuid import UUID

    try:
        return PhysicalOrder.objects.filter(pk=UUID(value.removeprefix(ORDER_PREFIX))).first()
    except ValueError:
        return None


@transaction.atomic
def persist_payment(order, raw, *, observed_since=None):
    row = (
        PhysicalOrder.objects.select_for_update(of=("self",))
        .select_related(
            "contract__subscription",
        )
        .get(pk=order.pk)
    )
    identifier = asaas.resource(raw["id"])
    kind = "PIX" if row.payment_method == "PIX" else "CREDIT_CARD"
    linked = (
        raw.get("externalReference") == ORDER_PREFIX + str(row.pk)
        if kind == "PIX"
        else bool(row.checkout_id and raw.get("checkoutSession") == row.checkout_id)
    )
    if (
        not linked
        or raw.get("subscription")
        or row.payment_id not in (None, identifier)
        or raw.get("billingType") != kind
        or provider_cents(raw["value"]) != row.total_cents
        or not BillingCustomer.objects.filter(
            company_id=row.contract.subscription.company_id,
            external_id=raw.get("customer"),
        ).exists()
    ):
        raise Unmatched("physical_payment_mismatch")
    status = raw["status"]
    if not isinstance(status, str) or len(status) > 40:
        raise ValueError("invalid_payment_status")
    if row.financial_state in {"BONIFIED", "EXTERNAL_PAID"}:
        raise Unmatched("physical_payment_manually_cleared")
    previous = row.financial_state
    if observed_since and row.provider_checked_at and row.provider_checked_at > observed_since:
        return
    row.payment_id = identifier
    row.provider_status = status
    row.provider_checked_at = timezone.now()
    if status in PAID or status == "PARTIALLY_REFUNDED":
        if previous != "REFUNDED":
            row.financial_state = "PAID"
            row.paid_at = row.paid_at or timezone.now()
    elif status in REVERSED:
        row.financial_state = "REFUNDED" if status == "REFUNDED" else "PAYMENT_DISPUTED"
    elif previous not in {"PAID", "REFUNDED", "PAYMENT_DISPUTED"}:
        row.financial_state = "OPEN" if status in OPEN else "REVIEW"
    row.save(
        update_fields=[
            "payment_id",
            "provider_status",
            "provider_checked_at",
            "financial_state",
            "paid_at",
        ]
    )
    if previous != row.financial_state:
        CommerceEvent.objects.create(
            order=row,
            kind="PHYSICAL_PAYMENT_CHANGED",
            detail={"from": previous, "to": row.financial_state, "provider_status": status},
        )
    reconcile_refunds(row, raw)


def reconcile_refunds(order, raw):
    for refund in raw.get("refunds") or []:
        description = refund.get("description") or ""
        if not description.startswith("TapServe return "):
            continue
        case = order.shipments.filter(cases__id__isnull=False).values_list("id", flat=True)
        target = ServiceCase.objects.filter(
            shipment_id__in=case,
            refund_id=description,
            refund_cents=provider_cents(refund["value"]),
            state__in=["REFUND_PENDING", "REFUND_REVIEW"],
        ).first()
        if target and refund["status"] in {"DONE", "CANCELLED"}:
            target.state = "REFUNDED" if refund["status"] == "DONE" else "RETURNED"
            target.save(update_fields=["state"])
            CommerceEvent.objects.create(
                order=order,
                shipment=target.shipment,
                kind="REFUND_" + refund["status"],
                resource=str(target.pk),
            )


def reconcile_order(order):
    observed_since = timezone.now()
    if order.payment_id:
        raw = asaas.api("GET", f"/payments/{asaas.resource(order.payment_id)}")
    elif order.checkout_id:
        raw = lookup("/payments", checkoutSession=order.checkout_id)
    elif order.payment_method == "PIX" and order.financial_state in {"CREATING", "REVIEW"}:
        raw = lookup("/payments", externalReference=ORDER_PREFIX + str(order.pk))
    else:
        PhysicalOrder.objects.filter(pk=order.pk).update(provider_checked_at=timezone.now())
        return
    if raw:
        persist_payment(order, raw, observed_since=observed_since)
    else:
        PhysicalOrder.objects.filter(pk=order.pk).update(provider_checked_at=timezone.now())


def provider_payment(raw, *, observed_since=None):
    reference = raw.get("externalReference")
    order = (
        order_for_reference(reference) or PhysicalOrder.objects.filter(payment_id=raw["id"]).first()
    )
    if not order and raw.get("checkoutSession"):
        order = PhysicalOrder.objects.filter(checkout_id=raw["checkoutSession"]).first()
    if not order:
        return False
    persist_payment(order, raw, observed_since=observed_since)
    return True


def provider_checkout(kind, raw):
    order = (
        order_for_reference(raw.get("externalReference"))
        or PhysicalOrder.objects.filter(
            checkout_id=raw["id"],
        ).first()
    )
    if not order:
        return False
    identifier = asaas.resource(raw["id"])
    with transaction.atomic():
        row = PhysicalOrder.objects.select_for_update().get(pk=order.pk)
        if CommerceEvent.objects.filter(
            order=row, kind="CARD_CHECKOUT_CLOSED", resource=identifier
        ).exists():
            if kind == "CHECKOUT_PAID":
                raise Unmatched("closed_physical_checkout_paid")
            return True
        if row.payment_method != "CARD" or row.checkout_id not in (None, identifier):
            raise Unmatched("physical_checkout_mismatch")
        row.checkout_id = identifier
        if row.financial_state in {"CREATING", "REVIEW", "OPEN"}:
            row.financial_state = "OPEN" if kind == "CHECKOUT_CREATED" else "REVIEW"
        row.save(update_fields=["checkout_id", "financial_state"])
    if kind == "CHECKOUT_PAID":
        reconcile_order(row)
        row.refresh_from_db()
        if not row.payment_id:
            raise Unmatched("physical_checkout_payment_pending")
    elif kind in {"CHECKOUT_EXPIRED", "CHECKOUT_CANCELED"}:
        reconcile_order(row)
        with transaction.atomic():
            row = PhysicalOrder.objects.select_for_update().get(pk=order.pk)
            if row.checkout_id == identifier and not row.payment_id:
                CommerceEvent.objects.create(
                    order=row,
                    kind="CARD_CHECKOUT_CLOSED",
                    resource=identifier,
                    detail={"event": kind},
                )
                row.checkout_id, row.checkout_expires_at, row.financial_state = (
                    None,
                    None,
                    "PENDING",
                )
                row.provider_checked_at = None
                row.save(
                    update_fields=[
                        "checkout_id",
                        "checkout_expires_at",
                        "financial_state",
                        "provider_checked_at",
                    ]
                )
    return True


def provision(contract):
    from .services import digital_pilot_enabled

    if contract.digital_pilot and not digital_pilot_enabled():
        return
    if not checkout_available():
        return
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=contract.subscription.company_id)
        contract.refresh_from_db()
        sub = contract.subscription
        sub.refresh_from_db()
        if not contract.first_due or sub.external_id or sub.provider_canceled_at:
            return
        claim = contract.sync_state == "PENDING" and not sub.cancel_requested_at
        contract.sync_checked_at = timezone.now()
        if claim:
            contract.sync_state = "REVIEW"
        contract.save(update_fields=["sync_state", "sync_checked_at"])
    reference = SUB_PREFIX + str(contract.pk)
    try:
        customer_id = customer(contract)
        raw = lookup("/subscriptions", externalReference=reference, customer=customer_id)
    except (asaas.AsaasUnavailable, asaas.AsaasRejected, ValueError, KeyError, TypeError):
        if claim:
            Contract.objects.filter(pk=contract.pk).update(sync_state="PENDING")
        raise
    if raw is None and claim and contract.first_due > billing_today():
        fields = {
            "customer": customer_id,
            "cycle": "MONTHLY",
            "externalReference": reference,
            "nextDueDate": contract.first_due.isoformat(),
            "value": asaas.money(sub.monthly_cents),
            "description": "TapServe " + sub.plan.name,
        }
        if sub.method == "CARD":
            if not settings.ASAAS_CARD_TOKENIZATION_ENABLED or not contract.card_ciphertext:
                Contract.objects.filter(pk=contract.pk).update(sync_state="BLOCKED")
                return
            fields["billingType"] = "CREDIT_CARD"
            fields.update(json.loads(cipher().decrypt(bytes(contract.card_ciphertext))))
        else:
            fields["billingType"] = "PIX"
            if sub.method == "PIX_OFFER" and not pix_offer_enabled():
                Contract.objects.filter(pk=contract.pk).update(sync_state="BLOCKED")
                return
            fields["pixAutomaticAuthorizationMode"] = (
                "DISABLED" if sub.method == "PIX" else "OPTIONAL"
            )
        try:
            with transaction.atomic():
                Company.objects.select_for_update().get(pk=sub.company_id)
                sub.refresh_from_db()
                if sub.cancel_requested_at:
                    Contract.objects.filter(pk=contract.pk).update(sync_state="CANCELED")
                    return
                raw = asaas.api(
                    "POST", "/subscriptions", fields, timeout=65 if sub.method == "CARD" else 8
                )
                attach_subscription(contract, raw, customer_id)
        except asaas.AsaasRejected:
            Contract.objects.filter(pk=contract.pk).update(sync_state="BLOCKED")
            raise
        return
    if raw:
        attach_subscription(contract, raw, customer_id)


@transaction.atomic
def attach_subscription(contract, raw, customer_id):
    sub = contract.subscription
    Company.objects.select_for_update().get(pk=sub.company_id)
    sub.refresh_from_db()
    identifier = asaas.resource(raw["id"])
    if (
        raw.get("externalReference") != SUB_PREFIX + str(contract.pk)
        or raw.get("customer") != customer_id
        or sub.external_id not in (None, identifier)
        or raw.get("billingType") != ("CREDIT_CARD" if sub.method == "CARD" else "PIX")
        or raw.get("cycle") != "MONTHLY"
        or provider_cents(raw["value"]) != sub.monthly_cents
        or raw.get("deleted") is True
        or raw.get("status") != "ACTIVE"
    ):
        raise Unmatched("physical_subscription_mismatch")
    sub.external_id = identifier
    sub.status = "TRIAL_ACTIVE"
    sub.save(update_fields=["external_id", "status"])
    Contract.objects.filter(pk=contract.pk).update(sync_state="SYNCED")
    CommerceEvent.objects.create(kind="SUBSCRIPTION_SYNCED", resource=str(contract.pk))


def tokenize(contract, credit_card, holder, ip):
    if not (settings.ASAAS_CARD_TOKENIZATION_ENABLED and checkout_available()):
        raise asaas.AsaasUnavailable()
    reply = asaas.api(
        "POST",
        "/creditCard/tokenizeCreditCard",
        {
            "customer": customer(contract),
            "creditCard": credit_card,
            "creditCardHolderInfo": holder,
            "remoteIp": ip,
        },
    )
    token = reply.get("creditCardToken")
    if not isinstance(token, str) or not 1 <= len(token) <= 512:
        raise asaas.AsaasUnavailable()
    authorization = {"creditCardToken": token, "remoteIp": ip}
    if contract.subscription.external_id:
        identifier = asaas.resource(contract.subscription.external_id)
        asaas.api(
            "POST", f"/subscriptions/{identifier}/updateCreditCard", authorization, timeout=65
        )
    Contract.objects.filter(pk=contract.pk).update(
        card_ciphertext=cipher().encrypt(json.dumps(authorization).encode()),
    )


def reconcile_authorizations(sub):
    if sub.method != "PIX_OFFER" or not sub.external_id:
        return
    result = asaas.api(
        "GET", "/pix/automatic/authorizations", subscriptionId=sub.external_id, limit=100
    )
    if result.get("hasMore"):
        raise Unmatched("pix_authorization_list_incomplete")
    customer_id = BillingCustomer.objects.get(company_id=sub.company_id).external_id
    for row in result["data"]:
        if row.get("subscriptionId") != sub.external_id or row.get("customerId") != customer_id:
            raise Unmatched("pix_authorization_not_linked")
        if row.get("status") not in {"CREATED", "ACTIVE", "CANCELLED", "EXPIRED", "REFUSED"}:
            raise Unmatched("pix_authorization_status")
        identifier = asaas.resource(row["id"])
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=sub.company_id)
            previous = PixAuthorization.objects.filter(external_id=identifier).first()
            if previous and (
                previous.subscription_id != sub.pk
                or previous.status in {"CANCELLED", "EXPIRED", "REFUSED"}
                or previous.status == "ACTIVE"
                and row["status"] == "CREATED"
            ):
                continue
            PixAuthorization.objects.update_or_create(
                external_id=identifier,
                defaults={"subscription": sub, "status": row["status"]},
            )


def issue_refund(case, operator, cents):
    from django.db.models import Sum

    order = case.shipment.order
    with transaction.atomic():
        order = PhysicalOrder.objects.select_for_update().get(pk=order.pk)
        case.refresh_from_db()
        total = (
            ServiceCase.objects.filter(
                shipment__order=order,
                state__in=["REFUND_PENDING", "REFUND_REVIEW", "REFUNDED"],
            ).aggregate(total=Sum("refund_cents"))["total"]
            or 0
        )
        if case.state != "RETURNED" or not order.payment_id or cents + total > order.total_cents:
            raise Conflict("A devolução ou o valor do estorno precisa de revisão.")
        tag = "TapServe return " + str(case.pk)
        case.refund_cents, case.refund_id, case.state = cents, tag, "REFUND_REVIEW"
        case.save(update_fields=["refund_cents", "refund_id", "state"])
        CommerceEvent.objects.create(
            order=order,
            shipment=case.shipment,
            operator=operator,
            kind="REFUND_REQUESTED",
            resource=str(case.pk),
            detail={"cents": cents},
        )
    try:
        raw = asaas.api(
            "POST",
            f"/payments/{asaas.resource(order.payment_id)}/refund",
            {
                "value": asaas.money(cents),
                "description": tag,
            },
        )
    except asaas.AsaasRejected:
        ServiceCase.objects.filter(pk=case.pk, state="REFUND_REVIEW").update(state="RETURNED")
        raise
    ServiceCase.objects.filter(pk=case.pk, state="REFUND_REVIEW").update(state="REFUND_PENDING")
    persist_payment(order, raw)


def plan_change_row(identifier):
    row = (
        PlanChangeRequest.objects.filter(pk=identifier)
        .values_list(
            "subscription__company_id",
            flat=True,
        )
        .first()
    )
    if not row:
        raise NotFound()
    Company.objects.select_for_update().get(pk=row)
    return (
        PlanChangeRequest.objects.select_for_update(of=("self",))
        .select_related(
            "subscription",
            "target",
        )
        .get(pk=identifier)
    )


def remote_plan_change(row):
    sub = row.subscription
    if sub.method == "PIX_OFFER":
        reconcile_authorizations(sub)
    if (
        not sub.external_id
        or sub.cancel_requested_at
        or sub.provider_canceled_at
        or sub.status not in {"TRIAL_ACTIVE", "ACTIVE"}
        or (sub.method == "CARD" and not settings.ASAAS_CARD_TOKENIZATION_ENABLED)
        or (
            sub.method == "PIX_OFFER"
            and sub.authorizations.filter(status__in=["ACTIVE", "CREATED"]).exists()
        )
        or not row.requested_cents
        or row.requested_blocks is None
    ):
        raise Conflict("Regularize a assinatura e as autorizações antes da alteração.")
    usage = usage_for(sub.company_id)
    if (
        usage["units"] > row.target.unit_limit
        or usage["tables"] > row.target.table_limit + row.requested_blocks * EXTRA_TABLES
    ):
        raise Conflict("A capacidade solicitada não comporta as mesas ou unidades atuais.")
    path = f"/subscriptions/{asaas.resource(sub.external_id)}"
    remote = asaas.api("GET", path)
    if (
        remote.get("id") != sub.external_id
        or remote.get("status") != "ACTIVE"
        or not BillingCustomer.objects.filter(
            company_id=sub.company_id, external_id=remote.get("customer")
        ).exists()
    ):
        raise Conflict("A assinatura no Asaas precisa de conciliação.")
    return path, remote


def apply_plan_change(identifier, operator, reason):
    with transaction.atomic():
        row = plan_change_row(identifier)
        if row.resolved_at:
            return
        if row.effective_due is None:
            _, remote = remote_plan_change(row)
            effective_due = date.fromisoformat(remote["nextDueDate"])
            if (
                effective_due <= billing_today()
                or provider_cents(remote["value"]) != row.subscription.monthly_cents
                or PlanChangeRequest.objects.filter(
                    subscription=row.subscription,
                    resolved_at__isnull=False,
                    effective_due__gte=effective_due,
                ).exists()
            ):
                raise Conflict(
                    "O próximo ciclo já está em processamento ou precisa de conciliação."
                )
            row.previous_cents, row.effective_due = row.subscription.monthly_cents, effective_due
            row.save(update_fields=["previous_cents", "effective_due"])
            PlatformAuditEvent.objects.create(
                operator=operator,
                action="BILLING_PLAN_CHANGE_STARTED",
                resource_id=str(row.pk),
                reason=reason,
            )
    with transaction.atomic():
        row = plan_change_row(identifier)
        if row.resolved_at:
            return
        path, remote = remote_plan_change(row)
        cents = provider_cents(remote["value"])
        if cents == row.previous_cents:
            if (
                date.fromisoformat(remote["nextDueDate"]) != row.effective_due
                or row.effective_due <= billing_today()
            ):
                raise Conflict("O próximo ciclo mudou durante a conciliação.")
            remote = asaas.api(
                "PUT",
                path,
                {
                    "value": asaas.money(row.requested_cents),
                    "updatePendingPayments": False,
                },
            )
            if remote.get("nextDueDate") != row.effective_due.isoformat():
                raise Conflict("O vencimento informado pelo Asaas precisa de revisão.")
        if (
            remote.get("id") != row.subscription.external_id
            or provider_cents(remote["value"]) != row.requested_cents
        ):
            raise asaas.AsaasUnavailable()
        sub = row.subscription
        sub.plan, sub.monthly_cents, sub.extra_table_blocks = (
            row.target,
            row.requested_cents,
            row.requested_blocks,
        )
        sub.save(update_fields=["plan", "monthly_cents", "extra_table_blocks"])
        row.resolution, row.resolved_at = reason, timezone.now()
        row.save(update_fields=["resolution", "resolved_at"])
        PlatformAuditEvent.objects.create(
            operator=operator,
            action="BILLING_PLAN_CHANGE_APPLIED",
            resource_id=str(row.pk),
            reason=reason,
        )
