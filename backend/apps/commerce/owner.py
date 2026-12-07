import base64

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.response import Response

from apps.billing import asaas
from apps.billing.accounts import validated
from apps.billing.checkout import checkout_available, pix_offer_enabled
from apps.billing.models import Subscription
from apps.billing.views import BillingOwnerView
from apps.identity.provisioning import assign_responsible
from apps.identity.services import rate_limit
from apps.organizations.models import Company, Unit
from common.idempotency import Conflict
from common.network import client_address

from . import payments, serializers, shipping
from .models import CommerceEvent, Contract, PhysicalOrder, ServiceCase, Shipment
from .services import (
    activate,
    commercial_enabled,
    config,
    create_order,
    make_quotes,
    reserve_code,
    unit_active,
)


def order_data(order, *, staff=False):
    label = (
        asaas.hosted_checkout(order.checkout_id)
        if order.checkout_id
        and order.financial_state == "OPEN"
        and order.checkout_expires_at
        and order.checkout_expires_at > timezone.now()
        else None
    )
    return {
        "id": order.pk,
        "channel": order.channel,
        "financial_state": order.financial_state,
        "plate_cents": order.plate_cents,
        "freight_cents": order.freight_cents,
        "total_cents": order.total_cents,
        "payment_method": order.payment_method,
        "checkout_url": label if not staff else None,
        "created_at": order.created_at,
        "can_pix": order.financial_state == "OPEN"
        and order.payment_method == "PIX"
        and bool(order.payment_id),
        "shipments": [shipment_data(row, staff=staff) for row in order.shipments.all()],
    }


def shipment_data(row, *, staff=False):
    return {
        "id": row.pk,
        "unit": row.unit_id,
        "unit_name": row.unit.name,
        "quantity": row.quantity,
        "parcel": row.parcel,
        "status": row.provider_status,
        "label_state": row.label_state,
        "tracking": row.tracking,
        "delivered_at": row.delivered_at,
        "accepted_at": row.accepted_at,
        "representative_delivered_at": row.representative_delivered_at,
        "disputed_at": row.disputed_at,
        "active": unit_active(row.unit_id),
        "cases": list(row.cases.values("id", "kind", "state", "tracking", "refund_cents")),
        **({"address": row.address, "external_id": row.external_id} if staff else {}),
    }


def contract_for(company):
    return (
        Contract.objects.select_related("subscription")
        .filter(subscription__company_id=company)
        .first()
    )


class CommerceOwner(BillingOwnerView):
    def require_commerce(self):
        if not commercial_enabled() and not contract_for(self.company_id):
            raise NotFound()

    def order(self, identifier):
        return (
            PhysicalOrder.objects.select_related("contract__subscription")
            .filter(
                pk=identifier,
                contract__subscription__company_id=self.company_id,
            )
            .first()
        )


class OrdersView(CommerceOwner):
    def get(self, request):
        contract = contract_for(self.company_id)
        current = config()
        shipping_ready = bool(
            current.plate_cents
            and current.sender
            and current.package
            and current.services
            and shipping.connected()
            and checkout_available()
        )
        return Response(
            {
                "enabled": commercial_enabled(),
                "shipping_ready": shipping_ready,
                "plate_cents": current.plate_cents,
                "card_recurring": bool(
                    settings.ASAAS_CARD_TOKENIZATION_ENABLED and checkout_available()
                ),
                "pix_offer": checkout_available() and pix_offer_enabled(),
                "current_unit": self.staff.unit_id,
                "unit_active": unit_active(self.staff.unit_id) if contract else None,
                "units": list(
                    Unit.objects.filter(company_id=self.company_id, active=True)
                    .order_by("created_at")
                    .values("id", "name")
                ),
                "contract": {
                    "digital_pilot": contract.digital_pilot,
                    "first_due": contract.first_due,
                    "sync_state": contract.sync_state,
                    "method": contract.subscription.method,
                    "card_authorized": bool(contract.card_ciphertext),
                    "cancel_requested": bool(contract.subscription.cancel_requested_at),
                }
                if contract
                else None,
                "orders": [order_data(row) for row in contract.orders.order_by("-created_at")[:50]]
                if contract
                else [],
            }
        )

    def post(self, request):
        self.require_commerce()
        rate_limit("commerce-order:" + str(self.company_id), 12)
        additional = "plan" not in request.data and contract_for(self.company_id) is not None
        data = validated(
            serializers.OrderInput if additional else serializers.ContractInput, request
        )
        if data["channel"] == "SHIPPING" and not checkout_available():
            raise asaas.AsaasUnavailable()
        if data["channel"] == "REPRESENTATIVE":
            rate_limit("commerce-code-ip:" + client_address(request), 20)
        order = create_order(self.staff, data, additional=additional)
        return Response(order_data(order), status=201)


class QuoteView(CommerceOwner):
    def post(self, request):
        self.require_commerce()
        rate_limit("commerce-quote:" + str(self.company_id), 30)
        data = validated(serializers.QuoteInput, request)
        unit = Unit.objects.filter(pk=data["unit"], company_id=self.company_id, active=True).first()
        if not unit:
            raise NotFound()
        rows = make_quotes(unit, data["address"], data["quantity"])
        return Response(
            [
                {
                    "id": row.pk,
                    "name": row.selection["name"],
                    "days": row.selection["days"],
                    "cents": row.selection["cents"],
                    "expires_at": row.expires_at,
                }
                for row in rows
            ]
        )


class ReserveView(CommerceOwner):
    def post(self, request):
        self.require_commerce()
        rate_limit("commerce-code-user:" + str(self.staff.user_id), 10)
        rate_limit("commerce-code-ip:" + client_address(request), 20)
        data = validated(serializers.ReserveInput, request)
        with transaction.atomic():
            company = Company.objects.select_for_update().get(pk=self.company_id)
            row = reserve_code(company, data["key"], data["representative_code"])
        return Response({"reserved_until": row.reserved_until})


class UnitsView(CommerceOwner):
    def post(self, request):
        self.require_commerce()
        rate_limit("commerce-unit:" + str(self.company_id), 15)
        data = validated(serializers.UnitInput, request)
        with transaction.atomic():
            company = Company.objects.select_for_update().get(pk=self.company_id)
            sub = Subscription.objects.filter(company=company).select_related("plan").first()
            if sub:
                raise Conflict(
                    "Adicione unidades de um contrato vigente nas configurações da assinatura."
                )
            slug = (slugify(data["name"])[:40] or "unidade") + "-" + data["key"].hex
            unit = Unit.objects.filter(company=company, slug=slug).first()
            if not unit:
                if company.units.count() >= 15:
                    raise ValidationError("A empresa alcançou o máximo de unidades.")
                unit = Unit.objects.create(company=company, slug=slug, name=data["name"])
                assign_responsible(
                    unit,
                    user=request.user,
                    name=self.staff.name,
                    login_code=self.staff.login_code,
                    pin_hash=self.staff.pin_hash,
                )
        return Response({"id": unit.pk, "name": unit.name}, status=201)


class OrderPaymentView(CommerceOwner):
    def post(self, request, identifier):
        rate_limit("commerce-payment:" + str(self.company_id), 15)
        order = self.order(identifier)
        if not order:
            raise NotFound()
        if order.payment_method and order.financial_state == "PENDING":
            payments.create_payment(order)
        else:
            payments.reconcile_order(order)
        order.refresh_from_db()
        return Response(order_data(order))

    def get(self, request, identifier):
        rate_limit("commerce-pix:" + str(self.company_id), 20)
        order = self.order(identifier)
        if not order or not order_data(order)["can_pix"]:
            raise NotFound()
        result = asaas.api("GET", f"/payments/{asaas.resource(order.payment_id)}/pixQrCode")
        try:
            image, payload = result["encodedImage"], result["payload"]
            if (
                not 0 < len(image) <= 524288
                or not 0 < len(payload) <= 4096
                or not base64.b64decode(image, validate=True).startswith(b"\x89PNG\r\n\x1a\n")
            ):
                raise ValueError()
        except (KeyError, ValueError, TypeError):
            raise asaas.AsaasUnavailable() from None
        return Response({"encodedImage": image, "payload": payload})


class CardView(CommerceOwner):
    def post(self, request):
        if not request.is_secure():
            raise PermissionDenied()
        rate_limit("commerce-tokenize:" + str(self.company_id), 5)
        data = validated(serializers.CardInput, request)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            contract = contract_for(self.company_id)
            if (
                not contract
                or contract.subscription.method != "CARD"
                or (contract.subscription.cancel_requested_at or contract.sync_state == "REVIEW")
            ):
                raise Conflict("A contratação não pode receber essa autorização.")
            payments.tokenize(
                contract, data["credit_card"], data["holder"], client_address(request)
            )
            CommerceEvent.objects.create(
                kind="CARD_AUTHORIZED",
                staff=self.staff,
                resource=str(contract.pk),
            )
            if contract.sync_state == "BLOCKED":
                Contract.objects.filter(pk=contract.pk).update(
                    sync_state="PENDING", sync_checked_at=None
                )
        return Response(status=204)


class ContractActionView(CommerceOwner):
    def post(self, request):
        rate_limit("commerce-contract-action:" + str(self.company_id), 10)
        data = validated(serializers.OwnerAction, request)
        if (
            data["action"] not in {"PIX_FALLBACK", "CANCEL_PIX", "RETRY_SYNC"}
            or not data["accepted"]
        ):
            raise ValidationError("Confirme a mudança de autorização.")
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            contract = contract_for(self.company_id)
            if not contract or contract.subscription.cancel_requested_at:
                raise NotFound()
            sub = contract.subscription
            if data["action"] == "PIX_FALLBACK":
                if sub.external_id or contract.sync_state == "REVIEW":
                    raise Conflict("A assinatura em conciliação precisa ser analisada.")
                sub.method = "PIX"
                sub.save(update_fields=["method"])
                contract.card_ciphertext = None
                contract.sync_state = "PENDING" if contract.first_due else "WAITING"
                contract.save(update_fields=["card_ciphertext", "sync_state"])
            elif data["action"] == "CANCEL_PIX":
                if sub.method != "PIX_OFFER" or not sub.external_id:
                    raise Conflict("Não há uma autorização Pix Automático vinculada.")
                authorization = sub.authorizations.filter(status__in=["CREATED", "ACTIVE"]).first()
                if not authorization:
                    raise Conflict("A autorização Pix ainda precisa ser conciliada.")
                asaas.api(
                    "DELETE",
                    f"/pix/automatic/authorizations/{asaas.resource(authorization.external_id)}",
                )
                payments.reconcile_authorizations(sub)
            else:
                if contract.sync_state not in {"PENDING", "REVIEW"}:
                    raise Conflict("A sincronização não está pendente.")
                contract.sync_checked_at = None
                contract.save(update_fields=["sync_checked_at"])
            CommerceEvent.objects.create(
                staff=self.staff,
                kind=data["action"],
                resource=str(contract.pk),
            )
        return Response(status=202)


class ShipmentOwnerView(CommerceOwner):
    def post(self, request, identifier):
        rate_limit("commerce-delivery:" + str(self.company_id), 20)
        data = validated(serializers.OwnerAction, request)
        action = data["action"]
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            row = (
                Shipment.objects.select_for_update()
                .select_related("order")
                .filter(
                    pk=identifier,
                    unit__company_id=self.company_id,
                )
                .first()
            )
            if not row:
                raise NotFound()
            if action == "ACCEPT":
                if not data["accepted"]:
                    raise ValidationError("Confirme o recebimento das plaquinhas desta unidade.")
                activate(row.pk, "MANUAL", self.staff)
            else:
                if action not in {"DISPUTE", "RETURN", "REPLACEMENT"} or not data.get("reason"):
                    raise ValidationError("Informe o motivo da solicitação.")
                if (
                    row.cases.filter(kind=action)
                    .exclude(state__in=["REJECTED", "REFUNDED", "CLOSED"])
                    .exists()
                ):
                    raise Conflict("Já existe uma solicitação em análise.")
                case = ServiceCase.objects.create(shipment=row, kind=action, reason=data["reason"])
                if action == "DISPUTE":
                    row.disputed_at = timezone.now()
                    row.save(update_fields=["disputed_at"])
                CommerceEvent.objects.create(
                    order=row.order,
                    shipment=row,
                    staff=self.staff,
                    resource=str(case.pk),
                    kind=action,
                )
        return Response(shipment_data(row), status=202)
