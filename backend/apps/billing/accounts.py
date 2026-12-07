import re
import secrets
import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from rest_framework import serializers
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotFound,
    PermissionDenied,
    ValidationError,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.access.services import create_point_record
from apps.identity.mfa import begin_challenge, requires_mfa, session_verified
from apps.identity.models import AuditEvent, Staff
from apps.identity.permissions import IsAuthenticatedStaff
from apps.identity.provisioning import provision_first_unit
from apps.identity.serializers import StrictSerializer
from apps.identity.services import complete_staff_login, rate_limit
from apps.identity.views import context_data
from common.api import CookieMutationAPIView
from common.idempotency import Conflict
from common.network import client_address
from common.registration_mode import activation_code_mode

from .activation import FORMAT, UNAVAILABLE, lock_available_code
from .models import AccountEmail, ActivationCode, OnboardingProgress, OwnerRegistration

User = get_user_model()
DUMMY_PASSWORD = make_password(secrets.token_urlsafe(32))
STATES = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
BRAZILIAN_PHONE = re.compile(
    r"(?:\+55)?(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|6[1-9]|7[134579]|8[1-9]|9[1-9])"
    r"(?:[2-5][0-9]{7}|9[0-9]{8})"
)
TERMS_REQUIRED = "Você precisa aceitar os Termos de Uso para continuar."


def validated_password(password, user):
    try:
        validate_password(password, user)
    except DjangoValidationError as error:
        raise ValidationError({"password": error.messages}) from error


def signup_enabled():
    return (activation_code_mode() or settings.SAAS_SELF_SERVICE_ENABLED) and all(
        0 < len(version) <= 40
        for version in (settings.SAAS_TERMS_VERSION, settings.SAAS_PRIVACY_VERSION)
    )


class EmailInput(StrictSerializer):
    email = serializers.EmailField(
        max_length=254,
        error_messages={
            "required": "Informe seu e-mail.",
            "blank": "Informe seu e-mail.",
            "invalid": "Digite um e-mail válido.",
        },
    )

    def validate_email(self, value):
        return value.lower()


class ContactInput(StrictSerializer):
    # Older clients can still supply these during account creation.
    name = serializers.CharField(max_length=100, required=False)
    phone = serializers.RegexField(r"^\+?[0-9]{10,15}$", max_length=16, required=False)


class RegisterInput(EmailInput, ContactInput):
    password = serializers.CharField(
        max_length=256,
        trim_whitespace=False,
        error_messages={
            "required": "Crie uma senha para continuar.",
            "blank": "Crie uma senha para continuar.",
        },
    )
    confirmation = serializers.CharField(max_length=256, trim_whitespace=False)
    accepted = serializers.BooleanField(error_messages={"required": TERMS_REQUIRED})

    def validate(self, attrs):
        if attrs["password"] != attrs["confirmation"]:
            raise ValidationError({"confirmation": "As senhas precisam ser iguais."})
        if not attrs["accepted"]:
            raise ValidationError({"accepted": TERMS_REQUIRED})
        user = User(email=attrs["email"], first_name=attrs.get("name", ""))
        validated_password(attrs["password"], user)
        return attrs


class LoginInput(EmailInput):
    password = serializers.CharField(max_length=256, trim_whitespace=False)


class TokenInput(StrictSerializer):
    token = serializers.CharField(max_length=512)
    password = serializers.CharField(max_length=256, trim_whitespace=False, required=False)


class CompanyInput(StrictSerializer):
    name = serializers.CharField(
        max_length=120,
        error_messages={
            "required": "Informe o nome do estabelecimento.",
            "blank": "Informe o nome do estabelecimento.",
        },
    )
    owner_name = serializers.CharField(
        max_length=100,
        required=False,
        error_messages={
            "blank": "Informe seu nome.",
        },
    )
    phone = serializers.CharField(
        max_length=16,
        required=False,
        error_messages={
            "blank": "Informe seu telefone.",
        },
    )
    unit_name = serializers.CharField(max_length=120)
    city = serializers.CharField(max_length=100)
    state = serializers.ChoiceField(choices=STATES)
    mode = serializers.ChoiceField(choices=OnboardingProgress.Mode.choices)
    tables: serializers.Field = serializers.IntegerField(min_value=0, max_value=80)

    def validate_phone(self, value):
        if not BRAZILIAN_PHONE.fullmatch(value):
            raise ValidationError("Digite um telefone brasileiro válido com DDD.")
        return value

    def validate(self, attrs):
        if attrs["mode"] == "COUNTER" and attrs["tables"]:
            raise ValidationError({"tables": "O atendimento de balcão usa zero mesas."})
        if not activation_code_mode() and attrs["mode"] != "COUNTER" and not attrs["tables"]:
            raise ValidationError({"tables": "Informe ao menos uma mesa."})
        return attrs


class ActivationCompanyInput(CompanyInput):
    tables = serializers.HiddenField(default=0)


class ActivationDetailsInput(StrictSerializer):
    activation_code = serializers.RegexField(
        FORMAT, max_length=22, write_only=True,
        error_messages={"invalid": UNAVAILABLE, "max_length": UNAVAILABLE},
    )
    company = ActivationCompanyInput()


class ActivationRegisterInput(RegisterInput, ActivationDetailsInput):
    pass


def validated(input_type, request):
    serializer = input_type(data=request.data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def allow_request(request, action, email="", *, limit=15, window=900):
    if settings.AUTHENTICATION_REQUIRE_HTTPS and not request.is_secure():
        raise PermissionDenied()
    rate_limit(f"owner:{action}:ip:{client_address(request)}", limit, window)
    if email:
        rate_limit(f"owner:{action}:email:{email}", 5, window)


def memberships(user):
    return (
        Staff.objects.select_related("unit__company", "role", "user")
        .filter(
            user=user,
            active=True,
            unit__active=True,
            unit__company__active=True,
            role__name="OWNER",
        )
        .order_by("unit__company__name", "unit__name", "id")
    )


class PublicAccountView(CookieMutationAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]


def create_registration(data, password_hash, *, active=False):
    user = User.objects.create(
        username=f"owner-{uuid.uuid4().hex}", email=data["email"],
        password=password_hash, is_active=active,
    )
    return OwnerRegistration.objects.create(
        user=user, email=data["email"], name=data.get("name", ""), phone=data.get("phone", ""),
        terms_version=settings.SAAS_TERMS_VERSION, privacy_version=settings.SAAS_PRIVACY_VERSION,
    )


class RegisterView(PublicAccountView):
    def get(self, request):
        return Response({"available": signup_enabled(), "activation_code": activation_code_mode()})

    def post(self, request):
        if not signup_enabled():
            raise PermissionDenied("Cadastro temporariamente indisponível.")
        allow_request(request, "register", limit=8)
        by_code = activation_code_mode()
        data = validated(ActivationRegisterInput if by_code else RegisterInput, request)
        rate_limit("owner:registration:" + data["email"], 3, 3600)
        # Equal hashing work for new and previously registered addresses.
        password_hash = make_password(data["password"])
        if by_code:
            return self.register_with_code(request, data, password_hash)
        try:
            with transaction.atomic():
                owner = OwnerRegistration.objects.filter(email__iexact=data["email"]).first()
                if owner is None and not User.objects.filter(email__iexact=data["email"]).exists():
                    owner = create_registration(data, password_hash)
                    request.session["owner_signup"] = owner.pk
                if owner and owner.verified_at is None:
                    AccountEmail.objects.create(owner=owner, kind="verify")
        except IntegrityError:
            # A concurrent registration won the case-insensitive identity constraint.
            pass
        return Response(status=202)

    def register_with_code(self, request, data, password_hash):
        try:
            with transaction.atomic():
                code = lock_available_code(data["activation_code"])
                owner = OwnerRegistration.objects.select_for_update().filter(
                    email__iexact=data["email"],
                ).first()
                if owner is None:
                    if User.objects.filter(email__iexact=data["email"]).exists():
                        raise Conflict("Já existe uma conta para este e-mail. Use a tela de login.")
                    owner = create_registration(data, password_hash, active=True)
                elif (
                    owner.company_id or not owner.verified_at or not owner.user.is_active
                    or Staff.objects.filter(user=owner.user).exists()
                    or not owner.user.check_password(data["password"])
                ):
                    raise Conflict("Já existe uma conta para este e-mail. Use a tela de login.")
                else:
                    owner.terms_version = settings.SAAS_TERMS_VERSION
                    owner.privacy_version = settings.SAAS_PRIVACY_VERSION
                    owner.accepted_at = timezone.now()
                    owner.save(update_fields=["terms_version", "privacy_version", "accepted_at"])
                staff = activate_owner(code, owner, data["company"])
                if not owner.verified_at:
                    AccountEmail.objects.create(owner=owner, kind="verify")
        except IntegrityError:
            if OwnerRegistration.objects.filter(email__iexact=data["email"]).exists():
                raise Conflict("Já existe uma conta para este e-mail. Use a tela de login.") from None
            raise
        return Response(owner_session(request._request, staff), status=201)


class AccountEmailView(PublicAccountView):
    kind = "verify"

    def post(self, request):
        data = validated(EmailInput, request)
        allow_request(request, self.kind, data["email"])
        owner = OwnerRegistration.objects.filter(
            email__iexact=data["email"], verified_at__isnull=self.kind == "verify"
        ).first()
        if owner:
            AccountEmail.objects.create(owner=owner, kind=self.kind)
        return Response(status=202)


class PasswordRecoveryView(AccountEmailView):
    kind = "reset"


class AccountTokenView(PublicAccountView):
    kind = "verify"

    def post(self, request):
        allow_request(request, self.kind + "-token")
        data = validated(TokenInput, request)
        try:
            identity, digest = signing.loads(
                data["token"], salt=f"tapserve.owner.{self.kind}", max_age=3600
            )
        except signing.BadSignature as error:
            raise ValidationError("Link inválido ou expirado. Solicite outro.") from error
        with transaction.atomic():
            owner = OwnerRegistration.objects.select_for_update().filter(pk=identity).first()
            if owner is None:
                raise ValidationError("Link inválido ou expirado. Solicite outro.")
            user = User.objects.select_for_update().get(pk=owner.user_id)
            if not constant_time_compare(digest, user.get_session_auth_hash()) or (
                (owner.verified_at is None) != (self.kind == "verify")
            ):
                raise ValidationError("Link inválido ou expirado. Solicite outro.")
            same_browser = request.session.get("owner_signup") == owner.pk
            code_account = self.kind == "verify" and ActivationCode.objects.filter(used_by=user).exists()
            if code_account and not user.is_active:
                raise ValidationError("Link inválido ou expirado. Solicite outro.")
            if self.kind == "reset" or not (same_browser or code_account):
                password = data.get("password")
                if not password:
                    raise ValidationError(
                        {"password": "Defina uma senha para continuar neste navegador."}
                    )
                validated_password(password, user)
                user.set_password(password)
            if self.kind == "verify":
                owner.verified_at = timezone.now()
                owner.save(update_fields=["verified_at"])
                if code_account:
                    return Response(status=204)
                user.is_active = True
            user.save(update_fields=["password", "is_active"])
        request.session.flush()
        return Response(status=204)


class PasswordResetView(AccountTokenView):
    kind = "reset"


def owner_session(request, staff):
    if requires_mfa(staff):
        return begin_challenge(request, staff.user, "STAFF", staff=staff)
    complete_staff_login(request, staff, strong=True)
    return context_data(staff, True)


def sign_in_owner(request, owner):
    choices = memberships(owner.user)
    staff = choices.filter(unit__company_id=owner.company_id).first() or choices.first()
    if staff:
        return owner_session(request, staff)
    if owner.company_id is not None:
        raise AuthenticationFailed("Credenciais inválidas.")
    if activation_code_mode():
        return {"needs_activation_code": True}
    request.session.flush()
    request.session["owner_provision"] = [owner.pk, owner.user.get_session_auth_hash()]
    request.session.set_expiry(900)
    return {"needs_company": True}


class OwnerLoginView(PublicAccountView):
    def post(self, request):
        data = validated(LoginInput, request)
        allow_request(request, "login", data["email"], limit=30, window=300)
        owner = (
            OwnerRegistration.objects.select_related("user")
            .filter(
                email__iexact=data["email"],
            )
            .first()
        )
        has_password = owner is not None and owner.user.has_usable_password()
        password_hash = owner.user.password if owner and has_password else DUMMY_PASSWORD
        if not check_password(data["password"], password_hash) or not owner or not has_password:
            raise AuthenticationFailed("Credenciais inválidas.")
        if owner.verified_at is None and not ActivationCode.objects.filter(used_by=owner.user).exists():
            return Response({"needs_verification": True})
        if not owner.user.is_active:
            raise AuthenticationFailed("Credenciais inválidas.")
        return Response(sign_in_owner(request._request, owner))


def onboarding_data(progress):
    return {
        "name": progress.company.name,
        "unit_id": str(progress.unit_id),
        "unit_name": progress.unit.name,
        "city": progress.city,
        "state": progress.state,
        "mode": progress.mode,
        "tables": progress.initial_tables,
        "completed_at": progress.completed_at,
    }


class CompanyOnboardingView(PublicAccountView):
    def pending_owner(self, request, *, lock=False):
        proof = request.session.get("owner_provision")
        if not proof:
            raise PermissionDenied()
        owners = OwnerRegistration.objects.filter(verified_at__isnull=False, user__is_active=True)
        if lock:
            owners = owners.select_for_update()
        owner = owners.filter(pk=proof[0]).first()
        if not owner or not constant_time_compare(proof[1], owner.user.get_session_auth_hash()):
            raise PermissionDenied()
        return owner

    def get(self, request):
        owner = self.pending_owner(request)
        if owner.company_id is not None:
            raise PermissionDenied()
        return Response({"owner_name": owner.name, "phone": owner.phone})

    def post(self, request):
        allow_request(request, "provision")
        if not request.session.get("owner_provision"):
            raise PermissionDenied()
        data = validated(CompanyInput, request)
        with transaction.atomic():
            owner = self.pending_owner(request, lock=True)
            if owner.company_id is None:
                staff = provision_owner(owner, data)
            else:
                staff = memberships(owner.user).filter(unit__company_id=owner.company_id).first()
                if not staff:
                    raise PermissionDenied()
        return Response(owner_session(request._request, staff), status=201)


def provision_owner(owner, data):
    owner.name = data.get("owner_name", owner.name)
    owner.phone = data.get("phone", owner.phone)
    errors = {}
    if not owner.name.strip():
        errors["owner_name"] = "Informe seu nome."
    if not owner.phone:
        errors["phone"] = "Informe seu telefone."
    if errors:
        raise ValidationError(errors)
    suffix = uuid.uuid4().hex[:20]
    staff = provision_first_unit(
        user=owner.user, company_slug=f"comercio-{suffix}", company_name=data["name"],
        unit_slug="principal", unit_name=data["unit_name"], name=owner.name,
        login_code=f"owner-{suffix}", pin_hash=make_password(None),
    )
    configure_initial_points(staff.unit, data["tables"], data["mode"])
    OnboardingProgress.objects.create(
        company=staff.unit.company, unit=staff.unit, city=data["city"], state=data["state"],
        mode=data["mode"], initial_tables=data["tables"],
    )
    owner.company = staff.unit.company
    owner.save(update_fields=["company", "name", "phone"])
    return staff


def activate_owner(code, owner, data):
    staff = provision_owner(owner, data)
    code.company, code.used_by, code.used_at = owner.company, owner.user, timezone.now()
    code.save(update_fields=["company", "used_by", "used_at"])
    AuditEvent.objects.create(
        unit=staff.unit, staff=staff, action="ACTIVATION_CODE_USED", resource_id=str(code.pk),
    )
    return staff


class ProvisionLogoutView(PublicAccountView):
    def post(self, request):
        validated(StrictSerializer, request)
        if request.session.get("owner_provision"):
            request.session.flush()
        return Response(status=204)


def configure_initial_points(unit, tables, mode):
    for number in range(1, tables + 1):
        create_point_record(unit=unit, number=number, type="TABLE", access_enabled=False)
    if mode in {"COUNTER", "BOTH"}:
        create_point_record(unit=unit, name="Balcão", type="COUNTER", access_enabled=False)


class OwnerContextView(CookieMutationAPIView):
    permission_classes = [IsAuthenticatedStaff]

    def get_memberships(self, request):
        if not request.auth.strong or not session_verified(
            request.session, request.user, staff=request.auth.staff
        ):
            raise PermissionDenied()
        choices = memberships(request.user)
        if not request.session.get("tapserve_mfa_version"):
            choices = choices.filter(unit__company_id=request.auth.staff.unit.company_id)
        return choices

    def get(self, request):
        return Response(
            [
                {"id": str(staff.pk), "company": staff.unit.company.name, "unit": staff.unit.name}
                for staff in self.get_memberships(request)[:250]
            ]
        )

    def post(self, request):
        class Selection(StrictSerializer):
            id = serializers.UUIDField()

        staff = self.get_memberships(request).filter(pk=validated(Selection, request)["id"]).first()
        if not staff:
            raise NotFound()
        if not session_verified(request.session, request.user, staff=staff):
            raise PermissionDenied()
        request.session.cycle_key()
        request.session.update(
            {
                "tapserve_staff_id": str(staff.pk),
                "tapserve_credential_version": staff.credential_version,
            }
        )
        AuditEvent.objects.create(unit=staff.unit, staff=staff, action="OWNER_CONTEXT_SELECTED")
        return Response(context_data(staff, True))
