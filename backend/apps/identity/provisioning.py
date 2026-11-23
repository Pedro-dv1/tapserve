from django.core.management.base import CommandError
from django.db import transaction

from apps.organizations.models import Company, Unit

from .models import AuditEvent, Role, Staff
from .services import initialize_roles


@transaction.atomic
def provision_first_unit(
    *,
    user,
    company_slug,
    company_name,
    unit_slug,
    unit_name,
    name,
    login_code,
    pin_hash,
    role_name="OWNER",
    refresh_grants=False,
):
    company, _ = Company.objects.get_or_create(slug=company_slug, defaults={"name": company_name})
    Company.objects.select_for_update().get(pk=company.pk)
    unit, _ = Unit.objects.get_or_create(
        company=company, slug=unit_slug, defaults={"name": unit_name}
    )
    if not company.active or not unit.active:
        raise CommandError("Empresa/unidade desativada.")
    return assign_responsible(
        unit,
        user=user,
        name=name,
        login_code=login_code,
        pin_hash=pin_hash,
        role_name=role_name,
        refresh_grants=refresh_grants,
    )


@transaction.atomic
def assign_responsible(
    unit, *, user, name, login_code, pin_hash, role_name="OWNER", refresh_grants=False
):
    initialize_roles(unit)
    role = Role.objects.get(unit=unit, name=role_name)
    staff, created = Staff.objects.get_or_create(
        unit=unit,
        login_code=login_code,
        defaults={"user": user, "role": role, "name": name, "pin_hash": pin_hash},
    )
    if staff.user_id != user.id or staff.role_id != role.id:
        raise CommandError("Identidade já vinculada; nenhuma credencial foi alterada.")
    if created or refresh_grants:
        staff.permissions.set(role.suggested_permissions.all())
        AuditEvent.objects.create(
            unit=unit, staff=staff, action="UNIT_CONFIGURED", resource_id=str(unit.id)
        )
    return staff
