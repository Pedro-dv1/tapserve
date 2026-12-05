import logging
from datetime import timedelta

from django.conf import settings
from django.core import signing
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from apps.identity.models import AuditEvent
from apps.organizations.models import Company

from . import asaas
from .models import (
    AccountEmail,
    BillingNotification,
    OnboardingProgress,
    OwnerRegistration,
    Payment,
    Subscription,
)
from .reconcile import (
    OPEN,
    PAID,
    attach_card,
    billing_today,
    checkout_payments,
    persist_payment,
    refresh_state,
)
from .webhooks import process_subscription

logger = logging.getLogger("tapserve.billing")
REMINDERS = {-5: "DUE_SOON", -1: "DUE_TOMORROW", 0: "DUE_TODAY", 3: "OVERDUE", 6: "SUSPENSION_SOON"}
MESSAGES = {
    "DUE_SOON": "Sua mensalidade vence em breve.",
    "DUE_TOMORROW": "Sua mensalidade vence amanhã.",
    "DUE_TODAY": "Sua mensalidade vence hoje.",
    "OVERDUE": "Você tem uma mensalidade em atraso.",
    "SUSPENSION_SOON": "A operação poderá ser suspensa se a mensalidade continuar em aberto.",
    "CONFIRMED": "O pagamento da sua mensalidade foi confirmado.",
    "SUSPENDED": "A operação foi suspensa. Confira a situação da mensalidade na área de assinatura.",
}


def send_account_email(identifier):
    with transaction.atomic():
        mail = (
            AccountEmail.objects.select_for_update(skip_locked=True)
            .filter(pk=identifier, sent_at__isnull=True)
            .first()
        )
        if not mail:
            return
        owner = mail.owner
        mail.attempts += 1
        if (owner.verified_at is None) == (mail.kind == "verify"):
            token = signing.dumps(
                [owner.pk, owner.user.get_session_auth_hash()], salt=f"tapserve.owner.{mail.kind}"
            )
            page = "/verificar-email" if mail.kind == "verify" else "/redefinir-senha"
            title = (
                "Confirme seu e-mail no TapServe"
                if mail.kind == "verify"
                else "Redefina sua senha no TapServe"
            )
            link = settings.PUBLIC_APP_ORIGIN + page + "#token=" + token
            mail.sent_at = send_message(
                owner.email, title, f"{title}\n\n{link}\n\nO link expira em 1 hora."
            )
        mail.save(update_fields=["attempts", "sent_at"])


def send_message(email, title, body):
    try:
        count = send_mail(title, body, settings.DEFAULT_FROM_EMAIL, [email])
        if count == 1:
            return timezone.now()
    except (OSError, ValueError):
        pass
    logger.warning("billing_email_delivery_failed")
    return None


def queue_notifications():
    today = billing_today()
    for delta, kind in REMINDERS.items():
        rows = Payment.objects.filter(due_date=today - timedelta(days=delta), status__in=OPEN)
        if kind == "DUE_TOMORROW":
            rows = rows.exclude(subscription__method="CARD")
        for payment in rows.iterator():
            BillingNotification.objects.get_or_create(
                payment=payment,
                kind=kind,
                defaults={"scheduled_for": today},
            )
    for payment in Payment.objects.filter(
        subscription__commercial_contract__isnull=False,
        due_date=today - timedelta(days=1),
        status__in=OPEN,
    ).iterator():
        BillingNotification.objects.get_or_create(
            payment=payment, kind="OVERDUE", defaults={"scheduled_for": today},
        )
    for payment in Payment.objects.filter(
        status__in=PAID,
        confirmed_at__gte=timezone.now() - timedelta(days=14),
    ).iterator():
        BillingNotification.objects.get_or_create(
            payment=payment,
            kind="CONFIRMED",
            defaults={"scheduled_for": today},
        )
    for payment in Payment.objects.filter(
        subscription__status="SUSPENDED",
        status__in=OPEN,
        due_date__lt=today,
    ).iterator():
        BillingNotification.objects.get_or_create(
            payment=payment,
            kind="SUSPENDED",
            defaults={"scheduled_for": today},
        )


def send_billing_email(identifier):
    with transaction.atomic():
        mail = (
            BillingNotification.objects.select_for_update(skip_locked=True)
            .filter(pk=identifier, sent_at__isnull=True)
            .first()
        )
        if not mail:
            return
        payment = mail.payment
        owner = OwnerRegistration.objects.filter(company_id=payment.subscription.company_id).first()
        mail.attempts += 1
        if owner and (
            payment.status in OPEN or mail.kind == "CONFIRMED" and payment.status in PAID
        ):
            message = MESSAGES[mail.kind]
            mail.sent_at = send_message(
                owner.email,
                "Mensalidade TapServe",
                f"{message}\n\n{settings.PUBLIC_APP_ORIGIN}/assinatura/status",
            )
        mail.save(update_fields=["attempts", "sent_at"])


def recover_checkout(attempt):
    if attempt.method == "CARD":
        if not attempt.external_id:
            return
        observed_since = timezone.now()
        payments = checkout_payments(attempt)
        with transaction.atomic():
            for raw in payments:
                sub = attach_card(attempt, raw)
                persist_payment(sub, raw, observed_since=observed_since)
        return
    if attempt.external_id:
        return
    rows = asaas.api("GET", "/subscriptions", externalReference=str(attempt.pk), limit=2)["data"]
    if len(rows) == 1 and rows[0].get("externalReference") == str(attempt.pk):
        process_subscription("SUBSCRIPTION_CREATED", rows[0])


def cancel_provider(sub):
    external_id = asaas.resource(sub.external_id)
    try:
        result = asaas.api("DELETE", f"/subscriptions/{external_id}")
        if result.get("deleted") is not True:
            raise asaas.AsaasUnavailable()
    except asaas.AsaasRejected as error:
        if error.provider_status != 404:
            raise
    with transaction.atomic():
        Company.objects.select_for_update().get(pk=sub.company_id)
        sub.refresh_from_db()
        sub.provider_canceled_at = sub.provider_canceled_at or timezone.now()
        sub.save(update_fields=["provider_canceled_at"])
        sub.payments.filter(status__in=OPEN).update(status="DELETED")
        unit_id = (
            OnboardingProgress.objects.filter(company_id=sub.company_id)
            .values_list("unit_id", flat=True)
            .first()
        )
        if unit_id:
            AuditEvent.objects.create(
                unit_id=unit_id, action="BILLING_CANCEL_CONFIRMED", resource_id=str(sub.pk)
            )
        refresh_state(sub)


def expire_canceled_periods():
    for sub in Subscription.objects.filter(
        status="CANCEL_SCHEDULED",
        provider_canceled_at__isnull=False,
        paid_until__lte=billing_today(),
    ):
        with transaction.atomic():
            Company.objects.select_for_update().get(pk=sub.company_id)
            sub.refresh_from_db()
            refresh_state(sub)
