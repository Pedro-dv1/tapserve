from django.conf import settings
from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.access.models import ServicePoint
from apps.organizations.models import Company, Unit
from common.registration_mode import activation_code_mode

from .models import OnboardingProgress, Subscription

OPERATIONAL = {
    Subscription.Status.ACTIVE,
    Subscription.Status.PAST_DUE,
    Subscription.Status.CANCEL_SCHEDULED,
}
EXTRA_TABLES = 20
EXTRA_CENTS = 5990


def lock_managed_company(company_id):
    if OnboardingProgress.objects.filter(company_id=company_id).exists():
        Company.objects.select_for_update().get(pk=company_id)
        return True
    return False


def subscription_allows_access(sub: Subscription | None) -> bool:
    from .reconcile import billing_today

    if sub and hasattr(sub, "commercial_contract"):
        from apps.commerce.services import can_prepare

        return can_prepare(sub.company_id)
    return bool(
        sub
        and sub.paid_until
        and sub.status in OPERATIONAL
        and (sub.status != Subscription.Status.CANCEL_SCHEDULED or billing_today() < sub.paid_until)
    )


def commercial_operation_allowed(sub, unit_id):
    from apps.commerce.services import unit_active

    return bool(
        not sub.cancel_requested_at
        and not sub.provider_canceled_at
        and not sub.provider_inactive
        and sub.status in ("TRIAL_ACTIVE", "ACTIVE", "PAST_DUE")
        and sub.external_id
        and unit_id
        and unit_active(unit_id)
    )


def company_has_financial_access(company_id, *, unit_id=None):
    if activation_code_mode():
        return True
    sub = Subscription.objects.select_related("commercial_contract").filter(
        company_id=company_id
    ).first()
    if sub is not None:
        if unit_id is not None and hasattr(sub, "commercial_contract"):
            return commercial_operation_allowed(sub, unit_id) and subscription_allows_access(sub)
        return subscription_allows_access(sub)
    # Manually provisioned companies without self-service billing retain their access.
    return not OnboardingProgress.objects.filter(company_id=company_id).exists()


def require_operation(company_id, *, unit_id=None, lock=True):
    if activation_code_mode():
        return
    managed = (
        lock_managed_company(company_id)
        if lock
        else OnboardingProgress.objects.filter(company_id=company_id).exists()
    )
    sub = Subscription.objects.filter(company_id=company_id).first()
    if sub and hasattr(sub, "commercial_contract"):
        if not commercial_operation_allowed(sub, unit_id):
            raise PermissionDenied("Operação indisponível.")
        return
    if not (subscription_allows_access(sub) if sub else not managed) or (
        managed
        and not OnboardingProgress.objects.filter(
            company_id=company_id, completed_at__isnull=False
        ).exists()
    ):
        raise PermissionDenied("Conclua a configuração e regularize a assinatura para operar.")


def usage_for(company_id):
    return {
        "units": Unit.objects.filter(company_id=company_id).count(),
        "tables": ServicePoint.objects.filter(unit__company_id=company_id, type="TABLE").count(),
    }


def can_start_operation(unit):
    if not unit.active or not unit.company.active:
        return False
    try:
        require_operation(unit.company_id, unit_id=unit.pk, lock=False)
    except PermissionDenied:
        return False
    return True


def can_continue_after_suspension(unit):
    # ASVS V8: ambiguous provider and security blocks are kept closed.
    if activation_code_mode() or not unit.active or not unit.company.active:
        return False
    sub = Subscription.objects.select_related("commercial_contract").filter(
        company_id=unit.company_id, status=Subscription.Status.SUSPENDED,
        cancel_requested_at__isnull=True, provider_canceled_at__isnull=True,
        provider_inactive=False,
    ).first()
    if sub is None:
        return False
    from .reconcile import billing_today, compromised_payment

    if compromised_payment(sub.payments, billing_today()):
        return False
    if hasattr(sub, "commercial_contract"):
        from apps.commerce.services import unit_active

        return unit_active(unit.pk)
    return True


def can_continue_operation(unit):
    return can_start_operation(unit) or can_continue_after_suspension(unit)


def require_capacity(company_id, resource, *, quantity=1):
    if activation_code_mode() or not lock_managed_company(company_id):
        return
    sub = Subscription.objects.select_related("plan").filter(company_id=company_id).first()
    if not sub or not subscription_allows_access(sub):
        raise PermissionDenied("Disponível após confirmação do pagamento.")
    limits = {
        "units": sub.plan.unit_limit,
        "tables": sub.plan.table_limit + sub.extra_table_blocks * EXTRA_TABLES,
    }
    if hasattr(sub, "commercial_contract"):
        pending = sub.planchangerequest_set.select_related("target").filter(
            previous_cents__isnull=False, resolved_at__isnull=True,
        ).first()
        if pending and pending.requested_blocks is not None:
            limits["units"] = min(limits["units"], pending.target.unit_limit)
            limits["tables"] = min(
                limits["tables"], pending.target.table_limit + pending.requested_blocks * EXTRA_TABLES,
            )
    if resource and usage_for(company_id)[resource] + quantity > limits[resource]:
        raise ValidationError("Limite contratado atingido.")


def grace_days():
    return max(0, settings.BILLING_GRACE_DAYS)
