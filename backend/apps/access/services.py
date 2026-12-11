"""Point capabilities are scoped, encrypted at rest, bounded and revocable."""

import hashlib
import secrets
from datetime import timedelta
from urllib.parse import urlsplit

from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import CharField, F, Q, Value
from django.db.models.functions import Cast, Concat, Lower
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.identity.models import AuditEvent
from apps.identity.permissions import require_permission
from apps.identity.services import rate_limit
from apps.organizations.models import Unit
from common.idempotency import Conflict, remember, replay
from common.network import client_address

from .models import DeviceAccess, DeviceAdmission, ServicePoint
from .serializers import MAX_POINT_BATCH, PointOutput


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def cipher() -> MultiFernet:
    return MultiFernet([Fernet(key) for key in settings.TAPSERVE_TOKEN_KEYS])


def point_url(point: ServicePoint) -> str:
    return capability_url(point.token_ciphertext)


def capability_url(token_ciphertext) -> str:
    return (
        settings.PUBLIC_APP_ORIGIN
        + "/a/"
        + cipher().decrypt(bytes(token_ciphertext)).decode()
    )


def live_devices(unit):
    """Count distinct authenticated browsers with a live, acknowledged socket lease."""
    from apps.orders.models import RealtimeLease
    from apps.orders.services import OPEN_STATES

    devices = DeviceAccess.objects.filter(
        point__unit=unit,
        revoked_at__isnull=True,
        expires_at__gt=timezone.now(),
        point__active=True,
        point__unit__active=True,
        point__unit__company__active=True,
        point_token_version=F("point__token_version"),
        last_seen_at__gt=timezone.now() - timedelta(seconds=30),
    ).filter(Q(session__isnull=True) | Q(session__status__in=OPEN_STATES))
    return devices.annotate(actor=Concat(Value("D:"), Cast("id", CharField()))).filter(
        actor__in=RealtimeLease.objects.filter(
            unit=unit, expires_at__gt=timezone.now(), acknowledged=True
        ).values("actor")
    )


def connected_devices(point):
    from apps.orders.models import SessionPoint

    session_id = (
        SessionPoint.objects.filter(point=point, ended_at__isnull=True)
        .values_list("session_id", flat=True)
        .first()
    )
    return live_devices(point.unit).filter(
        **({"session_id": session_id} if session_id else {"point": point, "session": None})
    )


@transaction.atomic
def configure_identifier(identity, identifier, data):
    require_permission(identity, "MANAGE_SERVICE_POINTS")
    if data["action"] == "ROTATE":
        require_permission(identity, "ROTATE_SERVICE_POINT_TOKEN")
    # ASVS V8: resource authorization stays at the server's unit boundary.
    point = (
        ServicePoint.objects.select_for_update()
        .filter(id=identifier, unit=identity.staff.unit)
        .first()
    )
    if point is None:
        raise NotFound()
    key = data.get("idempotency_key")
    if key:
        previous = replay(str(identity.staff.id), "POINT_IDENTIFIER", str(point.id), key, data)
        if previous:
            return point
    if point.token_version != data["expected_version"]:
        raise Conflict("O identificador mudou. Atualize o ponto antes de continuar.")
    if data["action"] == "ASSOCIATE":
        candidate = data.get("url", "")
        if urlsplit(candidate) != urlsplit(point_url(point)):
            raise ValidationError({"url": "Use o link atual deste ponto e do domínio configurado."})
    else:
        if not data["confirmed"]:
            raise ValidationError("Confirme a invalidação do link distribuído.")
        token = secrets.token_urlsafe(32)
        point.token_digest = digest(token)
        point.token_ciphertext = cipher().encrypt(token.encode())
        point.token_version += 1
        point.save(update_fields=["token_digest", "token_ciphertext", "token_version"])
        revoke_point_credentials(point)
    AuditEvent.objects.create(
        unit=point.unit,
        staff=identity.staff,
        action="POINT_IDENTIFIER_" + data["action"],
        resource_id=str(point.id),
        reason=data["reason"],
    )
    if key:
        remember(
            point.unit,
            str(identity.staff.id),
            "POINT_IDENTIFIER",
            str(point.id),
            key,
            data,
            {"id": str(point.id), "token_version": point.token_version},
            200,
        )
    return point


def revoke_point_credentials(point):
    from apps.commerce.models import Tag
    from apps.orders.production import publish

    from .admission import invalidate_admissions

    DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).update(
        revoked_at=timezone.now()
    )
    invalidate_admissions([point.pk])
    Tag.objects.filter(point=point, revoked_at__isnull=True).update(
        verified_origin="", checked_at=None, written_at=None, write_source="",
    )
    publish(None, "ACCESS_REVOKED", [], point=point)


def create_point_record(**fields):
    token = secrets.token_urlsafe(32)
    return ServicePoint.objects.create(
        **fields, token_digest=digest(token), token_ciphertext=cipher().encrypt(token.encode())
    )


@transaction.atomic
def create_point(identity, data: dict, *, batch=False):
    require_permission(identity, "MANAGE_SERVICE_POINTS")
    from apps.billing.entitlements import lock_managed_company, require_capacity

    company_id = identity.staff.unit.company_id
    lock_managed_company(company_id)
    # ASVS V8: lock the authenticated staff member's active unit, never a caller-supplied ID.
    unit = Unit.objects.select_for_update(of=("self",)).filter(
        pk=identity.staff.unit_id, active=True, company__active=True,
    ).first()
    if unit is None:
        raise NotFound()
    actor, resource = str(identity.staff.id), str(unit.pk)
    action = "CREATE_POINT_BATCH" if batch else "CREATE_POINT"
    previous = replay(actor, action, resource, data["idempotency_key"], data)
    if previous:
        return previous.response
    rows = batch_point_rows(data) if batch else [data]
    require_capacity(
        company_id, "tables" if rows[0]["type"] == "TABLE" else None, quantity=len(rows),
    )
    if batch:
        check_point_duplicates(unit, rows)
    points = create_unit_points(unit, rows)
    AuditEvent.objects.bulk_create([
        AuditEvent(unit=unit, staff=identity.staff, action="POINT_CREATED", resource_id=str(point.id))
        for point in points
    ])
    response = {"points": PointOutput(points, many=True).data} if batch else dict(PointOutput(points[0]).data)
    remember(unit, actor, action, resource, data["idempotency_key"], data, response, 201)
    return response


def batch_point_rows(data):
    return [
        {**data, "type": "TABLE", "number": number,
         "name": f"{data['prefix']} {number:02d}", "nfc_enabled": True}
        for number in range(data["start"], data["start"] + data["quantity"])
    ]


def check_point_duplicates(unit, rows):
    names = [row["name"].lower() for row in rows if row["name"]]
    numbers = [row["number"] for row in rows if row.get("number") is not None]
    duplicates = list(ServicePoint.objects.filter(unit=unit).annotate(
        normalized=Lower("name"),
    ).filter(Q(normalized__in=names) | Q(number__in=numbers)).values_list("name", "number")[:MAX_POINT_BATCH])
    if duplicates:
        conflicts = ", ".join(f"{number} ({name})" if number and name else str(number or name) for name, number in duplicates)
        raise Conflict(f"Já existem pontos com o nome ou a numeração informados: {conflicts}.")


def filter_points(points, query):
    if search := query["search"]:
        matches = Q(name__icontains=search)
        number = search.lower().removeprefix("mesa ").strip()
        if number.isascii() and number.isdigit() and len(number) <= 6:
            matches |= Q(number=int(number))
        points = points.filter(matches)
    if "active" in query:
        points = points.filter(active=query["active"] == "true")
    return points


def create_unit_points(unit, rows):
    from apps.catalog.models import Menu

    menus = Menu.objects.filter(unit=unit, active=True)
    menu = None
    if "menu" in rows[0]:
        menu = menus.filter(pk=rows[0]["menu"]).first()
        if menu is None:
            raise ValidationError({"menu": "Selecione um cardápio ativo desta unidade."})
    else:
        candidates = list(menus.order_by("id")[:2])
        if len(candidates) == 1:
            menu = candidates[0]
    try:
        with transaction.atomic():
            return [
                create_point_record(
                    unit=unit, menu=menu, number=row.get("number"), name=row["name"],
                    type=row["type"], active=row.get("active", True),
                    nfc_enabled=row["nfc_enabled"], qr_enabled=row["qr_enabled"],
                ) for row in rows
            ]
    except IntegrityError as error:
        raise ValidationError({"number": "Número já cadastrado nesta unidade."}) from error


def usable_tag(point, tag_id):
    """Legacy NFC aliases remain usable at the original point and token version."""
    from apps.commerce.models import Tag
    from apps.commerce.services import CLEARED, READY
    from common.registration_mode import activation_code_mode

    tags = Tag.objects.filter(pk=tag_id, point=point, revoked_at=None, state__in=READY,
                              legacy_point_version=point.token_version)
    if activation_code_mode():
        return tags.filter(
            Q(operational_company_id=point.unit.company_id)
            | Q(operational_company__isnull=True, shipment__unit_id=point.unit_id),
        ).exists()
    return tags.filter(
        Q(operational_company_id=point.unit.company_id)
        | ((Q(shipment__accepted_at__isnull=False) | Q(shipment__delivered_at__isnull=False))
           & Q(shipment__unit_id=point.unit_id, shipment__disputed_at__isnull=True,
               shipment__order__financial_state__in=CLEARED))
    ).exists()


def device_is_current(device, point):
    from apps.billing.entitlements import can_continue_operation, can_start_operation
    from apps.orders.services import OPEN_STATES
    from apps.orders.shifts import shift_open

    if (
        device.point_id != point.pk or device.revoked_at or device.expires_at <= timezone.now()
        or device.point_token_version != point.token_version or not point.active
        or not point.unit.active or not point.unit.company.active
    ):
        return False
    if device.tag_id and not usable_tag(point, device.tag_id):
        return False
    if device.session_id:
        return (
            device.session.unit_id == point.unit_id
            and device.session.status in OPEN_STATES
            and can_continue_operation(point.unit)
        )
    return shift_open(point.unit_id) and can_start_operation(point.unit)


def active_device(token: str | None):
    if not token or len(token) > 128:
        return None
    device = DeviceAccess.objects.select_related("point__unit__company", "session").filter(
        token_digest=digest(token), revoked_at__isnull=True, expires_at__gt=timezone.now(),
    ).first()
    return device if device and device_is_current(device, device.point) else None


def browser_nonce(request):
    return request.get_signed_cookie(
        settings.BROWSER_COOKIE_NAME, default=None, salt="tapserve.browser", max_age=43200
    ) or request.session.get("tapserve_browser_nonce")


def reclaim_idle_devices(point, session):
    from apps.orders.models import RealtimeLease

    cutoff = timezone.now() - timedelta(minutes=5)
    scope = (
        {"session": session} if session is not None else {"point": point, "session__isnull": True}
    )
    expired = (
        DeviceAccess.objects.filter(
            **scope,
            revoked_at__isnull=True,
            expires_at__gt=timezone.now(),
            issued_at__lte=cutoff,
            point_token_version=F("point__token_version"),
        )
        .annotate(actor=Concat(Value("D:"), Cast("id", CharField())))
        .filter(Q(last_seen_at__isnull=True) | Q(last_seen_at__lte=cutoff))
        .exclude(
            actor__in=RealtimeLease.objects.filter(
                unit_id=point.unit_id, expires_at__gt=timezone.now()
            ).values("actor")
        )
    )
    count = expired.update(revoked_at=timezone.now())
    if count:
        AuditEvent.objects.create(
            unit=point.unit,
            action="DEVICE_IDLE_EXPIRED",
            resource_id=str(point.id),
            details={"count": count},
        )
    return count


def exchange(request, token: str, *, expected_point=None):
    from apps.billing.entitlements import lock_managed_company, require_operation
    from apps.commerce.models import Contract, Tag
    from apps.orders.models import ServiceSession, SessionPoint
    from apps.orders.shifts import check_shift, lock_service_unit

    rate_limit("access-ip:" + client_address(request), 120, 60)
    browser = browser_nonce(request)
    if not isinstance(browser, str):
        raise PermissionDenied("Atualize a página.")
    hashed = digest(token)
    candidate = ServicePoint.objects.filter(token_digest=hashed).first()
    tag = None
    if candidate is None:
        tag = Tag.objects.select_related("point").filter(
            token_digest=hashed, point__isnull=False, legacy_point_version__isnull=False,
        ).first()
        candidate = tag.point if tag else None
    if candidate is None or (expected_point is not None and candidate.pk != expected_point):
        raise NotFound()
    with transaction.atomic():
        lock_managed_company(candidate.unit.company_id)
        try:
            unit = lock_service_unit(candidate.unit_id)
        except PermissionDenied:
            raise NotFound() from None
        point = ServicePoint.objects.select_for_update(of=("self",)).select_related(
            "unit__company"
        ).filter(pk=candidate.pk, unit=unit, active=True, access_enabled=True).first()
        if point is None or (
            not usable_tag(point, tag.pk) if tag else point.token_digest != hashed
        ):
            raise NotFound()

        # A closing shift may reuse only the authenticated browser's active occupation.
        existing = active_device(request.COOKIES.get(settings.DEVICE_COOKIE_NAME))
        if existing is not None:
            if existing.point_id != point.pk:
                raise Conflict("Este navegador já está conectado a outra mesa.")
            return existing, cipher().decrypt(bytes(existing.token_ciphertext)).decode()

        link = SessionPoint.objects.filter(point=point, ended_at__isnull=True).first()
        session = ServiceSession.objects.select_for_update().get(pk=link.session_id) if link else None
        try:
            require_operation(unit.company_id, unit_id=unit.pk, lock=False)
        except PermissionDenied:
            if Contract.objects.filter(subscription__company_id=unit.company_id).exists():
                raise NotFound() from None
            raise
        check_shift(unit.pk, session)
        recovered = DeviceAccess.objects.filter(
            point=point, browser_digest=digest(browser), point_token_version=point.token_version,
            revoked_at__isnull=True, expires_at__gt=timezone.now(),
            session=session,
        ).first()
        if recovered is not None and device_is_current(recovered, point):
            return recovered, cipher().decrypt(bytes(recovered.token_ciphertext)).decode()
        if point.block_new_devices:
            raise PermissionDenied()
        authorized = DeviceAccess.objects.filter(
            **({"session": session} if session is not None else {"point": point, "session": None}),
            revoked_at__isnull=True, expires_at__gt=timezone.now(),
            point_token_version=F("point__token_version"),
        )
        if authorized.count() >= 5:
            reclaim_idle_devices(point, session)
        if authorized.count() >= 5:
            raise Conflict("Limite de dispositivos atingido.")
        capability = secrets.token_urlsafe(32)
        device = DeviceAccess.objects.create(
            point=point, tag=tag, session=session,
            token_digest=digest(capability),
            token_ciphertext=cipher().encrypt(capability.encode()),
            browser_digest=digest(browser), point_token_version=point.token_version,
            expires_at=timezone.now() + timedelta(hours=12),
        )
        AuditEvent.objects.create(
            unit=unit, action="DEVICE_AUTHORIZED", resource_id=str(device.id)
        )
        return device, capability


@transaction.atomic
def change_point(identity, identifier, data):
    require_permission(identity, "MANAGE_SERVICE_POINTS")
    point = (
        ServicePoint.objects.select_for_update()
        .filter(id=identifier, unit=identity.staff.unit)
        .first()
    )
    if point is None:
        raise NotFound()
    before = {"number": point.number, "name": point.name}
    update_point(point, data)
    AuditEvent.objects.create(
        unit=point.unit,
        staff=identity.staff,
        action="POINT_UPDATED",
        resource_id=str(point.id),
        reason=data["reason"],
        details={"before": before, "after": {"number": point.number, "name": point.name}},
    )
    return point


def update_point(point, data):
    if "menu" in data and data["menu"] != point.menu_id:
        from apps.catalog.models import Menu
        from apps.orders.models import SessionPoint

        if SessionPoint.objects.filter(point=point, ended_at__isnull=True).exists():
            raise Conflict("Finalize o atendimento antes de trocar o cardápio do ponto.")
        menu = Menu.objects.filter(id=data["menu"], unit=point.unit, active=True).first()
        if menu is None:
            raise ValidationError({"menu": "Selecione um cardápio ativo desta unidade."})
        data = {**data, "menu": menu}
        DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).update(
            revoked_at=timezone.now()
        )
    elif "menu" in data:
        data = {**data, "menu": point.menu}
    fields = (
        "number",
        "name",
        "active",
        "access_enabled",
        "nfc_enabled",
        "qr_enabled",
        "block_new_devices",
        "menu",
    )
    for key in fields:
        if key in data:
            setattr(point, key, data[key])
    try:
        with transaction.atomic():
            point.save(update_fields=[key for key in fields if key in data])
    except IntegrityError as error:
        raise ValidationError({"number": "Número já cadastrado nesta unidade."}) from error
    if not point.active:
        DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).update(
            revoked_at=timezone.now()
        )
    if not point.active or "menu" in data:
        from .admission import invalidate_admissions

        invalidate_admissions([point.id])
    from apps.orders.production import publish

    publish(None, "POINT_UPDATED", [], point=point)
    return point


@transaction.atomic
def revoke_device(identity, identifier, reason):
    require_permission(identity, "MANAGE_SERVICE_POINTS")
    candidate = DeviceAccess.objects.filter(id=identifier, point__unit=identity.staff.unit).first()
    if candidate is None:
        raise NotFound()
    ServicePoint.objects.select_for_update().get(id=candidate.point_id)
    DeviceAccess.objects.filter(id=identifier, revoked_at__isnull=True).update(
        revoked_at=timezone.now()
    )
    DeviceAdmission.objects.filter(device_id=identifier).update(status="REVOKED")
    AuditEvent.objects.create(
        unit=identity.staff.unit,
        staff=identity.staff,
        action="DEVICE_REVOKED",
        resource_id=str(identifier),
        reason=reason,
    )
