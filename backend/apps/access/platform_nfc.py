import secrets
import uuid
from ipaddress import ip_address
from urllib.parse import urlsplit

from django.conf import settings
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from rest_framework import serializers
from rest_framework.exceptions import NotFound

from apps.commerce.models import Tag
from apps.commerce.services import revoke_tag
from apps.identity.models import PlatformAuditEvent
from apps.identity.serializers import StrictSerializer
from common.idempotency import Conflict

from .models import DeviceAccess, DeviceAdmission, ServicePoint
from .services import cipher, digest, point_url


class PlateInput(StrictSerializer):
    action = serializers.ChoiceField(choices=(
        "PREPARE", "LINK", "UNLINK", "REVOKE", "BROWSER", "MANUAL", "VERIFY",
    ))
    code = serializers.CharField(max_length=60, required=False)
    version = serializers.IntegerField(min_value=1, required=False)
    expected_url = serializers.CharField(max_length=500, required=False, write_only=True)
    read_url = serializers.CharField(max_length=500, allow_blank=True, required=False, write_only=True)

    def validate(self, data):
        action = data["action"]
        required = set() if action == "PREPARE" else {"code", "version"}
        if action in {"BROWSER", "MANUAL", "VERIFY"}:
            required.add("expected_url")
        if action == "VERIFY":
            required.add("read_url")
        if set(data) - {"action"} != required:
            raise serializers.ValidationError("Confira os dados da operação NFC.")
        return data


def development_origin():
    origin = urlsplit(settings.PUBLIC_APP_ORIGIN)
    host = origin.hostname or ""
    if origin.scheme != "https" or host == "localhost" or host.endswith((".local", ".test")):
        return True
    try:
        return not ip_address(host).is_global
    except ValueError:
        return False


def plate_data(tag, *, with_url=False):
    if tag is None:
        return None
    verified = bool(tag.checked_at and tag.verified_origin == settings.PUBLIC_APP_ORIGIN)
    check_pending = not tag.checked_at or (tag.written_at and tag.written_at > tag.checked_at)
    return {
        "code": tag.pk, "version": tag.binding_version,
        "written_at": tag.written_at, "write_source": tag.write_source,
        "checked_at": tag.checked_at, "verified": verified,
        "check_mismatch": not check_pending and not verified and not tag.verified_origin,
        "operational": tag.operational_company_id is not None,
        "point": str(tag.point_id) if tag.point_id else None,
        **({"url": point_url(tag.point)} if with_url and tag.point_id else {}),
    }


def change_plate(operator, point, data):
    # ASVS V8: the caller locks the company. Lock involved points in order before the tag.
    action = data["action"]
    company_id = point.unit.company_id
    live = Tag.objects.filter(revoked_at__isnull=True)
    tag = None
    if action != "PREPARE":
        scope = live.filter(operational_company_id=company_id) if action == "LINK" else live.filter(point=point)
        tag = scope.filter(pk=data["code"]).first()
        if not tag:
            raise NotFound()
    locked_ids = [point.pk]
    if tag and tag.point_id:
        locked_ids.append(tag.point_id)
    points = {
        row.pk: row for row in ServicePoint.objects.select_for_update(of=("self",))
        .select_related("unit").filter(pk__in=locked_ids, unit__company_id=company_id).order_by("pk")
    }
    point = points[point.pk]
    if tag:
        tag = live.select_for_update().filter(pk=tag.pk, binding_version=data["version"]).first()
        if not tag or (tag.point_id and tag.point_id not in points):
            raise Conflict("O vínculo da placa mudou. Reabra os detalhes.")
    if action not in {"UNLINK", "REVOKE"} and (
        not point.active or not point.access_enabled or not point.nfc_enabled
    ):
        raise Conflict("Ative o ponto, o acesso público e o NFC antes de preparar a placa.")

    if action == "PREPARE":
        linked = live.filter(point=point).first()
        if linked:
            return linked
        raw = secrets.token_urlsafe(32)
        tag = Tag.objects.create(
            code=f"NFC-{uuid.uuid4().hex}", operational_company_id=company_id, point=point,
            state=Tag.State.NUMBERED, token_digest=digest(raw),
            token_ciphertext=cipher().encrypt(raw.encode()),
        )
        audit_plate(operator, "NFC_PREPARED", tag, point)
    elif tag is None:
        raise NotFound()
    elif action in {"LINK", "UNLINK", "REVOKE"}:
        change_binding(operator, point, tag, action, live)
    else:
        record_reading(operator, point, tag, action, data)
    return tag if tag.point_id == point.pk and not tag.revoked_at else None


def change_binding(operator, point, tag, action, live):
    previous = tag.point_id
    if action == "LINK":
        if tag.point_id == point.pk:
            return
        if live.filter(point=point).exists():
            raise Conflict("Desvincule ou revogue a placa atual antes de vincular outra.")
        tag.point = point
    elif action == "UNLINK":
        if tag.operational_company_id is None:
            raise Conflict("Uma placa vinculada a uma remessa antiga pode ser revogada.")
        tag.point = None
    else:
        revoke_tag(tag, Tag.State.REVOKED)
    # Inventory changes retire legacy aliases. The shared point URL is rotated separately.
    tag.legacy_point_version = None
    tag.verified_origin = ""
    tag.checked_at = None
    DeviceAdmission.objects.filter(tag=tag, status__in=["PENDING", "APPROVED"]).update(status="REVOKED")
    DeviceAccess.objects.filter(tag=tag, revoked_at__isnull=True).update(revoked_at=timezone.now())
    tag.binding_version += 1
    tag.save(update_fields=["point", "binding_version", "legacy_point_version", "verified_origin", "checked_at"])
    audit_plate(operator, f"NFC_{action}", tag, point, previous)


def record_reading(operator, point, tag, action, data):
    expected = point_url(point)
    if not constant_time_compare(data["expected_url"], expected):
        raise Conflict("O endereço público mudou. Reabra os detalhes e confirme a URL atual.")
    now = timezone.now()
    if action == "VERIFY":
        matches = constant_time_compare(data["read_url"], expected)
        tag.checked_at = now
        tag.verified_origin = settings.PUBLIC_APP_ORIGIN if matches else ""
        tag.save(update_fields=["checked_at", "verified_origin"])
        audit_plate(operator, "NFC_READ_MATCH" if matches else "NFC_READ_MISMATCH", tag, point)
    else:
        tag.written_at = now
        tag.write_source = action
        tag.verified_origin = ""
        tag.save(update_fields=["written_at", "write_source", "verified_origin"])
        audit_plate(operator, f"NFC_WRITE_{action}", tag, point)


def audit_plate(operator, action, tag, point, previous=None):
    # ASVS V16: record the actor and affected resources without retaining a public capability.
    reason = f"Placa: {tag.pk} | Ponto: {point.pk}" + (f" | Vínculo anterior: {previous}" if previous else "")
    PlatformAuditEvent.objects.create(
        operator=operator, action=action, resource_id=tag.pk[:36], reason=reason,
    )
