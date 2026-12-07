import uuid

from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class OwnerRegistration(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    email = models.EmailField()
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=16)
    verified_at = models.DateTimeField(null=True)
    terms_version = models.CharField(max_length=40)
    privacy_version = models.CharField(max_length=40)
    accepted_at = models.DateTimeField(auto_now_add=True)
    company = models.OneToOneField("organizations.Company", null=True, on_delete=models.PROTECT)
    internal_test = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="owner_email_unique")]


class ActivationCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    digest = models.CharField(max_length=64, unique=True)
    suffix = models.CharField(max_length=4)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True)
    used_at = models.DateTimeField(null=True)
    revoked_at = models.DateTimeField(null=True)
    company = models.OneToOneField("organizations.Company", null=True, on_delete=models.PROTECT)
    used_by = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT,
        related_name="redeemed_activation_code",
    )
    created_by = models.ForeignKey("identity.PlatformOperator", on_delete=models.PROTECT)
    notes = models.CharField(max_length=300, blank=True, default="")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(used_at__isnull=True, company__isnull=True, used_by__isnull=True)
                    | models.Q(used_at__isnull=False, company__isnull=False, used_by__isnull=False,
                               revoked_at__isnull=True)
                ),
                name="activation_code_consistent_use",
            ),
        ]


class GoogleIdentity(models.Model):
    owner = models.OneToOneField(OwnerRegistration, on_delete=models.PROTECT)
    subject = models.CharField(max_length=255, unique=True)
    linked_at = models.DateTimeField(auto_now_add=True)
    provider_email = models.EmailField(blank=True)
    last_authenticated_at = models.DateTimeField(null=True)


class GoogleCredentialChallenge(models.Model):
    nonce_digest = models.CharField(max_length=64, primary_key=True)
    session_digest = models.CharField(max_length=64)
    intent = models.CharField(max_length=6)
    owner = models.ForeignKey(OwnerRegistration, null=True, on_delete=models.CASCADE)
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True)


class AccountEmail(models.Model):
    owner = models.ForeignKey(OwnerRegistration, on_delete=models.PROTECT)
    kind = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True)
    attempts = models.PositiveIntegerField(default=0)


class OnboardingProgress(models.Model):
    class Mode(models.TextChoices):
        TABLE = "TABLE", "Mesas"
        COUNTER = "COUNTER", "Balcão"
        BOTH = "BOTH", "Mesas e balcão"

    company = models.OneToOneField("organizations.Company", on_delete=models.PROTECT)
    unit = models.OneToOneField("organizations.Unit", on_delete=models.PROTECT)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)
    mode = models.CharField(max_length=8, choices=Mode.choices)
    initial_tables = models.PositiveSmallIntegerField()
    completed_at = models.DateTimeField(null=True)


class Plan(models.Model):
    code = models.CharField(max_length=20, primary_key=True)
    name = models.CharField(max_length=40)
    monthly_cents = models.PositiveIntegerField()
    unit_limit = models.PositiveSmallIntegerField()
    table_limit = models.PositiveSmallIntegerField()
    active = models.BooleanField(default=True)
    internal_test = models.BooleanField(default=False)


class BillingCustomer(models.Model):
    company = models.OneToOneField("organizations.Company", on_delete=models.PROTECT)
    external_id = models.CharField(max_length=100, unique=True)


class Subscription(models.Model):
    class Method(models.TextChoices):
        CARD = "CARD", "Cartão de crédito"
        PIX = "PIX", "Pix manual"
        PIX_OFFER = "PIX_OFFER", "Pix com oferta de autorização"

    class Status(models.TextChoices):
        PENDING_ACTIVATION = "PENDING_ACTIVATION", "Aguardando ativação"
        TRIAL_ACTIVE = "TRIAL_ACTIVE", "Primeiro ciclo em andamento"
        PENDING_PAYMENT = "PENDING_PAYMENT", "Aguardando pagamento"
        ACTIVE = "ACTIVE", "Ativa"
        PAST_DUE = "PAST_DUE", "Em atraso"
        SUSPENDED = "SUSPENDED", "Suspensa"
        CANCEL_SCHEDULED = "CANCEL_SCHEDULED", "Cancelamento programado"
        CANCELED = "CANCELED", "Cancelada"

    company = models.OneToOneField("organizations.Company", on_delete=models.PROTECT)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    method = models.CharField(max_length=12, choices=Method.choices)
    monthly_cents = models.PositiveIntegerField()
    extra_table_blocks = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT)
    external_id = models.CharField(max_length=100, unique=True, null=True)
    provider_inactive = models.BooleanField(default=False)
    paid_until = models.DateField(null=True)
    next_due_date = models.DateField(null=True)
    last_polled_at = models.DateTimeField(null=True)
    cancel_requested_at = models.DateTimeField(null=True)
    provider_canceled_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class PlanChangeRequest(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.PROTECT)
    target = models.ForeignKey(Plan, on_delete=models.PROTECT)
    actor = models.ForeignKey("identity.Staff", on_delete=models.PROTECT)
    reason = models.CharField(max_length=300)
    requested_blocks = models.PositiveSmallIntegerField(null=True)
    requested_cents = models.PositiveIntegerField(null=True)
    previous_cents = models.PositiveIntegerField(null=True)
    effective_due = models.DateField(null=True)
    resolution = models.CharField(max_length=300, blank=True)
    resolved_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["subscription"],
                condition=models.Q(resolved_at__isnull=True),
                name="billing_one_open_plan_change",
            ),
        ]


class CheckoutSession(models.Model):
    class Status(models.TextChoices):
        CREATING = "CREATING", "Preparando"
        OPEN = "OPEN", "Pendente"
        PAID = "PAID", "Checkout concluído"
        CANCELED = "CANCELED", "Cancelado"
        EXPIRED = "EXPIRED", "Expirado"
        REVIEW = "REVIEW", "Em conciliação"
        REJECTED = "REJECTED", "Recusado"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subscription = models.ForeignKey(
        Subscription, on_delete=models.PROTECT, related_name="checkouts"
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    method = models.CharField(max_length=12, choices=Subscription.Method.choices)
    cents = models.PositiveIntegerField()
    external_id = models.CharField(max_length=100, unique=True, null=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.CREATING)
    expires_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Payment(models.Model):
    subscription = models.ForeignKey(
        Subscription, on_delete=models.PROTECT, related_name="payments"
    )
    external_id = models.CharField(max_length=100, unique=True)
    cents = models.PositiveIntegerField()
    due_date = models.DateField()
    status = models.CharField(max_length=40)
    confirmed_at = models.DateTimeField(null=True)
    invoice_url = models.URLField(max_length=500, blank=True)
    receipt_url = models.URLField(max_length=500, blank=True)
    instruction_status = models.CharField(max_length=30, blank=True)
    reconciled_at = models.DateTimeField(auto_now=True)


class PixAuthorization(models.Model):
    subscription = models.ForeignKey(
        Subscription, on_delete=models.PROTECT, related_name="authorizations"
    )
    external_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=25)
    updated_at = models.DateTimeField(auto_now=True)
    event_time = models.DateTimeField(null=True)


class WebhookEvent(models.Model):
    external_id = models.CharField(max_length=160, unique=True)
    event_type = models.CharField(max_length=90)
    resource_id = models.CharField(max_length=100, blank=True)
    payload = models.JSONField()
    attempts = models.PositiveIntegerField(default=0)
    error = models.CharField(max_length=60, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True)
    retry_at = models.DateTimeField(db_index=True)


class BillingNotification(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT)
    kind = models.CharField(max_length=24)
    scheduled_for = models.DateField()
    sent_at = models.DateTimeField(null=True)
    attempts = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["payment", "kind"], name="billing_notification_once"),
        ]
