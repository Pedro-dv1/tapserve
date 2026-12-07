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
from common.registration_mode import activation_code_mode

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
        # Rotation invalidates the distributed URL, preserving existing device capabilities.
        DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).update(
            point_token_version=point.token_version
        )
        from .admission import invalidate_admissions

        DeviceAdmission.objects.filter(
            point=point, device__isnull=True, status__in=["PENDING", "APPROVED"]
        ).update(status="REVOKED")
        if data.get("revoke_devices", False):
            DeviceAccess.objects.filter(point=point, revoked_at__isnull=True).update(
                revoked_at=timezone.now()
            )
            invalidate_admissions([point.id])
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
    from apps.commerce.models import Tag
    from apps.commerce.services import CLEARED, READY

    if not point.access_enabled or not point.nfc_enabled:
        return False
    tags = Tag.objects.filter(
        pk=tag_id, point=point, revoked_at=None, state__in=READY,
    )
    if activation_code_mode():
        return tags.filter(
            Q(operational_company_id=point.unit.company_id)
            | Q(operational_company__isnull=True, shipment__unit_id=point.unit_id),
        ).exists()
    return tags.filter(
        Q(shipment__accepted_at__isnull=False) | Q(shipment__delivered_at__isnull=False),
        shipment__disputed_at__isnull=True, shipment__order__financial_state__in=CLEARED,
    ).exists()


def active_device(token: str | None):
    if not token or len(token) > 128:
        return None
    now = timezone.now()
    device = (
        DeviceAccess.objects.select_related("point__unit__company", "session")
        .filter(
            token_digest=digest(token),
            revoked_at__isnull=True,
            expires_at__gt=now,
            point__active=True,
            point__unit__active=True,
            point__unit__company__active=True,
        )
        .first()
    )
    if device is None or device.point_token_version != device.point.token_version:
        return None
    from apps.billing.entitlements import operation_restricted
    from apps.commerce.models import Contract

    if operation_restricted(device.point.unit):
        return None
    if device.tag_id:
        if not usable_tag(device.point, device.tag_id):
            return None
    elif activation_code_mode():
        if not device.point.access_enabled or not (device.point.qr_enabled or device.point.nfc_enabled):
            return None
    elif (
        (not device.point.qr_enabled or not device.point.access_enabled)
        and Contract.objects.filter(subscription__company_id=device.point.unit.company_id).exists()
    ):
        return None
    if device.session is not None and device.session.status not in {
        "OPEN",
        "CHECK_REQUESTED",
        "CLOSING",
        "REOPENED",
    }:
        return None
    return device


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
    rate_limit("access-ip:" + client_address(request), 30)
    rate_limit("access-point:" + digest(token), 30)
    browser = browser_nonce(request)
    if not isinstance(browser, str):
        raise PermissionDenied("Atualize a página.")
    from apps.commerce.models import Contract, Tag
    from apps.commerce.services import READY

    with transaction.atomic():
        hashed = digest(token)
        tag = Tag.objects.filter(token_digest=hashed, revoked_at=None, state__in=READY).first()
        point = (
            ServicePoint.objects.select_for_update(of=("self",))
            .select_related("unit__company")
            .filter(
                **({"pk": tag.point_id} if tag else {"token_digest": hashed}),
                active=True,
                access_enabled=True,
                unit__active=True,
                unit__company__active=True,
            )
            .first()
        )
        if point is None or (expected_point is not None and point.pk != expected_point):
            raise NotFound()
        from apps.billing.entitlements import require_operation

        by_code = activation_code_mode()
        commercial = not by_code and Contract.objects.filter(
            subscription__company_id=point.unit.company_id,
        ).exists()
        if tag and not usable_tag(point, tag.pk):
            raise NotFound()
        if commercial and not tag and not point.qr_enabled:
            raise NotFound()
        try:
            require_operation(point.unit.company_id, unit_id=point.unit_id, lock=False)
        except PermissionDenied:
            if commercial:
                raise NotFound() from None
            raise
        if not point.qr_enabled and not point.nfc_enabled:
            raise NotFound()
        from apps.orders.models import ServiceSession, SessionPoint
        from apps.orders.services import OPEN_STATES

        link = SessionPoint.objects.filter(point=point, ended_at__isnull=True).first()
        session = (
            ServiceSession.objects.select_for_update().get(id=link.session_id) if link else None
        )
        if session is not None and session.status not in OPEN_STATES:
            raise Conflict("O atendimento desta mesa está sendo encerrado. Tente novamente em instantes.")
        existing = active_device(request.COOKIES.get(settings.DEVICE_COOKIE_NAME))
        if existing is not None and existing.point_id != point.id:
            raise Conflict(
                "Este navegador já está conectado a outra mesa. "
                "Para abrir este link agora, use uma janela anônima ou outro navegador."
            )
        recovered = (
            DeviceAccess.objects.filter(
                point=point,
                tag=tag,
                browser_digest=digest(browser),
                point_token_version=point.token_version,
                revoked_at__isnull=True,
                expires_at__gt=timezone.now(),
            )
            .filter(Q(session__isnull=True) | Q(session__status__in=OPEN_STATES))
            .first()
        )
        device = existing if existing is not None else recovered
        if device is not None:
            if device.session_id is not None and (
                session is None or device.session_id != session.id
            ):
                raise Conflict("O atendimento desta mesa mudou. Leia o QR Code novamente em uma nova janela anônima.")
            if device.session_id is None and session is not None:
                device.session = session
                device.save(update_fields=["session"])
            return device, cipher().decrypt(bytes(device.token_ciphertext)).decode()
        if point.block_new_devices:
            raise PermissionDenied()
        from .admission import admission_for

        admission = None
        if not by_code and (not tag or tag.operational_company_id):
            admission = admission_for(point, digest(browser), session, tag=tag)
            if admission.status != "APPROVED":
                return admission, None
        authorized = DeviceAccess.objects.filter(
            **({"session": session} if session is not None else {"point": point}),
            revoked_at__isnull=True,
            expires_at__gt=timezone.now(),
            point_token_version=F("point__token_version"),
        ).filter(Q(session__isnull=True) | Q(session__status__in=OPEN_STATES))
        if authorized.count() >= 5:
            reclaim_idle_devices(point, session)
        if authorized.count() >= 5:
            raise Conflict("Limite de dispositivos atingido.")
        capability = secrets.token_urlsafe(32)
        device = DeviceAccess.objects.create(
            point=point,
            tag=tag,
            session=session,
            token_digest=digest(capability),
            token_ciphertext=cipher().encrypt(capability.encode()),
            browser_digest=digest(browser),
            point_token_version=point.token_version,
            expires_at=timezone.now() + timedelta(hours=12),
        )
        if admission:
            admission.device = device
            admission.save(update_fields=["device"])
        AuditEvent.objects.create(
            unit=point.unit, action="DEVICE_AUTHORIZED", resource_id=str(device.id)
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
