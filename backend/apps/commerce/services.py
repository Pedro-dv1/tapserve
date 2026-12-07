import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone
from django.utils.crypto import salted_hmac
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.access.models import DeviceAccess, ServicePoint
from apps.access.services import cipher, create_point_record
from apps.billing.checkout import checkout_available, pix_offer_enabled
from apps.billing.entitlements import EXTRA_CENTS, EXTRA_TABLES, usage_for
from apps.billing.models import OwnerRegistration, Plan, Subscription
from apps.billing.reconcile import ZONE, next_month
from apps.identity.models import AuditEvent, PlatformOperator
from apps.organizations.models import Company, Unit
from common.idempotency import Conflict, request_digest

from . import shipping
from .models import (
    CommerceEvent,
    CommercialSettings,
    Contract,
    FreightQuote,
    PhysicalOrder,
    RepresentativeCode,
    Shipment,
    Tag,
    UnitActivation,
)

PLANS = ("INITIAL", "COMMERCIAL", "PROFESSIONAL")
CLEARED = ("PAID", "BONIFIED", "EXTERNAL_PAID")
READY = (Tag.State.NUMBERED, Tag.State.PACKED)


def config():
    return CommercialSettings.objects.filter(pk=1).first() or CommercialSettings()


def commercial_enabled():
    return settings.TAPSERVE_PHYSICAL_CHECKOUT_ENABLED


def digital_pilot_enabled():
    return settings.TAPSERVE_DIGITAL_PILOT_ENABLED and settings.ASAAS_ENVIRONMENT == "sandbox"


@transaction.atomic
def enroll_digital_pilot(staff, data):
    from apps.billing import asaas

    if not digital_pilot_enabled():
        raise PermissionDenied("Contratação digital indisponível neste ambiente.")
    if not checkout_available():
        raise asaas.AsaasUnavailable()
    if not data.get("accepted") or not data.get("tax_id"):
        raise ValidationError("Informe o CPF ou CNPJ e confirme as condições da assinatura.")
    if data["method"] != "PIX":
        raise ValidationError({"method": "O piloto digital utiliza Pix mensal."})
    company = Company.objects.select_for_update().get(pk=staff.unit.company_id)
    owner = OwnerRegistration.objects.filter(
        company=company, user=staff.user, verified_at__isnull=False,
    ).first()
    if not owner:
        raise PermissionDenied()
    plan = Plan.objects.filter(code=data["plan"], active=True, code__in=PLANS).first()
    blocks = data["extra_blocks"]
    usage = usage_for(company.pk)
    if not plan or usage["units"] > plan.unit_limit or usage["tables"] > plan.table_limit + blocks * EXTRA_TABLES:
        raise ValidationError({"plan": "O plano não comporta as mesas ou unidades cadastradas."})
    sub = Subscription.objects.filter(company=company).first()
    if sub:
        contract = getattr(sub, "commercial_contract", None)
        if (contract and contract.digital_pilot and not sub.cancel_requested_at
                and sub.plan_id == plan.pk and sub.extra_table_blocks == blocks
                and cipher().decrypt(bytes(contract.tax_ciphertext)).decode() == data["tax_id"]):
            return sub
        raise Conflict("Já existe uma contratação vinculada à empresa.")
    sub = Subscription.objects.create(
        company=company, plan=plan, extra_table_blocks=blocks, method="PIX",
        monthly_cents=plan.monthly_cents + blocks * EXTRA_CENTS, status="PENDING_ACTIVATION",
    )
    Contract.objects.create(
        subscription=sub, digital_pilot=True, tax_ciphertext=cipher().encrypt(data["tax_id"].encode()),
        terms_version=owner.terms_version, privacy_version=owner.privacy_version,
    )
    AuditEvent.objects.create(unit=staff.unit, staff=staff, action="DIGITAL_PILOT_CONTRACTED")
    return sub


def code_digest(code):
    return salted_hmac("commerce.representative", code, algorithm="sha256").hexdigest()


@transaction.atomic
def issue_code(operator, representative_id=None, company_id=None):
    rows = PlatformOperator.objects.select_for_update().filter(
        active=True,
        role=PlatformOperator.Role.REPRESENTATIVE,
        user__is_active=True,
    )
    rep = rows.filter(
        pk=representative_id if representative_id is not None else operator.pk
    ).first()
    if not rep or (operator.role != "ADMIN" and rep.pk != operator.pk):
        raise NotFound()
    if company_id and not Company.objects.filter(pk=company_id, active=True).exists():
        raise NotFound()
    code = secrets.token_urlsafe(18)
    row = RepresentativeCode.objects.create(
        representative=rep,
        digest=code_digest(code),
        expires_at=timezone.now() + timedelta(minutes=15),
        company_id=company_id,
    )
    CommerceEvent.objects.create(operator=operator, kind="CODE_ISSUED", resource=str(row.pk))
    return row, code


def reserve_code(company, reservation, plaintext):
    message = "Código indisponível. Solicite um código válido ao representante."
    row = (
        RepresentativeCode.objects.select_for_update(of=("self",))
        .filter(
            digest=code_digest(plaintext),
            representative__active=True,
            representative__role="REPRESENTATIVE",
            representative__user__is_active=True,
        )
        .first()
    )
    now = timezone.now()
    if row and row.company_id == company.id and row.reservation == reservation:
        if row.state == "RESERVED" and row.reserved_until and row.reserved_until > now:
            return row
    if (
        not row
        or row.state != "AVAILABLE"
        or row.expires_at <= now
        or row.company_id not in (None, company.id)
    ):
        raise ValidationError({"representative_code": message})
    row.company = company
    row.reservation = reservation
    row.state = "RESERVED"
    row.reserved_until = now + timedelta(minutes=config().reservation_minutes)
    row.save(update_fields=["company", "reservation", "state", "reserved_until"])
    CommerceEvent.objects.create(kind="CODE_RESERVED", resource=str(row.pk))
    return row


def expire_codes(now):
    return RepresentativeCode.objects.filter(
        Q(state="AVAILABLE", expires_at__lte=now) | Q(state="RESERVED", reserved_until__lte=now)
    ).update(state="EXPIRED")


def make_quotes(unit, address, quantity):
    current = config()
    expiry = timezone.now() + timedelta(minutes=20)
    destination = request_digest(address)
    return [
        FreightQuote.objects.create(
            unit=unit,
            quantity=quantity,
            expires_at=expiry,
            destination_digest=destination,
            selection=selection,
            plate_cents=current.plate_cents,
        )
        for selection in shipping.quotes(current, address, quantity)
    ]


def shipment_inputs(company, lines, channel, current):
    identifiers = [line["unit"] for line in lines]
    units = {
        unit.pk: unit
        for unit in Unit.objects.filter(pk__in=identifiers, company=company, active=True)
    }
    if len(units) != len(lines):
        raise ValidationError({"units": "Selecione unidades distintas desta empresa."})
    shipments = []
    extra_points = 0
    for line in lines:
        unit = units[line["unit"]]
        quantity = line["quantity"]
        address, quote = {}, {}
        if channel == "SHIPPING":
            address = line.get("address")
            if not address:
                raise ValidationError({"units": "Informe o endereço de cada unidade."})
            selected = FreightQuote.objects.filter(
                pk=line.get("quote"),
                unit=unit,
                quantity=quantity,
                plate_cents=current.plate_cents,
                expires_at__gt=timezone.now(),
                destination_digest=request_digest(address),
            ).first()
            if not selected or any(
                (
                    selected.selection["sender"] != current.sender,
                    selected.selection.get("package_config") != current.package,
                    selected.selection["service"] not in current.services,
                    selected.selection["environment"] != settings.MELHOR_ENVIO_ENVIRONMENT,
                    selected.selection["client_id"] != settings.MELHOR_ENVIO_CLIENT_ID,
                )
            ):
                raise ValidationError(
                    {"units": "Cotação vencida ou alterada. Consulte o frete novamente."}
                )
            quote = selected.selection
        live_tags = Tag.objects.filter(point_id=OuterRef("pk"), revoked_at=None)
        available = ServicePoint.objects.filter(
            ~Exists(live_tags),
            unit=unit,
            type="TABLE",
            active=True,
        ).count()
        extra = max(0, quantity - available)
        extra_points += extra
        shipments.append((unit, quantity, address, quote, extra))
    return shipments, extra_points


@transaction.atomic
def create_order(staff, data, *, additional=False):
    company = Company.objects.select_for_update().get(pk=staff.unit.company_id)
    fingerprint = salted_hmac(
        "commerce.order", request_digest(data), algorithm="sha256"
    ).hexdigest()
    previous = PhysicalOrder.objects.filter(pk=data["key"]).first()
    if previous:
        if (
            previous.contract.subscription.company_id != company.pk
            or previous.request_hash != fingerprint
        ):
            raise Conflict()
        return previous
    current = config()
    subscription = Subscription.objects.select_related("plan").filter(company=company).first()
    contract = Contract.objects.filter(subscription=subscription).first()
    if additional:
        if (
            not subscription
            or not contract
            or subscription.cancel_requested_at
            or subscription.provider_canceled_at
        ):
            raise Conflict("A empresa precisa de um contrato comercial vigente.")
        if subscription.planchangerequest_set.filter(
            resolved_at__isnull=True,
            previous_cents__isnull=False,
        ).exists():
            raise Conflict("Aguarde a conciliação da alteração de plano antes de ampliar o pedido.")
        if contract.digital_pilot:
            if not (commercial_enabled() and subscription.external_id and can_prepare(company.pk)):
                raise Conflict("A compra de plaquinhas exige uma assinatura digital ativa.")
        elif not contract.orders.filter(financial_state__in=CLEARED).exists():
            raise Conflict("Regularize o primeiro pedido antes de comprar mais plaquinhas.")
        plan, blocks = subscription.plan, subscription.extra_table_blocks
    else:
        if subscription:
            raise Conflict("Já existe uma contratação vinculada à empresa.")
        if not commercial_enabled():
            raise PermissionDenied()
        selected_plan = Plan.objects.filter(code=data["plan"], active=True, code__in=PLANS).first()
        if not selected_plan:
            raise ValidationError({"plan": "Plano indisponível."})
        plan = selected_plan
        blocks = data["extra_blocks"]
        if data["method"] == "PIX_OFFER" and not pix_offer_enabled():
            raise ValidationError({"method": "A oferta de Pix Automático está indisponível."})
        if data["method"] == "CARD" and not settings.ASAAS_CARD_TOKENIZATION_ENABLED:
            raise ValidationError(
                {"method": "A autorização para cartão recorrente está indisponível."}
            )
    channel = data["channel"]
    if channel == "SHIPPING" and (not current.plate_cents or not shipping.connected()):
        raise shipping.ShippingUnavailable()
    shipments, extra_points = shipment_inputs(company, data["units"], channel, current)
    usage = usage_for(company.pk)
    if (
        usage["units"] > plan.unit_limit
        or usage["tables"] + extra_points > plan.table_limit + blocks * EXTRA_TABLES
    ):
        raise ValidationError(
            {"plan": "A capacidade contratada não comporta as mesas ou unidades."}
        )
    rep = (
        reserve_code(company, data["key"], data.get("representative_code", ""))
        if channel == "REPRESENTATIVE"
        else None
    )
    if not contract:
        owner = OwnerRegistration.objects.get(company=company, user=staff.user)
        sub = Subscription.objects.create(
            company=company,
            plan=plan,
            monthly_cents=plan.monthly_cents + blocks * EXTRA_CENTS,
            method=data["method"],
            extra_table_blocks=blocks,
            status="PENDING_ACTIVATION",
        )
        contract = Contract.objects.create(
            subscription=sub,
            tax_ciphertext=cipher().encrypt(data["tax_id"].encode()),
            terms_version=owner.terms_version,
            privacy_version=owner.privacy_version,
        )
    freight = sum(row[3].get("cents", 0) for row in shipments)
    plate_count = sum(row[1] for row in shipments)
    order = PhysicalOrder.objects.create(
        id=data["key"],
        contract=contract,
        channel=channel,
        representative_code=rep,
        request_hash=fingerprint,
        plate_cents=current.plate_cents,
        freight_cents=freight,
        total_cents=plate_count * current.plate_cents + freight if current.plate_cents else None,
        payment_method=data.get("payment_method", ""),
    )
    for unit, quantity, address, quote, extra in shipments:
        last_number = (
            ServicePoint.objects.filter(unit=unit, type="TABLE", number__isnull=False)
            .order_by("-number")
            .values_list("number", flat=True)
            .first()
        )
        start = (last_number or 0) + 1
        for number in range(start, start + extra):
            create_point_record(
                unit=unit,
                number=number,
                type="TABLE",
                access_enabled=False,
            )
        for index, box in enumerate(
            quote.get("parcels") or [{"quantity": quantity, "quote": quote}], 1
        ):
            Shipment.objects.create(
                order=order,
                unit=unit,
                parcel=index,
                quantity=box["quantity"],
                address=address,
                quote=box["quote"],
            )
    if rep:
        rep.state = "USED"
        rep.save(update_fields=["state"])
    CommerceEvent.objects.create(
        staff=staff,
        order=order,
        kind="ORDER_CONTRACTED",
        detail={"channel": channel, "plate_cents": order.plate_cents, "freight_cents": freight},
    )
    return order


def prepared_shipment(shipment, *, packaging=False):
    accepted = (Tag.State.PACKED,) if packaging else READY
    return (
        shipment.tags.filter(
            revoked_at__isnull=True,
            state__in=accepted,
            point__active=True,
            point__access_enabled=True,
            point__nfc_enabled=True,
            point__unit_id=shipment.unit_id,
        ).count()
        == shipment.quantity
    )


def can_prepare(company_id):
    if digital_pilot_enabled() and Contract.objects.filter(
        subscription__company_id=company_id, digital_pilot=True,
        subscription__cancel_requested_at__isnull=True,
        subscription__provider_canceled_at__isnull=True, subscription__provider_inactive=False,
        subscription__status__in=["PENDING_ACTIVATION", "TRIAL_ACTIVE", "ACTIVE", "PAST_DUE"],
    ).exists():
        return True
    return (
        PhysicalOrder.objects.filter(
            contract__subscription__company_id=company_id,
            financial_state__in=CLEARED,
            contract__subscription__cancel_requested_at__isnull=True,
            contract__subscription__provider_canceled_at__isnull=True,
        )
        .exclude(contract__subscription__status__in=["SUSPENDED", "CANCELED"])
        .exists()
    )


def unit_active(unit_id):
    disputes = Shipment.objects.filter(
        unit_id=unit_id,
        order_id=OuterRef("shipment__order_id"),
        disputed_at__isnull=False,
    )
    eligible = ~Q(Exists(disputes)) & Q(shipment__order__financial_state__in=CLEARED)
    if digital_pilot_enabled():
        eligible |= Q(source="DIGITAL")
    return UnitActivation.objects.filter(eligible, unit_id=unit_id).exists()


def anchor_first_billing(contract, sub, activated_at):
    if not contract.first_activated_at:
        contract.first_activated_at = activated_at
        contract.first_due = next_month(timezone.localdate(activated_at, ZONE))
        contract.sync_state = "PENDING"
        contract.save(update_fields=["first_activated_at", "first_due", "sync_state"])
        sub.next_due_date = contract.first_due
        sub.save(update_fields=["next_due_date"])


@transaction.atomic
def activate(shipment_id, source, staff=None):
    company_id = Shipment.objects.values_list("unit__company_id", flat=True).get(pk=shipment_id)
    Company.objects.select_for_update().get(pk=company_id)
    shipment = (
        Shipment.objects.select_for_update()
        .select_related(
            "order__contract__subscription",
            "unit",
        )
        .get(pk=shipment_id)
    )
    sub = shipment.order.contract.subscription
    contract = shipment.order.contract
    already = UnitActivation.objects.filter(unit=shipment.unit).first()
    if already and (source != "MANUAL" or shipment.accepted_at):
        return already
    activation_order = (
        Shipment.objects.filter(
            unit=shipment.unit,
            order__contract=contract,
        )
        .order_by("order__created_at", "order_id")
        .values_list("order_id", flat=True)
        .first()
    )
    if (
        shipment.disputed_at
        or not shipment.unit.active
        or shipment.order.financial_state not in CLEARED
        or sub.cancel_requested_at
        or sub.provider_canceled_at
        or sub.status == "SUSPENDED"
        or (sub.method == "CARD" and not contract.card_ciphertext)
        or not prepared_shipment(shipment, packaging=shipment.order.channel == "SHIPPING")
    ):
        raise Conflict("A unidade ainda precisa regularizar pagamento, produção ou autorização.")
    if shipment.order.channel == "REPRESENTATIVE" and not shipment.representative_delivered_at:
        raise Conflict("A entrega pelo representante ainda precisa ser registrada.")
    if source == "CARRIER" and not shipment.delivered_at:
        raise Conflict("A entrega do frete ainda não foi confirmada.")
    if source == "MANUAL" and not shipment.accepted_at:
        shipment.accepted_at = timezone.now()
        shipment.save(update_fields=["accepted_at"])
        CommerceEvent.objects.create(
            order=shipment.order,
            shipment=shipment,
            staff=staff,
            kind="RECEIPT_ACCEPTED",
        )
    if already or shipment.order_id != activation_order:
        return already
    peers = Shipment.objects.filter(unit=shipment.unit, order_id=activation_order).exclude(
        pk=shipment.pk
    )
    if any(
        row.disputed_at
        or not (row.delivered_at or row.accepted_at)
        or not prepared_shipment(row, packaging=True)
        for row in peers
    ):
        return None
    activation = UnitActivation.objects.create(unit=shipment.unit, source=source, shipment=shipment)
    anchor_first_billing(contract, sub, activation.activated_at)
    CommerceEvent.objects.create(
        order=shipment.order,
        shipment=shipment,
        staff=staff,
        kind="UNIT_ACTIVATED",
        detail={"source": source},
    )
    return activation


def revoke_tag(tag, state):
    tag.state = state
    tag.revoked_at = timezone.now()
    tag.save(update_fields=["state", "revoked_at"])
    if tag.point_id:
        DeviceAccess.objects.filter(tag=tag, revoked_at__isnull=True).update(
            revoked_at=tag.revoked_at,
        )
