from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.identity.models import AuditEvent, Staff
from apps.identity.permissions import IsOperationalStaff, require_permission
from apps.identity.serializers import StrictSerializer
from apps.organizations.models import Unit
from common.api import CookieMutationAPIView

DELIVERY_PERMISSIONS = ("VIEW_OPERATION", "VIEW_ALL_TABLES", "CLAIM_DELIVERY", "COMPLETE_DELIVERY")


def eligible_delivery_staff(unit_id):
    staff = Staff.objects.filter(unit_id=unit_id, active=True).exclude(user__is_active=False)
    for permission in DELIVERY_PERMISSIONS:
        staff = staff.filter(permissions__code=permission)
    return staff


class DeliveryRecipientInput(StrictSerializer):
    staff_id = serializers.UUIDField(allow_null=True)


class DeliveryRecipientOutput(serializers.Serializer):
    staff_id = serializers.UUIDField(allow_null=True)
    name = serializers.CharField(allow_null=True)


def recipient_data(unit):
    staff = unit.delivery_recipient
    return {"staff_id": staff.id, "name": staff.name} if staff else {"staff_id": None, "name": None}


class DeliveryRecipientView(CookieMutationAPIView):
    permission_classes = [IsOperationalStaff]

    @extend_schema(responses=DeliveryRecipientOutput)
    def get(self, request):
        require_permission(request.auth, "MANAGE_STAFF")
        return Response(recipient_data(request.auth.staff.unit))

    @extend_schema(request=DeliveryRecipientInput, responses=DeliveryRecipientOutput)
    @transaction.atomic
    def put(self, request):
        require_permission(request.auth, "MANAGE_STAFF")
        form = DeliveryRecipientInput(data=request.data)
        form.is_valid(raise_exception=True)
        identifier = form.validated_data["staff_id"]
        unit = Unit.objects.select_for_update().get(id=request.auth.staff.unit_id)
        staff = None
        if identifier is not None:
            staff = eligible_delivery_staff(unit.id).filter(id=identifier).first()
            if staff is None:
                raise ValidationError(
                    "Selecione um funcionário ativo com permissão de entrega da unidade."
                )
        if unit.delivery_recipient_id != identifier:
            unit.delivery_recipient = staff
            unit.save(update_fields=["delivery_recipient"])
            AuditEvent.objects.create(
                unit=unit,
                staff=request.auth.staff,
                action="DELIVERY_RECIPIENT_UPDATED",
                resource_id=str(unit.id),
                details={"staff_id": str(identifier) if identifier else None},
            )
        return Response(recipient_data(unit))
