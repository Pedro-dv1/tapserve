from rest_framework import serializers

from apps.billing.accounts import STATES
from apps.billing.views import CheckoutInput
from apps.identity.serializers import StrictSerializer

from .models import PhysicalOrder


class Address(StrictSerializer):
    name = serializers.CharField(max_length=100)
    phone = serializers.RegexField(r"^[0-9]{10,13}$")
    email = serializers.EmailField(max_length=254)
    postal_code = serializers.RegexField(r"^[0-9]{8}$")
    address = serializers.CharField(max_length=120)
    number = serializers.CharField(max_length=20)
    district = serializers.CharField(max_length=100)
    complement = serializers.CharField(max_length=100, allow_blank=True, default="")
    city = serializers.CharField(max_length=100)
    state_abbr = serializers.ChoiceField(choices=STATES)
    country_id = serializers.ChoiceField(choices=["BR"], default="BR")
    document = serializers.RegexField(r"^[0-9]{11}$", required=False)
    company_document = serializers.RegexField(r"^[0-9]{14}$", required=False)
    state_register = serializers.RegexField(r"^[0-9]{8,14}$", required=False)
    economic_activity_code = serializers.RegexField(r"^[0-9]{7}$", required=False)

    def validate(self, attrs):
        if bool(attrs.get("document")) == bool(attrs.get("company_document")):
            raise serializers.ValidationError("Informe exatamente um CPF ou CNPJ.")
        return attrs


class Package(StrictSerializer):
    height = serializers.IntegerField(min_value=1, max_value=150)
    width = serializers.IntegerField(min_value=1, max_value=150)
    length = serializers.IntegerField(min_value=1, max_value=150)
    tare_grams = serializers.IntegerField(min_value=1, max_value=20000)
    plate_grams = serializers.IntegerField(min_value=1, max_value=10000)
    capacity = serializers.IntegerField(min_value=1, max_value=825)
    agency = serializers.IntegerField(min_value=1, required=False)


class SettingsInput(StrictSerializer):
    plate_cents = serializers.IntegerField(min_value=1, max_value=100_000, allow_null=True)
    sender = Address(required=False)
    package = Package(required=False)
    services = serializers.ListField(
        child=serializers.IntegerField(min_value=1, max_value=10000),
        max_length=40,
        required=False,
    )
    supplier = serializers.CharField(max_length=120, allow_blank=True, required=False)
    fiscal_policy = serializers.CharField(max_length=300, allow_blank=True, required=False)
    reservation_minutes = serializers.IntegerField(min_value=15, max_value=10080, required=False)
    reason = serializers.CharField(max_length=300)


class QuoteInput(StrictSerializer):
    unit = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=825)
    address = Address()


class ShipmentInput(StrictSerializer):
    unit = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=825)
    address = Address(required=False)
    quote = serializers.UUIDField(required=False)


class OrderInput(StrictSerializer):
    key = serializers.UUIDField()
    channel = serializers.ChoiceField(choices=PhysicalOrder.Channel.choices)
    units = serializers.ListField(child=ShipmentInput(), min_length=1, max_length=15)
    representative_code = serializers.RegexField(
        r"^[A-Za-z0-9_-]{24}$", required=False, write_only=True
    )
    payment_method = serializers.ChoiceField(choices=["PIX", "CARD"], required=False)

    def validate(self, attrs):
        if attrs["channel"] == "SHIPPING" and not attrs.get("payment_method"):
            raise serializers.ValidationError(
                {"payment_method": "Selecione o pagamento das plaquinhas."}
            )
        if attrs["channel"] == "REPRESENTATIVE":
            if not attrs.get("representative_code"):
                raise serializers.ValidationError(
                    {"representative_code": "Informe o código do representante."}
                )
            if attrs.get("payment_method"):
                raise serializers.ValidationError(
                    {"payment_method": "A condição presencial é verificada pela equipe."}
                )
        return attrs


class ContractInput(OrderInput):
    plan = CheckoutInput().fields["plan"]
    method = CheckoutInput().fields["method"]
    extra_blocks = CheckoutInput().fields["extra_blocks"]
    tax_id = serializers.RegexField(r"^(?:[0-9]{11}|[0-9]{14})$", write_only=True)
    accepted = serializers.BooleanField()

    def validate_accepted(self, value):
        if not value:
            raise serializers.ValidationError("Confirme as condições e a cobrança futura.")
        return value


class ReserveInput(StrictSerializer):
    key = serializers.UUIDField()
    representative_code = serializers.RegexField(r"^[A-Za-z0-9_-]{24}$", write_only=True)


class Card(StrictSerializer):
    holderName = serializers.CharField(max_length=100)
    number = serializers.RegexField(r"^[0-9]{13,19}$", write_only=True)
    expiryMonth = serializers.RegexField(r"^(0[1-9]|1[0-2])$")
    expiryYear = serializers.RegexField(r"^20[0-9]{2}$")
    ccv = serializers.RegexField(r"^[0-9]{3,4}$", write_only=True)


class Holder(StrictSerializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=254)
    cpfCnpj = serializers.RegexField(r"^(?:[0-9]{11}|[0-9]{14})$")
    postalCode = serializers.RegexField(r"^[0-9]{8}$")
    addressNumber = serializers.CharField(max_length=20)
    addressComplement = serializers.CharField(max_length=100, required=False, allow_blank=True)
    phone = serializers.RegexField(r"^[0-9]{10,11}$")


class CardInput(StrictSerializer):
    credit_card = Card(write_only=True)
    holder = Holder(write_only=True)
    accepted = serializers.BooleanField()

    def validate_accepted(self, value):
        if not value:
            raise serializers.ValidationError(
                "Confirme a autorização das mensalidades neste cartão."
            )
        return value


class UnitInput(StrictSerializer):
    name = serializers.CharField(max_length=120)
    key = serializers.UUIDField()


class OwnerAction(StrictSerializer):
    action = serializers.ChoiceField(
        choices=[
            "ACCEPT",
            "DISPUTE",
            "RETURN",
            "REPLACEMENT",
            "PIX_FALLBACK",
            "CANCEL_PIX",
            "RETRY_SYNC",
        ]
    )
    reason = serializers.CharField(max_length=300, required=False)
    accepted = serializers.BooleanField(default=False)


class OperatorInput(StrictSerializer):
    username = serializers.CharField(max_length=150)
    role = serializers.ChoiceField(choices=["REPRESENTATIVE", "FINANCE", "INVENTORY"])
    password = serializers.CharField(
        max_length=256, trim_whitespace=False, write_only=True, required=False,
    )


class CodeInput(StrictSerializer):
    representative = serializers.IntegerField(min_value=1, required=False)
    company = serializers.UUIDField(required=False)


class TagImport(StrictSerializer):
    batch = serializers.RegexField(r"^[A-Za-z0-9._-]{1,60}$")
    codes = serializers.ListField(
        child=serializers.RegexField(r"^[A-Za-z0-9._-]{1,60}$"),
        min_length=1,
        max_length=250,
    )
    representative = serializers.IntegerField(min_value=1, required=False)

    def validate_codes(self, values):
        if len(set(values)) != len(values):
            raise serializers.ValidationError("Os códigos devem ser únicos.")
        return values


class TagAction(StrictSerializer):
    action = serializers.ChoiceField(
        choices=[
            "WRITTEN",
            "TESTED",
            "NUMBERED",
            "PACKED",
            "LOST",
            "DEFECT",
            "RETURNED",
            "REVOKED",
            "TRANSFER",
        ]
    )
    unit_shipment = serializers.UUIDField(required=False)
    point = serializers.UUIDField(required=False)
    representative = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    reason = serializers.CharField(max_length=300, required=False)


class ShipmentAction(StrictSerializer):
    action = serializers.ChoiceField(
        choices=[
            "DELIVERED_BY_REP",
            "CART",
            "BUY",
            "GENERATE",
            "PRINT",
            "TRACK",
            "ATTACH_LABEL",
            "CANCEL_LABEL",
            "RESOLVE_DISPUTE",
            "VERIFY_CARRIER_DELIVERY",
        ]
    )
    fiscal_reference = serializers.RegexField(r"^[0-9]{44}$", required=False)
    evidence = serializers.CharField(max_length=300, required=False)
    external_id = serializers.UUIDField(required=False)


class FinanceAction(StrictSerializer):
    action = serializers.ChoiceField(choices=["BONIFY", "EXTERNAL_PAID", "CHARGE", "RECONCILE"])
    method = serializers.ChoiceField(choices=["PIX", "CARD"], required=False)
    cents = serializers.IntegerField(min_value=1, max_value=150_000_000, required=False)
    reason = serializers.CharField(max_length=300)


class CaseAction(StrictSerializer):
    action = serializers.ChoiceField(choices=["APPROVE", "REJECT", "RECEIVE", "REFUND"])
    reason = serializers.CharField(max_length=300)
    tracking = serializers.CharField(max_length=100, required=False)
    tags = serializers.ListField(
        child=serializers.CharField(max_length=60), max_length=825, required=False
    )
    cents = serializers.IntegerField(min_value=1, max_value=150_000_000, required=False)
