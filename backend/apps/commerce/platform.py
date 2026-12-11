import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.access.models import ServicePoint
from apps.access.services import capability_url, cipher, digest, point_url
from apps.billing.accounts import validated, validated_password
from apps.identity.models import PlatformOperator
from apps.identity.platform import PlatformView
from apps.identity.services import rate_limit
from apps.organizations.models import Company
from common.idempotency import Conflict

from . import logistics, payments, serializers, shipping
from .models import (
    CommerceEvent,
    CommercialSettings,
    Contract,
    PhysicalOrder,
    RepresentativeCode,
    ServiceCase,
    Shipment,
    ShippingEvent,
    Tag,
)
from .owner import order_data, shipment_data
from .services import CLEARED, activate, config, issue_code, prepared_shipment, revoke_tag

ADMIN = "ADMIN"
REP = "REPRESENTATIVE"
FINANCE = "FINANCE"
INVENTORY = "INVENTORY"
SETTING_FIELDS = (
    "plate_cents",
    "sender",
    "package",
    "services",
    "supplier",
    "fiscal_policy",
    "reservation_minutes",
)


def settings_data(row):
    return {key: getattr(row, key) for key in SETTING_FIELDS}


def scoped_shipments(operator):
    query = Shipment.objects.select_related("unit", "order__representative_code")
    if operator.role == REP:
        query = query.filter(order__representative_code__representative=operator)
    return query


def tag_data(tag, *, url=False):
    return {
        "code": tag.pk,
        "batch": tag.batch,
        "state": tag.state,
        "representative": tag.representative_id,
        "shipment": tag.shipment_id,
        "point": tag.point_id,
        "table": tag.point.label if tag.point else None,
        "url": (point_url(tag.point) if tag.point_id else capability_url(tag.token_ciphertext))
        if url and not tag.revoked_at else None,
    }


def code_data(row):
    now = timezone.now()
    expired = (
        row.state == "AVAILABLE"
        and row.expires_at <= now
        or row.state == "RESERVED"
        and (row.reserved_until is None or row.reserved_until <= now)
    )
    return {
        "id": row.pk,
        "state": "EXPIRED" if expired else row.state,
        "representative": row.representative_id,
        "expires_at": row.expires_at,
        "reserved_until": row.reserved_until,
    }


def page(request, rows, serialize):
    paging = PageNumberPagination()
    paging.page_size = 25
    entries: list = paging.paginate_queryset(rows, request) or []
    return paging.get_paginated_response([serialize(row) for row in entries])


class SettingsView(PlatformView):
    def get(self, request):
        return Response(
            {
                **settings_data(config()),
                "oauth_configured": shipping.configured(),
                "oauth_connected": shipping.connected(),
            }
        )

    def patch(self, request):
        data = validated(serializers.SettingsInput, request)
        reason = data.pop("reason")
        with transaction.atomic():
            row, _ = CommercialSettings.objects.select_for_update().get_or_create(pk=1)
            before = settings_data(row)
            for key, value in data.items():
                setattr(row, key, value)
            if row.package and (
                row.package["tare_grams"] + row.package["plate_grams"] * row.package["capacity"]
                > 500_000
            ):
                raise ValidationError("Peso máximo da embalagem acima de 500 kg.")
            row.save(update_fields=list(data))
            CommerceEvent.objects.create(
                operator=request.auth,
                kind="SETTINGS_CHANGED",
                detail={"before": before, "after": settings_data(row), "reason": reason},
            )
        return self.get(request)


class OperatorsView(PlatformView):
    def get(self, request):
        return Response(
            list(
                PlatformOperator.objects.exclude(role=ADMIN)
                .order_by("user__username")
                .values("pk", "active", "role", "user__username")[:100]
            )
        )

    def post(self, request):
        data = validated(serializers.OperatorInput, request)
        with transaction.atomic():
            model = get_user_model()
            user = model.objects.filter(username=data["username"]).first()
            if not user:
                if not data.get("password"):
                    raise ValidationError("Informe uma senha inicial para a nova conta.")
                user = model(username=data["username"])
                validated_password(data["password"], user)
                user.set_password(data["password"])
                try:
                    with transaction.atomic():
                        user.save(force_insert=True)
                except IntegrityError:
                    raise Conflict("O usuário foi cadastrado por outro operador.") from None
            elif not user.is_active or data.get("password"):
                raise Conflict("A conta já existe. Remova a senha inicial para vincular um usuário ativo.")
            operator, created = PlatformOperator.objects.get_or_create(
                user=user,
                defaults={"role": data["role"]},
            )
            if not created and operator.role != data["role"]:
                raise Conflict("A conta já tem outra função na plataforma.")
            if not operator.active:
                operator.active = True
                operator.save(update_fields=["active"])
            CommerceEvent.objects.create(
                operator=request.auth,
                kind="OPERATOR_ENABLED",
                resource=str(operator.pk),
                detail={"role": operator.role},
            )
        return Response({"id": operator.pk}, status=201)


class OperatorDisableView(PlatformView):
    def post(self, request, identifier):
        with transaction.atomic():
            row = (
                PlatformOperator.objects.select_for_update()
                .exclude(role=ADMIN)
                .filter(pk=identifier)
                .first()
            )
            if not row:
                raise NotFound()
            row.active = False
            row.save(update_fields=["active"])
            RepresentativeCode.objects.filter(
                representative=row,
                state__in=["AVAILABLE", "RESERVED"],
            ).update(state="REVOKED")
            CommerceEvent.objects.create(
                operator=request.auth,
                kind="OPERATOR_DISABLED",
                resource=str(row.pk),
            )
        return Response(status=204)


class CodesView(PlatformView):
    roles = (ADMIN, REP)

    def get(self, request):
        rows = RepresentativeCode.objects.order_by("-created_at")
        if request.auth.role == REP:
            rows = rows.filter(representative=request.auth)
        return page(request, rows, code_data)

    def post(self, request):
        rate_limit("commerce-issue-code:" + str(request.auth.pk), 20)
        data = validated(serializers.CodeInput, request)
        row, plaintext = issue_code(request.auth, data.get("representative"), data.get("company"))
        return Response({**code_data(row), "code": plaintext}, status=201)


class RevokeCodeView(PlatformView):
    roles = (ADMIN, REP)

    def post(self, request, identifier):
        with transaction.atomic():
            rows = RepresentativeCode.objects.select_for_update().filter(pk=identifier)
            if request.auth.role == REP:
                rows = rows.filter(representative=request.auth)
            row = rows.first()
            if not row:
                raise NotFound()
            if row.state not in {"AVAILABLE", "RESERVED"}:
                raise Conflict("Código encerrado.")
            row.state = "REVOKED"
            row.save(update_fields=["state"])
            CommerceEvent.objects.create(
                operator=request.auth, kind="CODE_REVOKED", resource=str(row.pk)
            )
        return Response(status=204)


class OrdersView(PlatformView):
    roles = (ADMIN, REP, INVENTORY, FINANCE)

    def get(self, request):
        rows = PhysicalOrder.objects.prefetch_related(
            "shipments__unit", "shipments__cases"
        ).order_by("-created_at")
        if request.auth.role == REP:
            rows = rows.filter(representative_code__representative=request.auth)
        channel = request.query_params.get("channel")
        state = request.query_params.get("state")
        if channel:
            rows = rows.filter(channel=channel)
        if state:
            rows = rows.filter(financial_state=state[:18])
        return page(
            request,
            rows,
            lambda row: {
                **order_data(row, staff=request.auth.role != REP),
                "checkout_url": None,
                "can_pix": False,
            },
        )


class DetailView(PlatformView):
    roles = (ADMIN, REP, INVENTORY, FINANCE)

    def get(self, request, identifier):
        rows = PhysicalOrder.objects.filter(pk=identifier)
        if request.auth.role == REP:
            rows = rows.filter(representative_code__representative=request.auth)
        order = rows.first()
        if not order:
            raise NotFound()
        result = order_data(order, staff=request.auth.role != REP)
        result.update(checkout_url=None, can_pix=False)
        result["events"] = list(
            order.events.order_by("-created_at").values(
                "kind",
                "created_at",
                "shipment_id",
                *(("detail", "resource") if request.auth.role in (ADMIN, FINANCE) else ()),
            )[:100]
        )
        for item in result["shipments"]:
            item["tables"] = list(
                ServicePoint.objects.filter(
                    unit_id=item["unit"],
                    type="TABLE",
                    active=True,
                )
                .order_by("number")
                .values("id", "number", "name")
            )
        return Response(result)


def representative(identifier):
    if identifier is None:
        return None
    row = PlatformOperator.objects.filter(
        pk=identifier, active=True, role=REP, user__is_active=True
    ).first()
    if not row:
        raise NotFound("Representante indisponível.")
    return row


class TagsView(PlatformView):
    roles = (ADMIN, REP, INVENTORY)

    def get(self, request):
        rows = Tag.objects.filter(operational_company__isnull=True).select_related("point").order_by("pk")
        if request.auth.role == REP:
            rows = rows.filter(representative=request.auth)
        if request.query_params.get("batch"):
            rows = rows.filter(batch=request.query_params["batch"][:60])
        if request.query_params.get("code"):
            rows = rows.filter(pk=request.query_params["code"][:60])
        return page(request, rows, tag_data)

    def post(self, request):
        if request.auth.role == REP:
            raise PermissionDenied()
        data = validated(serializers.TagImport, request)
        rep = representative(data.get("representative"))
        rows = []
        crypt = cipher()
        for code in data["codes"]:
            token = secrets.token_urlsafe(32)
            rows.append(
                Tag(
                    code=code,
                    batch=data["batch"],
                    representative=rep,
                    token_digest=digest(token),
                    token_ciphertext=crypt.encrypt(token.encode()),
                )
            )
        try:
            with transaction.atomic():
                Tag.objects.bulk_create(rows)
                CommerceEvent.objects.create(
                    operator=request.auth,
                    kind="TAGS_IMPORTED",
                    resource=data["batch"],
                    detail={"codes": data["codes"], "representative": rep.pk if rep else None},
                )
        except IntegrityError:
            raise Conflict("Há um código de inventário já cadastrado.") from None
        return Response({"count": len(rows)}, status=201)


class TagView(PlatformView):
    roles = TagsView.roles

    def rows(self, request):
        rows = Tag.objects.filter(operational_company__isnull=True)
        return rows.filter(representative=request.auth) if request.auth.role == REP else rows

    def get(self, request, identifier):
        row = self.rows(request).filter(pk=identifier).first()
        if not row:
            raise NotFound()
        return Response(tag_data(row, url=True))

    def post(self, request, identifier):
        data = validated(serializers.TagAction, request)
        action = data["action"]
        shipment_id = data.get("unit_shipment")
        with transaction.atomic():
            shipment = None
            if shipment_id:
                shipments = scoped_shipments(request.auth)
                company_id = (
                    shipments.filter(pk=shipment_id)
                    .values_list("unit__company_id", flat=True)
                    .first()
                )
                if not company_id:
                    raise NotFound()
                Company.objects.select_for_update().get(pk=company_id)
                shipment = shipments.filter(pk=shipment_id).first()
            row = self.rows(request).select_for_update().filter(pk=identifier).first()
            if not row:
                raise NotFound()
            if row.revoked_at:
                raise Conflict("Tag revogada.")
            old_state = row.state
            if action == "TRANSFER":
                if request.auth.role == REP or row.point_id or not data.get("reason"):
                    raise PermissionDenied()
                row.representative = representative(data.get("representative"))
                row.save(update_fields=["representative"])
            elif action in {"LOST", "DEFECT", "RETURNED", "REVOKED"}:
                if not data.get("reason") or (
                    request.auth.role == REP and action in {"RETURNED", "REVOKED"}
                ):
                    raise PermissionDenied()
                revoke_tag(row, action)
            elif action == "NUMBERED":
                if (
                    not shipment
                    or row.state != "TESTED"
                    or row.point_id
                    or shipment.disputed_at
                    or shipment.order.financial_state not in CLEARED
                    or (
                        row.representative_id is not None
                        and (
                            not shipment.order.representative_code
                            or shipment.order.representative_code.representative_id
                            != row.representative_id
                        )
                    )
                    or shipment.tags.filter(revoked_at=None).count() >= shipment.quantity
                ):
                    raise Conflict("A tag ou a remessa ainda não permite vinculação.")
                point = (
                    ServicePoint.objects.select_for_update()
                    .filter(
                        pk=data.get("point"),
                        unit_id=shipment.unit_id,
                        type="TABLE",
                        active=True,
                    )
                    .first()
                )
                if not point or Tag.objects.filter(point=point, revoked_at=None).exists():
                    raise Conflict("Selecione uma mesa ativa sem outra tag vinculada.")
                row.point, row.shipment, row.state = point, shipment, action
                row.save(update_fields=["point", "shipment", "state"])
                point.access_enabled, point.nfc_enabled = True, True
                point.save(update_fields=["access_enabled", "nfc_enabled"])
            else:
                expected = {"WRITTEN": "STOCK", "TESTED": "WRITTEN", "PACKED": "NUMBERED"}
                if row.state != expected[action] or (
                    request.auth.role == REP and action == "PACKED"
                ):
                    raise Conflict("A sequência de produção não permite esta ação.")
                row.state = action
                row.save(update_fields=["state"])
            CommerceEvent.objects.create(
                operator=request.auth,
                shipment=row.shipment,
                order=row.shipment.order if row.shipment else None,
                kind="TAG_" + action,
                resource=row.pk,
                detail={
                    "from": old_state,
                    "point": str(row.point_id) if row.point_id else None,
                    "reason": data.get("reason", ""),
                    "representative": row.representative_id,
                },
            )
        return Response(tag_data(row))


class TagScanView(PlatformView):
    roles = TagView.roles

    def post(self, request):
        rate_limit("commerce-nfc-scan:" + str(request.auth.pk), 40)
        value = request.data.get("url")
        prefix = settings.PUBLIC_APP_ORIGIN + "/a/"
        if (
            not isinstance(value, str)
            or not value.startswith(prefix)
            or len(value) != len(prefix) + 43
        ):
            raise NotFound()
        token_digest = digest(value.removeprefix(prefix))
        rows = Tag.objects.filter(
            Q(token_digest=token_digest) | Q(point__token_digest=token_digest),
            revoked_at=None, operational_company__isnull=True,
        )
        if request.auth.role == REP:
            rows = rows.filter(representative=request.auth)
        row = rows.first()
        if not row:
            raise NotFound()
        return Response(tag_data(row))


class ShipmentView(PlatformView):
    roles = (ADMIN, REP, INVENTORY)

    def post(self, request, identifier):
        rate_limit("commerce-shipping:" + str(request.auth.pk), 40)
        data = validated(serializers.ShipmentAction, request)
        row = scoped_shipments(request.auth).filter(pk=identifier).first()
        if not row:
            raise NotFound()
        action = data["action"]
        if request.auth.role == REP and action != "DELIVERED_BY_REP":
            raise PermissionDenied()
        if action in logistics.PACKING_ACTIONS:
            logistics.label_command(row, action, request.auth, data.get("fiscal_reference", ""))
        elif action == "PRINT":
            return Response({"url": logistics.print_label(row)})
        elif action == "TRACK":
            logistics.reconcile_shipment(row)
        elif action == "CANCEL_LABEL":
            if not data.get("evidence"):
                raise ValidationError("Informe o motivo do cancelamento.")
            logistics.cancel_label(row, request.auth, data["evidence"])
        elif action == "ATTACH_LABEL":
            if not data.get("external_id"):
                raise ValidationError("Informe o identificador de etiqueta conferido.")
            logistics.attach_label(row, data["external_id"])
            CommerceEvent.objects.create(
                operator=request.auth,
                order=row.order,
                shipment=row,
                kind="LABEL_ATTACHED",
            )
        else:
            if not data.get("evidence"):
                raise ValidationError("Informe a referência do comprovante.")
            with transaction.atomic():
                Company.objects.select_for_update().get(pk=row.unit.company_id)
                row = scoped_shipments(request.auth).select_for_update(of=("self",)).get(pk=row.pk)
                if action == "DELIVERED_BY_REP":
                    if (
                        request.auth.role == INVENTORY
                        or row.order.channel != "REPRESENTATIVE"
                        or not prepared_shipment(row)
                    ):
                        raise Conflict(
                            "Confira a vinculação de todas as placas antes de registrar a entrega."
                        )
                    if not row.representative_delivered_at:
                        row.representative_delivered_at = timezone.now()
                        row.save(update_fields=["representative_delivered_at"])
                elif action in {"RESOLVE_DISPUTE", "VERIFY_CARRIER_DELIVERY"}:
                    if request.auth.role != ADMIN:
                        raise PermissionDenied()
                    if action == "VERIFY_CARRIER_DELIVERY":
                        if row.order.channel != "SHIPPING" or not prepared_shipment(
                            row, packaging=True
                        ):
                            raise Conflict("Confira o comprovante e a produção da remessa.")
                        row.delivered_at = row.delivered_at or timezone.now()
                    row.disputed_at = None
                    row.save(update_fields=["disputed_at", "delivered_at"])
                    row.cases.filter(kind="DISPUTE", state="OPEN").update(state="CLOSED")
                    if row.delivered_at:
                        try:
                            activate(row.pk, "OPERATOR")
                        except Conflict:
                            pass
                CommerceEvent.objects.create(
                    operator=request.auth,
                    order=row.order,
                    shipment=row,
                    kind=action,
                    detail={"evidence": data["evidence"]},
                )
        row.refresh_from_db()
        return Response(shipment_data(row, staff=request.auth.role != REP))


class FinanceView(PlatformView):
    roles = (ADMIN, FINANCE)

    def post(self, request, identifier):
        data = validated(serializers.FinanceAction, request)
        action = data["action"]
        rate_limit("commerce-finance:" + str(request.auth.pk), 30)
        row = PhysicalOrder.objects.filter(pk=identifier).first()
        if not row:
            raise NotFound()
        if action == "RECONCILE":
            payments.reconcile_order(row)
        else:
            with transaction.atomic():
                row = PhysicalOrder.objects.select_for_update().get(pk=row.pk)
                if (
                    row.channel != "REPRESENTATIVE"
                    or row.financial_state != "PENDING"
                    or row.payment_method
                ):
                    raise Conflict("A condição financeira já está definida ou em conciliação.")
                if action == "BONIFY":
                    row.financial_state = "BONIFIED"
                else:
                    if not row.total_cents and not data.get("cents"):
                        raise ValidationError("Informe o valor comercial aprovado.")
                    row.total_cents = row.total_cents or data["cents"]
                    if action == "EXTERNAL_PAID":
                        row.financial_state, row.paid_at = "EXTERNAL_PAID", timezone.now()
                    else:
                        if not data.get("method"):
                            raise ValidationError("Escolha o meio de pagamento.")
                        row.payment_method = data["method"]
                row.save(
                    update_fields=["financial_state", "total_cents", "paid_at", "payment_method"]
                )
                CommerceEvent.objects.create(
                    operator=request.auth,
                    order=row,
                    kind=action,
                    detail={"reason": data["reason"], "cents": row.total_cents},
                )
            if action == "CHARGE":
                payments.create_payment(row)
        row.refresh_from_db()
        return Response(order_data(row, staff=True))


class CasesView(PlatformView):
    roles = (ADMIN, FINANCE, INVENTORY)

    def get(self, request):
        rows = ServiceCase.objects.order_by("-created_at")
        return page(
            request,
            rows,
            lambda row: {
                "id": row.pk,
                "shipment": row.shipment_id,
                "kind": row.kind,
                "state": row.state,
                "reason": row.reason,
                "tracking": row.tracking,
                "refund_cents": row.refund_cents,
            },
        )


class CaseView(CasesView):
    def post(self, request, identifier):
        data = validated(serializers.CaseAction, request)
        case = ServiceCase.objects.select_related("shipment__order").filter(pk=identifier).first()
        if not case:
            raise NotFound()
        action = data["action"]
        if action == "REFUND":
            if request.auth.role not in (ADMIN, FINANCE):
                raise PermissionDenied()
            if "cents" not in data:
                raise ValidationError("Informe o valor a estornar.")
            payments.issue_refund(case, request.auth, data["cents"])
        else:
            with transaction.atomic():
                Company.objects.select_for_update().get(pk=case.shipment.unit.company_id)
                case = ServiceCase.objects.select_for_update().get(pk=identifier)
                if case.kind == "DISPUTE":
                    raise Conflict("Analise a contestação no detalhe da remessa.")
                if action in {"APPROVE", "REJECT"} and case.state == "OPEN":
                    case.state = "APPROVED" if action == "APPROVE" else "REJECTED"
                    case.tracking = data.get("tracking", "")
                elif action == "RECEIVE" and case.state == "APPROVED":
                    if request.auth.role not in (ADMIN, INVENTORY):
                        raise PermissionDenied()
                    tags = (
                        Tag.objects.select_for_update()
                        .filter(
                            shipment=case.shipment,
                            pk__in=data.get("tags", []),
                        )
                        .exclude(state=Tag.State.RETURNED)
                    )
                    rows = list(tags)
                    if not rows or len(rows) != len(set(data["tags"])):
                        raise ValidationError("Identifique as placas recebidas desta remessa.")
                    for tag in rows:
                        revoke_tag(tag, "RETURNED")
                    case.state = "RETURNED"
                else:
                    raise Conflict("A etapa atual do atendimento não permite esta ação.")
                case.save(update_fields=["state", "tracking"])
                CommerceEvent.objects.create(
                    operator=request.auth,
                    order=case.shipment.order,
                    shipment=case.shipment,
                    resource=str(case.pk),
                    kind="CASE_" + action,
                    detail={"reason": data["reason"], "tags": data.get("tags", [])},
                )
        case.refresh_from_db()
        return Response({"id": case.pk, "state": case.state})


class OAuthStartView(PlatformView):
    def post(self, request):
        rate_limit("commerce-oauth:" + str(request.auth.pk), 6)
        state = secrets.token_urlsafe(32)
        url = shipping.authorization_url(state)
        request.session["melhor_envio_oauth"] = {
            "digest": digest(state),
            "operator": request.auth.pk,
            "expires": int((timezone.now() + timedelta(minutes=10)).timestamp()),
        }
        return Response({"url": url})


class OAuthCallbackView(PlatformView):
    def get(self, request):
        state = request.query_params.get("state", "")
        code = request.query_params.get("code", "")
        pending = request.session.pop("melhor_envio_oauth", None)
        if (
            not pending
            or pending["operator"] != request.auth.pk
            or not request.is_secure()
            or pending["expires"] < int(timezone.now().timestamp())
            or len(state) != 43
            or not constant_time_compare(pending["digest"], digest(state))
        ):
            raise PermissionDenied()
        if not 0 < len(code) <= 4096 or request.query_params.get("error"):
            return redirect("/platform?shipping=refused#commerce")
        try:
            shipping.exchange_code(code)
        except (shipping.ShippingRejected, shipping.ShippingUnavailable):
            return redirect("/platform?shipping=failed#commerce")
        CommerceEvent.objects.create(operator=request.auth, kind="OAUTH_CONNECTED")
        return redirect("/platform?shipping=connected#commerce")


class PendingView(PlatformView):
    roles = (ADMIN, FINANCE, INVENTORY)

    def get(self, request):
        return Response(
            {
                "contracts": list(
                    Contract.objects.exclude(sync_state__in=["SYNCED", "CANCELED"]).values(
                        "id",
                        "sync_state",
                        "first_due",
                        "subscription__company_id",
                    )[:100]
                )
                if request.auth.role in (ADMIN, FINANCE)
                else [],
                "shipping": list(
                    ShippingEvent.objects.filter(processed_at=None)
                    .order_by("-received_at")
                    .values("key", "kind", "attempts", "error", "resource_id")[:100]
                )
                if request.auth.role in (ADMIN, INVENTORY)
                else [],
            }
        )


class RetryEventView(PlatformView):
    roles = (ADMIN, INVENTORY)

    def post(self, request, identifier):
        changed = ShippingEvent.objects.filter(pk=identifier, processed_at=None).update(
            attempts=0,
            retry_at=timezone.now(),
        )
        if not changed:
            raise NotFound()
        CommerceEvent.objects.create(
            operator=request.auth, kind="SHIPPING_EVENT_REQUEUED", resource=identifier
        )
        return Response(status=202)


class AuditView(PlatformView):
    def get(self, request):
        return page(
            request,
            CommerceEvent.objects.order_by("-created_at", "-pk"),
            lambda row: {
                "kind": row.kind,
                "operator": row.operator_id,
                "staff": row.staff_id,
                "resource": row.resource,
                "created_at": row.created_at,
                "detail": row.detail,
            },
        )
