import uuid

from django.db import models


class CommercialSettings(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    plate_cents = models.PositiveIntegerField(null=True)
    sender = models.JSONField(default=dict)
    package = models.JSONField(default=dict)
    services = models.JSONField(default=list)
    supplier = models.CharField(max_length=120, blank=True)
    fiscal_policy = models.CharField(max_length=300, blank=True)
    reservation_minutes = models.PositiveIntegerField(default=1440)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(id=1), name="commerce_single_settings"),
            models.CheckConstraint(
                condition=models.Q(plate_cents__isnull=True) | models.Q(plate_cents__gt=0),
                name="commerce_positive_plate_price",
            ),
        ]


class Contract(models.Model):
    subscription = models.OneToOneField(
        "billing.Subscription", on_delete=models.PROTECT, related_name="commercial_contract"
    )
    digital_pilot = models.BooleanField(default=False)
    first_activated_at = models.DateTimeField(null=True)
    first_due = models.DateField(null=True)
    accepted_at = models.DateTimeField(auto_now_add=True)
    terms_version = models.CharField(max_length=40)
    privacy_version = models.CharField(max_length=40)
    tax_ciphertext = models.BinaryField()
    card_ciphertext = models.BinaryField(null=True)
    sync_state = models.CharField(max_length=12, default="WAITING")
    sync_checked_at = models.DateTimeField(null=True)


class RepresentativeCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    representative = models.ForeignKey("identity.PlatformOperator", on_delete=models.PROTECT)
    digest = models.CharField(max_length=64, unique=True)
    state = models.CharField(max_length=10, default="AVAILABLE")
    expires_at = models.DateTimeField(db_index=True)
    reserved_until = models.DateTimeField(null=True, db_index=True)
    company = models.ForeignKey("organizations.Company", null=True, on_delete=models.PROTECT)
    reservation = models.UUIDField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class PhysicalOrder(models.Model):
    class Channel(models.TextChoices):
        SHIPPING = "SHIPPING", "Entrega no endereço"
        REPRESENTATIVE = "REPRESENTATIVE", "Recebimento por representante TapServe"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    contract = models.ForeignKey(Contract, on_delete=models.PROTECT, related_name="orders")
    channel = models.CharField(max_length=14, choices=Channel.choices)
    request_hash = models.CharField(max_length=64)
    representative_code = models.OneToOneField(
        RepresentativeCode, null=True, on_delete=models.PROTECT
    )
    plate_cents = models.PositiveIntegerField(null=True)
    freight_cents = models.PositiveIntegerField(default=0)
    total_cents = models.PositiveIntegerField(null=True)
    financial_state = models.CharField(max_length=18, default="PENDING")
    payment_method = models.CharField(max_length=4, blank=True)
    payment_id = models.CharField(max_length=100, unique=True, null=True)
    checkout_id = models.CharField(max_length=100, unique=True, null=True)
    provider_status = models.CharField(max_length=40, blank=True)
    provider_checked_at = models.DateTimeField(null=True)
    checkout_expires_at = models.DateTimeField(null=True)
    paid_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Shipment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(PhysicalOrder, on_delete=models.PROTECT, related_name="shipments")
    unit = models.ForeignKey("organizations.Unit", on_delete=models.PROTECT)
    quantity = models.PositiveSmallIntegerField()
    parcel = models.PositiveSmallIntegerField(default=1)
    address = models.JSONField(default=dict)
    quote = models.JSONField(default=dict)
    external_id = models.UUIDField(unique=True, null=True)
    provider_status = models.CharField(max_length=30, blank=True)
    label_state = models.CharField(max_length=20, blank=True)
    tracking = models.CharField(max_length=100, blank=True)
    checked_at = models.DateTimeField(null=True)
    representative_delivered_at = models.DateTimeField(null=True)
    accepted_at = models.DateTimeField(null=True)
    delivered_at = models.DateTimeField(null=True)
    disputed_at = models.DateTimeField(null=True)
    fiscal_reference = models.CharField(max_length=44, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0), name="commerce_shipment_quantity"
            ),
            models.UniqueConstraint(
                fields=["order", "unit", "parcel"], name="commerce_parcel_per_order_unit"
            ),
        ]


class FreightQuote(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    unit = models.ForeignKey("organizations.Unit", on_delete=models.CASCADE)
    destination_digest = models.CharField(max_length=64)
    quantity = models.PositiveSmallIntegerField()
    plate_cents = models.PositiveIntegerField()
    selection = models.JSONField()
    expires_at = models.DateTimeField(db_index=True)


class UnitActivation(models.Model):
    unit = models.OneToOneField("organizations.Unit", on_delete=models.PROTECT)
    activated_at = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=20)
    shipment = models.ForeignKey(Shipment, null=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(models.Q(source="DIGITAL", shipment__isnull=True)
                           | (~models.Q(source="DIGITAL") & models.Q(shipment__isnull=False))),
                name="commerce_activation_source_shipment",
            ),
        ]


class Tag(models.Model):
    class WriteSource(models.TextChoices):
        BROWSER = "BROWSER", "Navegador"
        MANUAL = "MANUAL", "Declaração manual"

    class State(models.TextChoices):
        STOCK = "STOCK", "Em estoque"
        WRITTEN = "WRITTEN", "Gravada"
        TESTED = "TESTED", "Testada"
        NUMBERED = "NUMBERED", "Numerada"
        PACKED = "PACKED", "Embalada"
        LOST = "LOST", "Extraviada"
        DEFECT = "DEFECT", "Defeituosa"
        RETURNED = "RETURNED", "Devolvida"
        REVOKED = "REVOKED", "Revogada"

    code = models.CharField(max_length=60, primary_key=True)
    batch = models.CharField(max_length=60, db_index=True)
    token_digest = models.CharField(max_length=64, unique=True)
    token_ciphertext = models.BinaryField()
    state = models.CharField(max_length=10, choices=State.choices, default=State.STOCK)
    representative = models.ForeignKey(
        "identity.PlatformOperator", null=True, on_delete=models.PROTECT
    )
    point = models.ForeignKey("access.ServicePoint", null=True, on_delete=models.PROTECT)
    shipment = models.ForeignKey(Shipment, null=True, on_delete=models.PROTECT, related_name="tags")
    operational_company = models.ForeignKey("organizations.Company", null=True, on_delete=models.PROTECT)
    binding_version = models.PositiveIntegerField(default=1)
    legacy_point_version = models.PositiveIntegerField(null=True, editable=False)
    written_at = models.DateTimeField(null=True)
    write_source = models.CharField(max_length=7, choices=WriteSource.choices, blank=True)
    checked_at = models.DateTimeField(null=True)
    verified_origin = models.CharField(max_length=255, blank=True)
    revoked_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["point"],
                condition=models.Q(revoked_at__isnull=True),
                name="commerce_live_tag_per_point",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(operational_company__isnull=False, shipment__isnull=True, representative__isnull=True)
                    | models.Q(operational_company__isnull=True, point__isnull=True, shipment__isnull=True)
                    | models.Q(operational_company__isnull=True, point__isnull=False, shipment__isnull=False)
                ),
                name="tag_assignment_basis",
            ),
        ]


class CommerceEvent(models.Model):
    order = models.ForeignKey(
        PhysicalOrder, null=True, on_delete=models.PROTECT, related_name="events"
    )
    shipment = models.ForeignKey(Shipment, null=True, on_delete=models.PROTECT)
    operator = models.ForeignKey("identity.PlatformOperator", null=True, on_delete=models.PROTECT)
    staff = models.ForeignKey("identity.Staff", null=True, on_delete=models.PROTECT)
    kind = models.CharField(max_length=50)
    resource = models.CharField(max_length=100, blank=True)
    detail = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)


class ShippingConnection(models.Model):
    environment = models.CharField(max_length=10, primary_key=True)
    client_id = models.CharField(max_length=80)
    access = models.BinaryField()
    refresh = models.BinaryField()
    expires_at = models.DateTimeField()


class ShippingEvent(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    resource_id = models.UUIDField(db_index=True)
    kind = models.CharField(max_length=40)
    attempts = models.PositiveSmallIntegerField(default=0)
    retry_at = models.DateTimeField(db_index=True)
    processed_at = models.DateTimeField(null=True)
    received_at = models.DateTimeField(auto_now_add=True)
    error = models.CharField(max_length=60, blank=True)


class ServiceCase(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipment = models.ForeignKey(Shipment, on_delete=models.PROTECT, related_name="cases")
    kind = models.CharField(max_length=20)
    reason = models.CharField(max_length=300)
    state = models.CharField(max_length=18, default="OPEN")
    refund_cents = models.PositiveIntegerField(null=True)
    refund_id = models.CharField(max_length=100, blank=True)
    tracking = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
