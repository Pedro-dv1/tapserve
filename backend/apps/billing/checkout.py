from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.identity.models import AuditEvent
from apps.organizations.models import Company
from common.idempotency import Conflict

from . import asaas
from .entitlements import EXTRA_CENTS, EXTRA_TABLES, usage_for
from .models import BillingCustomer, CheckoutSession, OwnerRegistration, Plan, Subscription

RETRYABLE = {"CANCELED", "EXPIRED", "REJECTED"}
MAX_EXTRA_BLOCKS = 50


def checkout_available():
    return (
        asaas.configured()
        and asaas.webhook_configured()
        and (
            settings.PUBLIC_APP_ORIGIN.startswith("https://")
            or not settings.AUTHENTICATION_REQUIRE_HTTPS
        )
    )


def pix_offer_enabled():
    from .models import WebhookEvent

    if not settings.ASAAS_PIX_OFFER_ENABLED:
        return False
    latest = (
        WebhookEvent.objects.filter(
            event_type="PIX_AUTOMATIC_RECURRING_ELIGIBILITY_UPDATED",
            payload__eligibility__status__in=["ELIGIBLE", "INELIGIBLE"],
        )
        .order_by("-payload__dateCreated", "-received_at")
        .first()
    )
    return latest is None or latest.payload["eligibility"]["status"] == "ELIGIBLE"


def plan_price(plan, method):
    if not plan.internal_test:
        return plan.monthly_cents
    return (
        settings.ASAAS_INTERNAL_TEST_CARD_CENTS
        if method == Subscription.Method.CARD
        else settings.ASAAS_INTERNAL_TEST_PIX_CENTS
    )


def reserve_attempt(staff, data):
    from apps.commerce.services import PLANS, digital_pilot_enabled

    company_id = staff.unit.company_id
    with transaction.atomic():
        company = Company.objects.select_for_update().get(pk=company_id)
        owner = OwnerRegistration.objects.filter(company=company, user=staff.user).first()
        if not owner:
            raise PermissionDenied()
        if (
            (settings.TAPSERVE_PHYSICAL_CHECKOUT_ENABLED or digital_pilot_enabled()
             or settings.ASAAS_ENVIRONMENT == "production")
            and data["plan"] != "INTERNAL_TEST"
            and not CheckoutSession.objects.filter(subscription__company=company).exists()
        ):
            raise PermissionDenied("Use a contratação com pedido de plaquinhas.")
        plan = Plan.objects.filter(code=data["plan"], active=True).first()
        if data["plan"] in PLANS:
            raise ValidationError({"plan": "Use a contratação com pedido de plaquinhas."})
        if plan is None or (
            plan.internal_test and (
                not owner.internal_test or not asaas.configured() or settings.ASAAS_ENVIRONMENT != "sandbox"
            )
        ):
            raise ValidationError({"plan": "Plano indisponível."})
        method = data["method"]
        blocks = data["extra_blocks"]
        if plan.internal_test and blocks:
            raise ValidationError({"extra_blocks": "Adicionais indisponíveis para homologação."})
        if not checkout_available():
            raise asaas.AsaasUnavailable()
        if method == "PIX_OFFER" and not pix_offer_enabled():
            raise ValidationError(
                {"method": "Pix Automático indisponível. Você pode pagar mensalmente via Pix."}
            )
        usage = usage_for(company.pk)
        if (
            usage["tables"] > plan.table_limit + blocks * EXTRA_TABLES
            or usage["units"] > plan.unit_limit
        ):
            raise ValidationError(
                {"plan": "O plano não comporta as mesas ou unidades cadastradas."}
            )
        monthly_cents = plan_price(plan, method) + blocks * EXTRA_CENTS
        sub, _ = Subscription.objects.get_or_create(
            company=company,
            defaults={"plan": plan, "method": method, "monthly_cents": monthly_cents},
        )
        last = sub.checkouts.order_by("-created_at").first()
        if hasattr(sub, "commercial_contract"):
            raise Conflict("Já existe uma contratação vinculada à empresa.")
        if last and last.status not in RETRYABLE:
            if sub.plan_id != plan.pk or sub.method != method or sub.extra_table_blocks != blocks:
                raise Conflict("Já existe uma contratação em andamento para esta empresa.")
            return last, owner, False
        if sub.external_id or sub.cancel_requested_at:
            raise Conflict("Já existe uma assinatura vinculada à empresa.")
        sub.plan, sub.method, sub.monthly_cents, sub.extra_table_blocks = (
            plan,
            method,
            monthly_cents,
            blocks,
        )
        sub.save(update_fields=["plan", "method", "monthly_cents", "extra_table_blocks"])
        attempt = CheckoutSession.objects.create(
            subscription=sub,
            plan=plan,
            method=method,
            cents=monthly_cents,
            expires_at=timezone.now() + timedelta(minutes=60) if method == "CARD" else None,
        )
        AuditEvent.objects.create(
            unit=staff.unit,
            staff=staff,
            action="BILLING_CHECKOUT_CREATED",
            resource_id=str(attempt.pk),
            details={"plan": plan.code, "method": method, "cents": monthly_cents, "blocks": blocks},
        )
        return attempt, owner, True


def provider_customer(owner, tax_id):
    customer = BillingCustomer.objects.filter(company_id=owner.company_id).first()
    if customer:
        return customer.external_id
    ref = "tapserve-company-" + str(owner.company_id)
    candidates = asaas.api("GET", "/customers", externalReference=ref, limit=2).get("data", [])
    if len(candidates) > 1 or (candidates and candidates[0].get("externalReference") != ref):
        raise asaas.AsaasUnavailable()
    data = (
        candidates[0]
        if candidates
        else asaas.api(
            "POST",
            "/customers",
            {
                "name": owner.name,
                "email": owner.email,
                "cpfCnpj": tax_id,
                "externalReference": ref,
                "notificationDisabled": True,
            },
        )
    )
    external_id = asaas.resource(data["id"])
    BillingCustomer.objects.create(company_id=owner.company_id, external_id=external_id)
    return external_id


def create_checkout(staff, data):
    from .reconcile import billing_today

    if data["method"] != "CARD" and not data.get("tax_id"):
        raise ValidationError({"tax_id": "Informe o CPF ou CNPJ para pagar com Pix."})
    attempt, owner, created = reserve_attempt(staff, data)
    if not created:
        return attempt
    try:
        reference = str(attempt.pk)
        today = billing_today()
        if attempt.method == "CARD":
            callback = settings.PUBLIC_APP_ORIGIN + "/assinatura/status"
            customer = BillingCustomer.objects.filter(company_id=owner.company_id).first()
            reply = asaas.api(
                "POST",
                "/checkouts",
                {
                    "chargeTypes": ["RECURRENT"],
                    "billingTypes": ["CREDIT_CARD"],
                    "minutesToExpire": 60,
                    "externalReference": reference,
                    **({"customer": customer.external_id} if customer else {}),
                    "callback": {
                        "successUrl": callback,
                        "cancelUrl": callback,
                        "expiredUrl": callback,
                    },
                    "items": [
                        {
                            "name": "TapServe " + attempt.plan.name,
                            "description": "Assinatura mensal",
                            "quantity": 1,
                            "value": asaas.money(attempt.cents),
                        }
                    ],
                    "subscription": {
                        "cycle": "MONTHLY",
                        "nextDueDate": today.isoformat() + " 00:00:00",
                    },
                },
            )
        else:
            customer_id = provider_customer(owner, data["tax_id"])
            reply = asaas.api(
                "POST",
                "/subscriptions",
                {
                    "customer": customer_id,
                    "billingType": "PIX",
                    "cycle": "MONTHLY",
                    "nextDueDate": today.isoformat(),
                    "value": asaas.money(attempt.cents),
                    "externalReference": reference,
                    "description": "TapServe " + attempt.plan.name,
                    "pixAutomaticAuthorizationMode": "OPTIONAL"
                    if attempt.method == "PIX_OFFER"
                    else "DISABLED",
                },
            )
        external_id = asaas.resource(reply["id"])
    except asaas.AsaasRejected:
        CheckoutSession.objects.filter(pk=attempt.pk, status="CREATING").update(status="REJECTED")
        raise
    except (asaas.AsaasUnavailable, KeyError, ValueError):
        # A post timeout can mean the creation succeeded. Only reconciliation may unlock a retry.
        CheckoutSession.objects.filter(pk=attempt.pk, status="CREATING").update(status="REVIEW")
        raise asaas.AsaasUnavailable() from None
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=owner.company_id)
        attempt.refresh_from_db()
        if attempt.external_id and attempt.external_id != external_id:
            raise Conflict("A contratação está em conciliação.")
        attempt.external_id = external_id
        if attempt.status in {"CREATING", "REVIEW"}:
            attempt.status = "OPEN"
        attempt.save(update_fields=["external_id", "status"])
        if attempt.method != "CARD":
            Subscription.objects.filter(
                pk=attempt.subscription_id, external_id__isnull=True
            ).update(external_id=external_id)
    return attempt
