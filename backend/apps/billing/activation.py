import secrets

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.crypto import salted_hmac
from rest_framework import serializers
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.identity.models import PlatformAuditEvent
from apps.identity.platform import PlatformView, lock_platform_admin
from apps.identity.serializers import StrictSerializer
from apps.identity.services import rate_limit
from common.idempotency import Conflict
from common.registration_mode import activation_code_mode

from .models import ActivationCode

ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"
FORMAT = rf"^TS(?:-[{ALPHABET}]{{4}}){{4}}$"
UNAVAILABLE = "Este código de ativação não está disponível para utilização."
STATES = ("AVAILABLE", "USED", "EXPIRED", "REVOKED")


def digest_code(value):
    return salted_hmac("tapserve.registration.activation.v1", value, algorithm="sha256").hexdigest()


def state_filters(now):
    unused = Q(used_at__isnull=True, revoked_at__isnull=True)
    return {
        "AVAILABLE": unused & (Q(expires_at__isnull=True) | Q(expires_at__gt=now)),
        "USED": Q(used_at__isnull=False),
        "EXPIRED": unused & Q(expires_at__lte=now),
        "REVOKED": Q(revoked_at__isnull=False),
    }


def lock_available_code(value):
    # ASVS V2: the signup transaction holds this lock through provisioning and consumption.
    row = ActivationCode.objects.select_for_update().filter(digest=digest_code(value)).first()
    if (not row or row.used_at or row.revoked_at
            or (row.expires_at and row.expires_at <= timezone.now())):
        raise ValidationError({"activation_code": UNAVAILABLE})
    return row


class GenerateInput(StrictSerializer):
    quantity = serializers.IntegerField(min_value=1, max_value=50)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    notes = serializers.CharField(max_length=300, allow_blank=True, default="")

    def validate_expires_at(self, value):
        if value is not None and value <= timezone.now():
            raise serializers.ValidationError("Informe uma validade futura.")
        return value


class ListInput(StrictSerializer):
    status = serializers.ChoiceField(choices=STATES, required=False)
    page = serializers.IntegerField(min_value=1, required=False)


def code_data(row, now):
    if row.used_at:
        state = "USED"
    elif row.revoked_at:
        state = "REVOKED"
    elif row.expires_at and row.expires_at <= now:
        state = "EXPIRED"
    else:
        state = "AVAILABLE"
    return {
        "id": str(row.pk), "masked": f"TS-••••-••••-••••-{row.suffix}", "status": state,
        "created_at": row.created_at, "expires_at": row.expires_at,
        "used_at": row.used_at, "revoked_at": row.revoked_at, "notes": row.notes,
        "created_by": row.created_by.user.username,
        "company": row.company.name if row.company_id else None,
        "used_by": row.used_by.email if row.used_by_id else None,
    }


class ActivationCodeView(PlatformView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not activation_code_mode():
            raise NotFound()


class ActivationCodesView(ActivationCodeView):
    def get(self, request):
        query = ListInput(data=request.query_params)
        query.is_valid(raise_exception=True)
        now = timezone.now()
        filters = state_filters(now)
        rows = ActivationCode.objects.select_related("created_by__user", "company", "used_by")
        counts = rows.aggregate(total=Count("pk"), **{
            key: Count("pk", filter=value) for key, value in filters.items()
        })
        state = query.validated_data.get("status")
        if state:
            rows = rows.filter(filters[state])
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(rows.order_by("-created_at", "-id"), request)
        response = paginator.get_paginated_response([code_data(row, now) for row in (page or [])])
        response.data["counts"] = counts
        response["Cache-Control"] = "no-store"
        return response

    @transaction.atomic
    def post(self, request):
        fields = GenerateInput(data=request.data)
        fields.is_valid(raise_exception=True)
        data = fields.validated_data
        operator = lock_platform_admin(request.auth)
        batch = []
        for _ in range(data["quantity"]):
            groups = ["".join(secrets.choice(ALPHABET) for _ in range(4)) for _ in range(4)]
            plain = "TS-" + "-".join(groups)
            row = ActivationCode.objects.create(
                digest=digest_code(plain), suffix=groups[-1], created_by=operator,
                expires_at=data.get("expires_at"), notes=data["notes"],
            )
            PlatformAuditEvent.objects.create(
                operator=operator, action="ACTIVATION_CODE_CREATED", resource_id=str(row.pk),
            )
            batch.append({"id": str(row.pk), "code": plain})
        return Response({"codes": batch}, status=201, headers={"Cache-Control": "no-store"})


class RevokeActivationCodeView(ActivationCodeView):
    http_method_names = ["post", "options"]

    def post(self, request, identifier):
        fields = StrictSerializer(data=request.data)
        fields.is_valid(raise_exception=True)
        rate_limit(f"activation-revoke:{request.auth.pk}", 60)
        with transaction.atomic():
            operator = lock_platform_admin(request.auth)
            row = ActivationCode.objects.select_for_update().filter(pk=identifier).first()
            if not row:
                raise NotFound()
            if row.used_at:
                raise Conflict("Um código utilizado não pode ser revogado.")
            if not row.revoked_at:
                row.revoked_at = timezone.now()
                row.save(update_fields=["revoked_at"])
                PlatformAuditEvent.objects.create(
                    operator=operator, action="ACTIVATION_CODE_REVOKED", resource_id=str(row.pk),
                )
        return Response(status=204)
