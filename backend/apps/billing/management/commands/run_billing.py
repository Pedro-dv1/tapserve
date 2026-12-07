import logging
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import connection
from django.db.models import F, Q
from django.utils import timezone

from apps.billing import asaas, jobs
from apps.billing.models import (
    AccountEmail,
    BillingNotification,
    CheckoutSession,
    Subscription,
    WebhookEvent,
)
from apps.billing.reconcile import claim_reconciliation, reconcile_subscription
from apps.billing.webhooks import process_event
from common.registration_mode import activation_code_mode

logger = logging.getLogger("tapserve.billing")
LOCK_ID = 69368228630


class Command(BaseCommand):
    help = "Process TapServe billing inbox, provider reconciliation and transactional mail."

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(%s)", [LOCK_ID])
            acquired = cursor.fetchone()[0]
        if not acquired:
            return
        try:
            self.run()
            logger.info("billing_run_completed")
        finally:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_unlock(%s)", [LOCK_ID])

    def run(self):
        now = timezone.now()
        if not activation_code_mode():
            self.run_commerce(now)
        account_ids = (
            AccountEmail.objects.filter(
                sent_at__isnull=True,
                attempts__lt=8,
                created_at__gte=now - timedelta(hours=1),
            )
            .order_by("attempts", "pk")
            .values_list("pk", flat=True)[:30]
        )
        for identifier in list(account_ids):
            jobs.send_account_email(identifier)

    def run_commerce(self, now):
        from apps.commerce import jobs as commerce_jobs

        events = (
            WebhookEvent.objects.filter(
                processed_at__isnull=True,
                retry_at__lte=now,
            )
            .order_by("retry_at", "pk")
            .values_list("pk", flat=True)[:100]
        )
        for identifier in list(events):
            process_event(identifier)
        if asaas.configured():
            attempts = CheckoutSession.objects.filter(
                subscription__external_id__isnull=True,
                status__in=["OPEN", "REVIEW", "PAID", "CREATING"],
                created_at__gte=now - timedelta(days=2),
            ).order_by("-created_at")[:15]
            for attempt in attempts:
                self.provider_job(jobs.recover_checkout, attempt)
            for sub in (
                Subscription.objects.filter(
                    cancel_requested_at__isnull=False,
                    provider_canceled_at__isnull=True,
                )
                .exclude(external_id=None)
                .order_by("cancel_requested_at")[:20]
            ):
                self.provider_job(jobs.cancel_provider, sub)
            cutoff = now - timedelta(minutes=30)
            subscriptions = (
                Subscription.objects.exclude(external_id=None)
                .filter(
                    provider_canceled_at__isnull=True,
                )
                .filter(
                    Q(last_polled_at__isnull=True) | Q(last_polled_at__lte=cutoff),
                )
                .order_by(F("last_polled_at").asc(nulls_first=True), "pk")[:30]
            )
            for sub in subscriptions:
                with claim_reconciliation(sub, timedelta(minutes=30)) as claimed:
                    if claimed:
                        self.provider_job(reconcile_subscription, sub)
        jobs.expire_canceled_periods()
        jobs.queue_notifications()
        bill_ids = (
            BillingNotification.objects.filter(
                sent_at__isnull=True,
                attempts__lt=8,
            )
            .order_by("attempts", "pk")
            .values_list("pk", flat=True)[:30]
        )
        for identifier in list(bill_ids):
            jobs.send_billing_email(identifier)
        commerce_jobs.run()

    def provider_job(self, handler, subscription):
        try:
            handler(subscription)
        except (
            asaas.AsaasUnavailable,
            asaas.AsaasRejected,
            ValueError,
            KeyError,
            TypeError,
        ) as error:
            logger.warning(
                "billing_provider_job_failed", extra={"error_type": type(error).__name__}
            )
