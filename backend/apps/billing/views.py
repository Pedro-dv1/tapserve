import base64
import logging
import uuid
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.exceptions import NotFound, PermissionDenied, Throttled, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.access.models import ServicePoint
from apps.catalog.models import Product
from apps.identity.mfa import session_verified
from apps.identity.models import AuditEvent, PlatformAuditEvent
from apps.identity.permissions import IsAuthenticatedStaff
from apps.identity.platform import PlatformView
from apps.identity.provisioning import assign_responsible
from apps.identity.serializers import StrictSerializer
from apps.identity.services import rate_limit
from apps.organizations.models import Company, Unit
from common.api import CookieMutationAPIView
from common.idempotency import Conflict
from common.registration_mode import activation_code_mode

from . import asaas, jobs
from .accounts import STATES, onboarding_data, validated
from .checkout import (
    MAX_EXTRA_BLOCKS,
    RETRYABLE,
    checkout_available,
    create_checkout,
    pix_offer_enabled,
    plan_price,
)
from .entitlements import (
    EXTRA_CENTS,
    EXTRA_TABLES,
    grace_days,
    require_capacity,
    subscription_allows_access,
    usage_for,
)
from .models import (
    BillingNotification,
    OnboardingProgress,
    OwnerRegistration,
    Payment,
    Plan,
    PlanChangeRequest,
    Subscription,
    WebhookEvent,
)
from .reconcile import (
    PIX_PAYABLE,
    ZONE,
    billing_today,
    claim_reconciliation,
    reconcile_subscription,
)

logger = logging.getLogger("tapserve.billing")


class BillingOwnerView(CookieMutationAPIView):
    permission_classes = [IsAuthenticatedStaff]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        self.staff = request.auth.staff
        if (
            not request.auth.strong
            or self.staff.role.name != "OWNER"
            or not session_verified(request.session, request.user, staff=self.staff)
        ):
            raise PermissionDenied()
        self.company_id = self.staff.unit.company_id


def plan_data(plan):
    return {
        "code": plan.pk,
        "name": plan.name,
        "monthly_cents": plan.monthly_cents,
        "unit_limit": plan.unit_limit,
        "table_limit": plan.table_limit,
        "internal": plan.internal_test,
        "featured": plan.pk == "COMMERCIAL",
    }


def checkout_data(attempt):
    if not attempt:
        return None
    return {
        "status": attempt.status,
        "label": attempt.get_status_display(),
        "retryable": attempt.status in RETRYABLE,
        "expires_at": attempt.expires_at,
        "url": asaas.hosted_checkout(attempt.external_id)
        if (
            attempt.status == "OPEN"
            and attempt.method == "CARD"
            and attempt.external_id
            and attempt.expires_at
            and attempt.expires_at > timezone.now()
        )
        else None,
    }


def subscription_data(sub):
    if not sub:
        return None
    authorization = sub.authorizations.order_by("-event_time", "-updated_at").first()
    contract = getattr(sub, "commercial_contract", None)
    return {
        "plan": plan_data(sub.plan),
        "method": sub.method,
        "method_label": sub.get_method_display(),
        "status": sub.status,
        "label": sub.get_status_display(),
        "next_due_date": sub.next_due_date,
        "paid_until": sub.paid_until,
        "monthly_cents": sub.monthly_cents,
        "extra_blocks": sub.extra_table_blocks,
        "table_limit": sub.plan.table_limit + sub.extra_table_blocks * EXTRA_TABLES,
        "authorization": authorization.status if authorization else None,
        "commercial": contract is not None,
        "digital_pilot": bool(contract and contract.digital_pilot),
        "can_cancel": bool(
            (sub.external_id or hasattr(sub, "commercial_contract"))
            and not sub.cancel_requested_at and not sub.provider_canceled_at
        ),
        "checkout": checkout_data(sub.checkouts.order_by("-created_at").first()),
    }


def payment_data(payment):
    return {
        "id": payment.pk,
        "cents": payment.cents,
        "status": payment.status,
        "due_date": payment.due_date,
        "confirmed_at": payment.confirmed_at,
        "method": payment.subscription.get_method_display(),
        "invoice_url": payment.invoice_url,
        "receipt_url": payment.receipt_url,
        "instruction_status": payment.instruction_status,
        "pix": payment.subscription.method != "CARD"
        and not payment.subscription.provider_canceled_at
        and payment.status in PIX_PAYABLE,
    }


def checklist(progress, *, digital=False):
    available_products = Product.objects.filter(
        unit=progress.unit,
        active=True,
        available=True,
        production_sector__active=True,
        category__active=True,
        category__menu__active=True,
    )
    points = ServicePoint.objects.filter(unit=progress.unit, active=True, block_new_devices=False)
    if activation_code_mode():
        points = points.filter(access_enabled=True).filter(Q(nfc_enabled=True) | Q(qr_enabled=True))
    if digital:
        points = points.filter(qr_enabled=True, access_enabled=True)
    table_points = points.filter(
        type="TABLE",
        access_enabled=True,
        menu_id__in=available_products.values("category__menu_id"),
    ).filter(Q(nfc_enabled=True) | Q(qr_enabled=True))
    counter_points = points.filter(
        type="COUNTER",
        menu_id__in=available_products.values("category__menu_id"),
    )
    return {
        "branding": bool(progress.unit.logo_key),
        "catalog": available_products.exists(),
        "tables": progress.mode == "COUNTER" or table_points.exists(),
        "counter": progress.mode == "TABLE" or counter_points.exists(),
        "staff": progress.unit.staff.filter(active=True).exclude(role__name="OWNER").exists(),
        "production": available_products.filter(production_sector__active=True).exists(),
    }


class PlansView(BillingOwnerView):
    def get(self, request):
        from apps.commerce.services import PLANS, digital_pilot_enabled

        plans = Plan.objects.filter(active=True)
        authorized = (
            asaas.configured()
            and settings.ASAAS_ENVIRONMENT == "sandbox"
            and OwnerRegistration.objects.filter(
                company_id=self.company_id,
                user=request.user,
                internal_test=True,
            ).exists()
        )
        if not authorized:
            plans = plans.filter(internal_test=False)
        legacy = Subscription.objects.filter(company_id=self.company_id, checkouts__isnull=False).exists()
        digital = digital_pilot_enabled() and not legacy
        physical = settings.TAPSERVE_PHYSICAL_CHECKOUT_ENABLED and not legacy
        commercial_contract = Subscription.objects.filter(
            company_id=self.company_id, commercial_contract__isnull=False,
        ).exists()
        if physical or digital or commercial_contract:
            plans = plans.filter(Q(code__in=PLANS) | Q(internal_test=True))
        elif settings.ASAAS_ENVIRONMENT == "production" and not legacy:
            plans = plans.none()
        else:
            plans = plans.exclude(code__in=PLANS)
        return Response(
            {
                "plans": [
                    {
                        **plan_data(plan),
                        "card_cents": plan_price(plan, "CARD"),
                        "pix_cents": plan_price(plan, "PIX"),
                    }
                    for plan in plans.order_by("monthly_cents")
                ],
                "pix_offer": pix_offer_enabled(),
                "extra_cents": EXTRA_CENTS,
                "extra_tables": EXTRA_TABLES,
                "max_extra_blocks": MAX_EXTRA_BLOCKS,
                "checkout_available": checkout_available() and (legacy or settings.ASAAS_ENVIRONMENT == "sandbox"),
                "grace_days": grace_days(),
                "sandbox": settings.ASAAS_ENVIRONMENT == "sandbox",
                "physical_checkout": physical,
                "digital_pilot": digital,
            }
        )


class CheckoutInput(StrictSerializer):
    plan = serializers.CharField(
        max_length=20,
        error_messages={
            "required": "Selecione um plano para continuar.",
            "blank": "Selecione um plano para continuar.",
        },
    )
    method = serializers.ChoiceField(choices=Subscription.Method.choices)
    extra_blocks = serializers.IntegerField(min_value=0, max_value=MAX_EXTRA_BLOCKS, default=0)
    digital = serializers.BooleanField(default=False)
    accepted = serializers.BooleanField(default=False)
    tax_id = serializers.RegexField(
        r"^(?:[0-9]{11}|[0-9]{14})$",
        required=False,
        write_only=True,
        error_messages={"invalid": "Digite um CPF ou CNPJ válido."},
    )


class CheckoutsView(BillingOwnerView):
    def post(self, request):
        rate_limit("billing-checkout:" + str(self.company_id), 8)
        data = validated(CheckoutInput, request)
        if data["digital"]:
            from apps.commerce.services import enroll_digital_pilot

            return Response(subscription_data(enroll_digital_pilot(self.staff, data)), status=201)
        return Response(
            checkout_data(create_checkout(self.staff, data)),
            status=201,
        )


class SubscriptionView(BillingOwnerView):
    def post(self, request):
        validated(StrictSerializer, request)
        sub = Subscription.objects.filter(company_id=self.company_id).first()
        if not sub:
            raise NotFound()
        if not asaas.configured():
            raise asaas.AsaasUnavailable()
        try:
            with claim_reconciliation(sub, timedelta(seconds=30)) as claimed:
                if not claimed:
                    raise Throttled(wait=30, detail="Aguarde antes de consultar o Asaas novamente.")
                sub.refresh_from_db()
                if not sub.external_id:
                    attempt = sub.checkouts.filter(status__in=["OPEN", "REVIEW", "PAID"]).first()
                    if attempt:
                        jobs.recover_checkout(attempt)
                        sub.refresh_from_db()
                    if sub.method == "CARD":
                        return self.get(request)
                if sub.external_id:
                    reconcile_subscription(sub)
        except (
            asaas.AsaasRejected,
            asaas.AsaasUnavailable,
            ValueError,
            KeyError,
            TypeError,
        ) as error:
            logger.warning(
                "billing_owner_reconciliation_failed",
                extra={
                    "request_id": request.META.get("tapserve.request_id", ""),
                    "error_type": type(error).__name__,
                },
            )
            raise asaas.AsaasUnavailable() from None
        return self.get(request)

    def get(self, request):
        sub = Subscription.objects.filter(company_id=self.company_id).select_related("plan").first()
        subscription = subscription_data(sub)
        pix_payment = None
        if sub and sub.method != "CARD" and not sub.provider_canceled_at:
            payable = sub.payments.filter(status__in=PIX_PAYABLE)
            if sub.status != "PENDING_PAYMENT":
                payable = payable.filter(due_date__lte=billing_today())
            pix_payment = payable.order_by("due_date", "pk").first()
        progress = (
            OnboardingProgress.objects.filter(company_id=self.company_id)
            .select_related("company", "unit")
            .first()
        )
        notice = (
            BillingNotification.objects.filter(
                payment__subscription__company_id=self.company_id,
            )
            .order_by("-scheduled_for", "-pk")
            .first()
        )
        return Response(
            {
                "subscription": subscription,
                "pix_payment": payment_data(pix_payment) if pix_payment else None,
                "financial_access": subscription_allows_access(sub) if sub else progress is None,
                "usage": usage_for(self.company_id),
                "onboarding": {
                    **onboarding_data(progress),
                    "checklist": checklist(progress, digital=bool(subscription and subscription["digital_pilot"])),
                }
                if progress
                else None,
                "notice": notice.kind if notice else None,
            }
        )


class OnboardingUpdateInput(StrictSerializer):
    name = serializers.CharField(max_length=120)
    unit_name = serializers.CharField(max_length=120)
    city = serializers.CharField(max_length=100)
    state = serializers.ChoiceField(choices=STATES)


class OnboardingStatusView(BillingOwnerView):
    def data(self, progress):
        from apps.commerce.models import Contract

        digital = not activation_code_mode() and Contract.objects.filter(
            subscription__company_id=self.company_id, digital_pilot=True,
        ).exists()
        return {**onboarding_data(progress), "checklist": checklist(progress, digital=digital)}

    def progress(self):
        progress = (
            OnboardingProgress.objects.select_related("company", "unit")
            .filter(company_id=self.company_id)
            .first()
        )
        if progress is None:
            raise NotFound()
        return progress

    def get(self, request):
        progress = self.progress()
        return Response(self.data(progress))

    def patch(self, request):
        data = validated(OnboardingUpdateInput, request)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            progress = self.progress()
            progress.company.name, progress.unit.name = data["name"], data["unit_name"]
            progress.company.save(update_fields=["name"])
            progress.unit.save(update_fields=["name"])
            progress.city, progress.state = data["city"], data["state"]
            progress.save(update_fields=["city", "state"])
            AuditEvent.objects.create(
                unit=self.staff.unit, staff=self.staff, action="ONBOARDING_COMPANY_UPDATED"
            )
        return Response(self.data(progress))


class OnboardingCompleteView(OnboardingStatusView):
    def post(self, request):
        from apps.commerce.models import UnitActivation
        from apps.commerce.services import anchor_first_billing

        validated(StrictSerializer, request)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            progress = self.progress()
            by_code = activation_code_mode()
            sub = None if by_code else Subscription.objects.filter(company_id=self.company_id).first()
            if not by_code and (not sub or not subscription_allows_access(sub)):
                raise PermissionDenied("Regularize a contratação para publicar o estabelecimento.")
            if progress.unit_id != self.staff.unit_id or not progress.unit.active:
                raise PermissionDenied("Abra a primeira unidade para publicar o estabelecimento.")
            contract = getattr(sub, "commercial_contract", None)
            digital = bool(contract and contract.digital_pilot)
            checks = checklist(progress, digital=digital)
            if progress.completed_at:
                return Response({**onboarding_data(progress), "checklist": checks})
            if sub:
                usage = usage_for(self.company_id)
                if (usage["units"] > sub.plan.unit_limit
                        or usage["tables"] > sub.plan.table_limit + sub.extra_table_blocks * EXTRA_TABLES):
                    raise ValidationError("A unidade ou as mesas excedem os limites contratados.")
            if not all(checks[name] for name in ("catalog", "tables", "counter")):
                raise ValidationError(
                    "Configure um cardápio disponível e os pontos da sua modalidade."
                )
            if contract and contract.digital_pilot:
                if not checkout_available():
                    raise asaas.AsaasUnavailable()
                activation = UnitActivation.objects.create(unit=progress.unit, source="DIGITAL")
                anchor_first_billing(contract, sub, activation.activated_at)
            progress.completed_at = timezone.now()
            progress.save(update_fields=["completed_at"])
            AuditEvent.objects.create(
                unit=self.staff.unit, staff=self.staff, action="ONBOARDING_COMPLETED"
            )
        return Response({**onboarding_data(progress), "checklist": checks})


class PaymentsView(BillingOwnerView):
    def get(self, request, identifier=None):
        payments = Payment.objects.select_related("subscription").filter(
            subscription__company_id=self.company_id
        )
        if identifier is not None:
            payment = payments.filter(pk=identifier).first()
            if not payment:
                raise NotFound()
            return Response(payment_data(payment))
        pager = PageNumberPagination()
        rows = pager.paginate_queryset(payments.order_by("-due_date", "-pk"), request)
        return pager.get_paginated_response([payment_data(row) for row in (rows or [])])


class PaymentPixView(BillingOwnerView):
    def get(self, request, identifier):
        payable = Payment.objects.exclude(subscription__method="CARD").filter(
            pk=identifier,
            subscription__company_id=self.company_id,
            subscription__provider_canceled_at__isnull=True,
            status__in=PIX_PAYABLE,
        ).filter(
            Q(subscription__commercial_contract__isnull=True) | Q(due_date__lte=billing_today()),
        )
        payment = payable.first()
        if not payment:
            raise NotFound()
        rate_limit("billing-pix:" + str(self.company_id), 20)
        try:
            data = asaas.api("GET", f"/payments/{asaas.resource(payment.external_id)}/pixQrCode")
            image, payload = data.get("encodedImage"), data.get("payload")
            if (
                not isinstance(image, str)
                or not 0 < len(image) <= 524_288
                or not base64.b64decode(image, validate=True).startswith(b"\x89PNG\r\n\x1a\n")
                or not isinstance(payload, str)
                or not 0 < len(payload) <= 2048
                or not payload.strip()
            ):
                raise ValueError("invalid_pix_data")
            raw_expiration = data.get("expirationDate")
            expiration = None
            if raw_expiration is not None:
                expiration = parse_datetime(raw_expiration)
                if expiration is None:
                    raise ValueError("invalid_pix_expiration")
                if timezone.is_naive(expiration):
                    expiration = timezone.make_aware(expiration, ZONE)
        except (asaas.AsaasRejected, TypeError, ValueError):
            raise asaas.AsaasUnavailable() from None
        if not payable.exists():
            raise NotFound()
        return Response({"encodedImage": image, "payload": payload, "expirationDate": expiration})


class ReasonInput(StrictSerializer):
    reason = serializers.CharField(max_length=300)


class CancelView(BillingOwnerView):
    def post(self, request):
        data = validated(ReasonInput, request)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            sub = Subscription.objects.filter(company_id=self.company_id).first()
            if not sub or (not sub.external_id and not hasattr(sub, "commercial_contract")):
                raise Conflict("Não há uma assinatura vinculada para cancelar.")
            if not sub.cancel_requested_at and not sub.provider_canceled_at:
                sub.cancel_requested_at = timezone.now()
                sub.save(update_fields=["cancel_requested_at"])
                contract = getattr(sub, "commercial_contract", None)
                if contract and not sub.external_id and contract.sync_state != "REVIEW":
                    sub.provider_canceled_at = sub.cancel_requested_at
                    sub.status = "CANCELED"
                    sub.save(update_fields=["provider_canceled_at", "status"])
                    contract.sync_state = "CANCELED"
                    contract.save(update_fields=["sync_state"])
                AuditEvent.objects.create(
                    unit=self.staff.unit,
                    staff=self.staff,
                    action="BILLING_CANCEL_REQUESTED",
                    resource_id=str(sub.pk),
                    reason=data["reason"],
                )
        return Response(status=202)


class UnitCreateInput(StrictSerializer):
    name = serializers.CharField(max_length=120)


class UnitsView(BillingOwnerView):
    def post(self, request):
        data = validated(UnitCreateInput, request)
        with transaction.atomic():
            company = Company.objects.select_for_update().get(pk=self.company_id)
            if not activation_code_mode() and not OnboardingProgress.objects.filter(company=company).exists():
                raise PermissionDenied()
            require_capacity(company.pk, "units")
            slug = (slugify(data["name"])[:50] or "unidade") + "-" + uuid.uuid4().hex[:12]
            unit = Unit.objects.create(company=company, slug=slug, name=data["name"])
            assign_responsible(
                unit,
                user=request.user,
                name=self.staff.name,
                login_code=self.staff.login_code,
                pin_hash=self.staff.pin_hash,
            )
        return Response({"id": str(unit.pk), "name": unit.name}, status=201)


class PlanChangeInput(ReasonInput):
    plan = serializers.CharField(max_length=20)
    extra_blocks = serializers.IntegerField(min_value=0, max_value=MAX_EXTRA_BLOCKS, required=False)


class PlanChangeView(BillingOwnerView):
    def post(self, request):
        data = validated(PlanChangeInput, request)
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=self.company_id)
            sub = (
                Subscription.objects.filter(company_id=self.company_id)
                .select_related("plan")
                .first()
            )
            target = Plan.objects.filter(
                code=data["plan"], active=True, internal_test=False
            ).first()
            from apps.commerce.services import PLANS

            commercial = sub and hasattr(sub, "commercial_contract")
            blocks = data.get("extra_blocks", sub.extra_table_blocks if sub else 0)
            if (
                not sub
                or not subscription_allows_access(sub)
                or sub.plan.internal_test
                or sub.cancel_requested_at
                or not target
                or (target == sub.plan and blocks == sub.extra_table_blocks)
                or (commercial and target.pk not in PLANS)
                or (not commercial and (target.pk in PLANS or blocks != sub.extra_table_blocks))
            ):
                raise ValidationError("Selecione outro plano comercial para uma assinatura ativa.")
            usage = usage_for(self.company_id)
            if (
                usage["units"] > target.unit_limit
                or usage["tables"] > target.table_limit + blocks * EXTRA_TABLES
            ):
                raise ValidationError({"plan": "O novo plano não comporta a capacidade em uso."})
            terms = {
                "requested_blocks": blocks,
                "requested_cents": target.monthly_cents + blocks * EXTRA_CENTS,
            } if commercial else {}
            change, created = PlanChangeRequest.objects.get_or_create(
                subscription=sub,
                resolved_at=None,
                defaults={"target": target, "actor": self.staff, "reason": data["reason"], **terms},
            )
            if not created and (change.target != target or commercial and change.requested_blocks != blocks):
                raise Conflict("Já existe uma alteração de plano em análise.")
            if created:
                AuditEvent.objects.create(
                    unit=self.staff.unit,
                    staff=self.staff,
                    action="BILLING_PLAN_CHANGE_REQUESTED",
                    resource_id=str(change.pk),
                    reason=data["reason"],
                    details={"plan": target.pk},
                )
        return Response(status=202)


class PlatformPlanChangeView(PlatformView):
    def post(self, request, identifier):
        data = validated(ReasonInput, request)
        with transaction.atomic():
            row = PlanChangeRequest.objects.select_for_update().filter(pk=identifier).first()
            if not row:
                raise NotFound()
            if row.previous_cents is not None and row.resolved_at is None:
                raise Conflict("O valor no Asaas precisa ser conciliado antes de encerrar a solicitação.")
            if not row.resolved_at:
                row.resolution, row.resolved_at = data["reason"], timezone.now()
                row.save(update_fields=["resolution", "resolved_at"])
                PlatformAuditEvent.objects.create(
                    operator=request.auth,
                    action="BILLING_PLAN_CHANGE_CLOSED",
                    resource_id=str(row.pk),
                    reason=data["reason"],
                )
        return Response(status=204)


class PlatformPlanApplyView(PlatformView):
    def post(self, request, identifier):
        from apps.commerce.payments import apply_plan_change

        data = validated(ReasonInput, request)
        rate_limit("billing-plan-apply:" + str(request.auth.pk), 10)
        apply_plan_change(identifier, request.auth, data["reason"])
        return Response(status=204)


class PlatformBillingView(PlatformView):
    def get(self, request, section):
        pager = PageNumberPagination()
        if section == "companies":
            companies = Company.objects.select_related(
                "ownerregistration",
                "onboardingprogress",
                "subscription__plan",
            ).order_by("name", "id")
            company_rows = pager.paginate_queryset(companies, request)
            return pager.get_paginated_response(
                [
                    {
                        "id": str(row.pk),
                        "name": row.name,
                        "usage": usage_for(row.pk),
                        "owner": owner.email
                        if (owner := getattr(row, "ownerregistration", None))
                        else None,
                        "internal": owner.internal_test if owner else False,
                        "onboarding": (
                            progress.completed_at
                            if (progress := getattr(row, "onboardingprogress", None))
                            else None
                        ),
                        "subscription": subscription_data(getattr(row, "subscription", None)),
                    }
                    for row in (company_rows or [])
                ]
            )
        if section in {"subscriptions", "test"}:
            subs = Subscription.objects.select_related("plan", "company").order_by("-created_at")
            if section == "test":
                subs = subs.filter(plan__internal_test=True)
            if status := request.query_params.get("status"):
                subs = subs.filter(status=status)
            subscription_rows = pager.paginate_queryset(subs, request)
            return pager.get_paginated_response(
                [
                    {
                        **subscription_data(row),
                        "company": row.company.name,
                        "external_id": row.external_id,
                    }
                    for row in (subscription_rows or [])
                ]
            )
        if section == "payments":
            payment_rows = pager.paginate_queryset(
                Payment.objects.select_related("subscription__company").order_by(
                    "-due_date", "-pk"
                ),
                request,
            )
            return pager.get_paginated_response(
                [
                    {
                        **payment_data(row),
                        "company": row.subscription.company.name,
                        "external_id": row.external_id,
                    }
                    for row in (payment_rows or [])
                ]
            )
        if section == "webhooks":
            events = WebhookEvent.objects.order_by("-received_at")
            if request.query_params.get("pending") == "1":
                events = events.filter(processed_at__isnull=True)
            event_rows = pager.paginate_queryset(events, request)
            return pager.get_paginated_response(list(row_data(event_rows or [])))
        if section == "changes":
            change_rows = pager.paginate_queryset(
                PlanChangeRequest.objects.select_related(
                    "subscription__company", "target"
                ).order_by("-created_at"),
                request,
            )
            return pager.get_paginated_response(
                [
                    {
                        "id": row.pk,
                        "company": row.subscription.company.name,
                        "plan": plan_data(row.target),
                        "reason": row.reason,
                        "label": "Encerrada" if row.resolved_at else "Em análise",
                        "resolution": row.resolution,
                        "processed_at": row.resolved_at,
                        "requested_cents": row.requested_cents,
                        "requested_blocks": row.requested_blocks,
                        "effective_due": row.effective_due,
                        "applying": row.previous_cents is not None and row.resolved_at is None,
                    }
                    for row in (change_rows or [])
                ]
            )
        if section == "audit":
            audit_rows = pager.paginate_queryset(
                PlatformAuditEvent.objects.order_by("-created_at"),
                request,
            )
            return pager.get_paginated_response(
                [
                    {
                        "operator_id": row.operator_id,
                        "action": row.action,
                        "resource_id": row.resource_id,
                        "reason": row.reason,
                        "created_at": row.created_at,
                    }
                    for row in (audit_rows or [])
                ]
            )
        raise NotFound()


def row_data(events):
    for row in events:
        yield {
            "id": row.pk,
            "external_id": row.external_id,
            "event": row.event_type,
            "resource": row.resource_id,
            "attempts": row.attempts,
            "error": row.error,
            "processed_at": row.processed_at,
            "received_at": row.received_at,
            "retry_at": row.retry_at,
        }


class PlatformReplayView(PlatformView):
    def post(self, request, identifier):
        data = validated(ReasonInput, request)
        with transaction.atomic():
            event = WebhookEvent.objects.select_for_update().filter(pk=identifier).first()
            if not event:
                raise NotFound()
            event.processed_at = None
            event.retry_at = timezone.now()
            event.save(update_fields=["processed_at", "retry_at"])
            PlatformAuditEvent.objects.create(
                operator=request.auth,
                action="BILLING_WEBHOOK_REQUEUED",
                resource_id=str(event.pk),
                reason=data["reason"],
            )
        return Response(status=202)


class PlatformTestView(PlatformView):
    def post(self, request, identifier):
        data = validated(ReasonInput, request)
        if not asaas.configured():
            raise PermissionDenied()
        with transaction.atomic():
            company = Company.objects.select_for_update().filter(pk=identifier).first()
            if not company:
                raise NotFound()
            owner = OwnerRegistration.objects.filter(company=company).first()
            if not owner:
                raise NotFound()
            if Subscription.objects.filter(company=company).exists():
                raise Conflict("Autorize a homologação antes da primeira contratação.")
            if not owner.internal_test:
                owner.internal_test = True
                owner.save(update_fields=["internal_test"])
                PlatformAuditEvent.objects.create(
                    operator=request.auth,
                    action="BILLING_INTERNAL_TEST_GRANTED",
                    resource_id=str(company.pk),
                    reason=data["reason"],
                )
        return Response(status=204)
