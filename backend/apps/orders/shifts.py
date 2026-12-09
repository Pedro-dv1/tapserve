"""The unit lock serializes intake with opening and closing a service shift."""

from django.db import transaction
from django.db.models import F
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from apps.access.models import DeviceAccess
from apps.billing.entitlements import lock_managed_company, require_operation
from apps.catalog.services import publish_catalog_change
from apps.identity.models import AuditEvent
from apps.identity.permissions import IsAuthenticatedStaff, require_permission
from apps.identity.serializers import StrictSerializer
from apps.organizations.models import Unit
from common.api import CookieMutationAPIView
from common.idempotency import Conflict

from .models import ServiceSession, ServiceShift


def lock_service_unit(unit_id):
    unit = Unit.objects.select_for_update(of=("self",), no_key=True).select_related("company").get(pk=unit_id)
    if not unit.active or not unit.company.active:
        raise PermissionDenied()
    return unit


def shift_open(unit_id):
    return ServiceShift.objects.filter(unit_id=unit_id, closed_at__isnull=True).exists()


def customer_ordering_open(device):
    from apps.billing.entitlements import can_start_operation

    return (
        shift_open(device.point.unit_id)
        and (not device.session_id or device.session.status != ServiceSession.State.CLOSING)
        and not device.point.unit.new_orders_paused
        and can_start_operation(device.point.unit)
    )


def check_shift(unit_id, session=None):
    if not shift_open(unit_id) or (session and session.status == ServiceSession.State.CLOSING):
        raise Conflict("O expediente ou atendimento está em encerramento. Novos pedidos indisponíveis.")


def shift_state(unit):
    shift = ServiceShift.objects.filter(unit=unit).order_by("-opened_at", "-pk").first()
    return {
        "id": shift.pk if shift else None,
        "opened_at": shift.opened_at if shift else None,
        "closed_at": shift.closed_at if shift else None,
        "open": bool(shift and shift.closed_at is None),
        "closing_count": ServiceSession.objects.filter(unit=unit, status="CLOSING").count(),
    }


class ShiftCommand(StrictSerializer):
    action = serializers.ChoiceField(choices=["OPEN", "CLOSE"])
    expected_id = serializers.IntegerField(allow_null=True, min_value=1)


class ServiceShiftView(CookieMutationAPIView):
    permission_classes = [IsAuthenticatedStaff]

    def get(self, request):
        require_permission(request.auth, "MANAGE_SETTINGS")
        return Response(shift_state(request.auth.staff.unit))

    @transaction.atomic
    def post(self, request):
        fields = ShiftCommand(data=request.data)
        fields.is_valid(raise_exception=True)
        action = fields.validated_data["action"]
        staff = request.auth.staff
        require_permission(request.auth, "MANAGE_SETTINGS")
        lock_managed_company(staff.unit.company_id)
        unit = lock_service_unit(staff.unit_id)
        require_permission(request.auth, "MANAGE_SETTINGS")
        current = shift_state(unit)
        if action == "OPEN":
            require_operation(unit.company_id, unit_id=unit.pk, lock=False)
            if current["open"]:
                return Response(current)
        elif not current["open"]:
            return Response(current)
        if fields.validated_data["expected_id"] != current["id"]:
            raise Conflict("O expediente mudou. Atualize antes de continuar.")
        if action == "OPEN":
            shift = ServiceShift.objects.create(unit=unit, opened_by=staff)
        else:
            shift = ServiceShift.objects.get(pk=current["id"])
            shift.closed_at = timezone.now()
            shift.closed_by = staff
            shift.save(update_fields=["closed_at", "closed_by"])
            ServiceSession.objects.filter(unit=unit, status__in=[
                "OPEN", "CHECK_REQUESTED", "REOPENED",
            ]).update(status="CLOSING", version=F("version") + 1)
            DeviceAccess.objects.filter(
                point__unit=unit, revoked_at__isnull=True,
            ).exclude(session__status="CLOSING").update(revoked_at=shift.closed_at)
        AuditEvent.objects.create(
            unit=unit, staff=staff, action="SHIFT_" + action, resource_id=str(shift.pk),
        )
        publish_catalog_change(unit)
        return Response(shift_state(unit))
