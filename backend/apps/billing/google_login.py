"""Google OpenID Connect for self-service owners, with explicit account linking."""

import base64
import binascii
import hashlib
import json
import logging
import re
import secrets
import time
from datetime import timedelta
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.http import HttpResponseRedirect
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.utils.http import parse_http_date_safe
from rest_framework import serializers
from rest_framework.exceptions import (
    APIException,
    AuthenticationFailed,
    PermissionDenied,
    ValidationError,
)
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.identity.mfa import challenge_data, session_verified
from apps.identity.models import AuditEvent, MfaChallenge
from apps.identity.views import context_data
from common.api import CookieMutationAPIView
from common.registration_mode import activation_code_mode

from .accounts import (
    TERMS_REQUIRED,
    ActivationDetailsInput,
    ContactInput,
    User,
    activate_owner,
    allow_request,
    create_registration,
    sign_in_owner,
    signup_enabled,
    validated,
)
from .activation import lock_available_code
from .models import GoogleCredentialChallenge, GoogleIdentity, OwnerRegistration

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"  # noqa: S105
CERTS_URL = "https://www.googleapis.com/oauth2/v3/certs"
CALLBACK_PATH = "/api/v1/auth/google/callback/"
MAX_AGE = 600
JWKS_CACHE_KEY = "tapserve.google.jwks.v2"
logger = logging.getLogger("tapserve.oauth")


class InvalidGoogleIdentity(ValueError):
    pass


class GoogleProviderError(ValueError):
    def __init__(self, endpoint):
        self.endpoint = endpoint
        super().__init__(endpoint)


class GoogleUnavailable(APIException):
    status_code = 503
    default_detail = "O Google está indisponível neste momento. Tente novamente ou use seu e-mail."


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def configured():
    origin = urlsplit(settings.PUBLIC_APP_ORIGIN)
    return bool(
        settings.GOOGLE_OAUTH_CLIENT_ID
        and not origin.username
        and not origin.password
        and not origin.path
        and not origin.query
        and not origin.fragment
        and (
            origin.scheme == "https"
            and origin.hostname
            or (
                not settings.AUTHENTICATION_REQUIRE_HTTPS
                and origin.scheme == "http"
                and origin.hostname in {"localhost", "127.0.0.1"}
            )
        )
    )


def callback_uri():
    return settings.PUBLIC_APP_ORIGIN + CALLBACK_PATH


def provider_json(url, fields=None):
    # ASVS V13.2: fixed HTTPS endpoints, verified TLS and system proxy support, without redirects.
    request = Request(  # noqa: S310
        url,
        data=urlencode(fields).encode() if fields else None,
        headers={"Accept": "application/json"},
    )
    endpoint = "google_jwks" if url == CERTS_URL else "google_token"
    try:
        with build_opener(NoRedirect).open(request, timeout=8) as reply:
            headers = reply.headers
            raw = reply.read(65537)
        result = json.loads(raw) if len(raw) <= 65536 else None
    except (OSError, HTTPException, ValueError) as error:
        raise GoogleProviderError(endpoint) from error
    if not isinstance(result, dict):
        raise GoogleProviderError(endpoint)
    return result, headers


def log_provider_failure(request, error):
    # ASVS V16.2: correlate the failure without recording proxy addresses, tokens or error text.
    cause = error.__cause__ or error
    details = {
        "request_id": request.META.get("tapserve.request_id", ""),
        "endpoint": error.endpoint,
        "error_type": type(getattr(cause, "reason", cause)).__name__,
    }
    if isinstance(cause, HTTPError):
        details["error_type"] = type(cause).__name__
        details["status"] = cause.code
    logger.warning("google_verification_unavailable", extra=details)


def decode64(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise InvalidGoogleIdentity()
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def jwks_ttl(headers, elapsed=0):
    control = ",".join(headers.get_all("Cache-Control", []))
    directives = [directive.strip().lower().partition("=") for directive in control.split(",")]
    if any(name.strip() in {"no-cache", "no-store", "private"} for name, _, _ in directives):
        return 0
    limits = {}
    for name, _, value in directives:
        name = name.strip()
        if name in {"max-age", "s-maxage"}:
            if name in limits or not re.fullmatch(r"[0-9]{1,10}", value.strip()):
                return 0
            limits[name] = int(value)
    if not limits:
        return 0
    ages = headers.get_all("Age", ["0"])
    if len(ages) != 1 or not re.fullmatch(r"[0-9]{1,10}", ages[0].strip()):
        return 0
    date = parse_http_date_safe(headers.get("Date", ""))
    apparent_age = time.time() - date if date is not None else 0
    age = max(int(ages[0]) + elapsed, apparent_age)
    return max(0, min(3600, min(limits.values()) - age))


def fetch_signing_keys():
    started = time.monotonic()
    result, headers = provider_json(CERTS_URL)
    keys = result.get("keys")
    if not isinstance(keys, list) or not all(isinstance(key, dict) for key in keys):
        raise GoogleProviderError("google_jwks")
    numbers = {}
    try:
        for key in keys:
            if key.get("kty") == "RSA" and key.get("alg") == "RS256":
                key_id = key.get("kid")
                if not isinstance(key_id, str) or not 0 < len(key_id) <= 256 or key_id in numbers:
                    raise InvalidGoogleIdentity()
                pair = (
                    int.from_bytes(decode64(key["e"]), "big"),
                    int.from_bytes(decode64(key["n"]), "big"),
                )
                rsa.RSAPublicNumbers(*pair).public_key()
                numbers[key_id] = pair
    except (ValueError, TypeError, KeyError, binascii.Error) as error:
        raise GoogleProviderError("google_jwks") from error
    if not numbers:
        raise GoogleProviderError("google_jwks")
    if ttl := jwks_ttl(headers, time.monotonic() - started):
        cache.set(JWKS_CACHE_KEY, numbers, ttl)
    else:
        cache.delete(JWKS_CACHE_KEY)
    return numbers


def signing_key(header):
    key_id = header.get("kid")
    if header.get("alg") != "RS256" or not isinstance(key_id, str) or not 0 < len(key_id) <= 256:
        raise InvalidGoogleIdentity()
    numbers = cache.get(JWKS_CACHE_KEY, {})
    if key_id not in numbers:
        numbers = fetch_signing_keys()
    if key_id not in numbers:
        raise InvalidGoogleIdentity()
    return rsa.RSAPublicNumbers(*numbers[key_id]).public_key()


def verify_token(token, nonce):
    if not isinstance(token, str) or len(token) > 8192:
        raise InvalidGoogleIdentity()
    header, body, signature = token.split(".")
    signing_key(json.loads(decode64(header))).verify(
        decode64(signature),
        f"{header}.{body}".encode("ascii"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    claims = json.loads(decode64(body))
    now = int(time.time())
    if not (
        claims.get("iss") in {"https://accounts.google.com", "accounts.google.com"}
        and claims.get("aud") == settings.GOOGLE_OAUTH_CLIENT_ID
        and claims.get("azp", settings.GOOGLE_OAUTH_CLIENT_ID) == settings.GOOGLE_OAUTH_CLIENT_ID
        and type(claims.get("exp")) is int
        and claims["exp"] > now
        and type(claims.get("iat")) is int
        and now - MAX_AGE <= claims["iat"] <= now + 60
        and isinstance(claims.get("nonce"), str)
        and constant_time_compare(claims["nonce"], nonce)
        and isinstance(claims.get("sub"), str)
        and 0 < len(claims["sub"]) <= 255
        and claims.get("email_verified") is True
    ):
        raise InvalidGoogleIdentity()
    email = serializers.EmailField(max_length=254).run_validation(claims.get("email")).lower()
    domain = email.rsplit("@", 1)[1]
    return {
        "subject": claims["sub"],
        "email": email,
        "name": (claims["name"][:100] if isinstance(claims.get("name"), str) else ""),
        "authoritative": domain == "gmail.com" or claims.get("hd") == domain,
    }


class StartInput(serializers.Serializer):
    intent = serializers.ChoiceField(choices=["login", "signup", "link"])
    password = serializers.CharField(
        max_length=256, trim_whitespace=False, required=False, write_only=True
    )


class CredentialInput(serializers.Serializer):
    credential = serializers.RegexField(
        r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\Z",
        max_length=8192,
        trim_whitespace=False,
        write_only=True,
    )
    nonce = serializers.RegexField(r"^[A-Za-z0-9_-]{43}\Z", trim_whitespace=False, write_only=True)


class CompleteInput(ContactInput):
    accepted = serializers.BooleanField(error_messages={"required": TERMS_REQUIRED})


class ActivationCompleteInput(CompleteInput, ActivationDetailsInput):
    pass


def signed_owner(request):
    staff = getattr(request.auth, "staff", None)
    if (
        staff
        and request.auth.strong
        and staff.role.name == "OWNER"
        and session_verified(request.session, staff.user, staff=staff)
    ):
        return OwnerRegistration.objects.filter(
            user_id=staff.user_id,
            company_id=staff.unit.company_id,
            verified_at__isnull=False,
        ).first()
    return None


def recent(session, key):
    value = session.get(key)
    return value if value and 0 <= int(time.time()) - value["created"] <= MAX_AGE else None


def authorize_intent(request, data):
    if data["intent"] == "signup" and not signup_enabled():
        raise PermissionDenied()
    if data["intent"] != "link":
        return None
    owner = signed_owner(request)
    if not owner or GoogleIdentity.objects.filter(owner=owner).exists():
        raise PermissionDenied()
    allow_request(request, "google-link-password", owner.email)
    if not owner.user.check_password(data.get("password", "")):
        raise AuthenticationFailed("Confira a senha da sua conta TapServe.")
    return owner


def require_google_origin(request):
    # ASVS V10.5: bind the credential to this application origin and the same browser session.
    if not configured():
        raise PermissionDenied()
    origin = request.headers.get("Origin")
    if origin == settings.PUBLIC_APP_ORIGIN:
        return
    if (
        origin
        and not settings.AUTHENTICATION_REQUIRE_HTTPS
        and origin in settings.CSRF_TRUSTED_ORIGINS
    ):
        local = urlsplit(origin)
        if local.scheme == "http" and local.hostname in {"localhost", "127.0.0.1"}:
            return
    raise PermissionDenied()


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


class GoogleEndpoint(CookieMutationAPIView):
    permission_classes = [AllowAny]


def google_config(request, available):
    owner = signed_owner(request) if available else None
    linked = bool(owner and GoogleIdentity.objects.filter(owner=owner).exists())
    response = Response(
        {"available": available, "can_link": bool(owner and not linked), "linked": linked}
    )
    response["Cache-Control"] = "no-store"
    return response


class GoogleView(GoogleEndpoint):
    def get(self, request):
        return google_config(request, configured() and bool(settings.GOOGLE_OAUTH_CLIENT_SECRET))

    def post(self, request):
        if not configured() or not settings.GOOGLE_OAUTH_CLIENT_SECRET:
            raise PermissionDenied()
        allow_request(request, "google-start", limit=15)
        data = validated(StartInput, request)
        intent = data["intent"]
        owner = authorize_intent(request, data)
        verifier, state, nonce = (secrets.token_urlsafe(48) for _ in range(3))
        request.session.cycle_key()
        request.session.pop("google_pending", None)
        request.session.pop("google_resume", None)
        request.session["google_oauth"] = {
            "intent": intent,
            "state": state,
            "nonce": nonce,
            "verifier": verifier,
            "owner": owner.pk if owner else None,
            "created": int(time.time()),
        }
        challenge = (
            base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
            .rstrip(b"=")
            .decode()
        )
        return Response(
            {
                "url": AUTH_URL
                + "?"
                + urlencode(
                    {
                        "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
                        "redirect_uri": callback_uri(),
                        "response_type": "code",
                        "scope": "openid email profile",
                        "state": state,
                        "nonce": nonce,
                        "code_challenge": challenge,
                        "code_challenge_method": "S256",
                    }
                )
            }
        )


def redirect(path):
    response = HttpResponseRedirect(path)
    response["Cache-Control"] = "no-store"
    return response


def complete_link(request, owner_id, profile):
    owner = signed_owner(request)
    if not owner or owner.pk != owner_id or owner.email != profile["email"]:
        return "/admin?google=link-error"
    try:
        with transaction.atomic():
            GoogleIdentity.objects.create(
                owner=owner,
                subject=profile["subject"],
                provider_email=profile["email"],
                last_authenticated_at=timezone.now(),
            )
            AuditEvent.objects.create(
                unit=request.auth.staff.unit,
                staff=request.auth.staff,
                action="OWNER_GOOGLE_LINKED",
                resource_id=str(owner.pk),
            )
    except IntegrityError:
        return "/admin?google=link-error"
    return "/admin?google=linked"


def finish_identity(request, intent, owner_id, profile, failure):
    if intent == "link":
        return complete_link(request, owner_id, profile)
    identity = (
        GoogleIdentity.objects.select_related("owner__user")
        .filter(subject=profile["subject"])
        .first()
    )
    if identity:
        owner = identity.owner
        if not owner.user.is_active:
            return failure
        if not owner.verified_at:
            return "/verificar-email?google=mail"
        try:
            sign_in_owner(request._request, owner)
        except AuthenticationFailed:
            return failure
        GoogleIdentity.objects.filter(pk=identity.pk).update(
            provider_email=profile["email"], last_authenticated_at=timezone.now()
        )
        request.session["google_resume"] = {"created": int(time.time())}
        return "/login?google=resume"
    if not profile["authoritative"]:
        return "/cadastro?google=email-first" if signup_enabled() else failure
    if (
        User.objects.filter(email__iexact=profile["email"]).exists()
        or OwnerRegistration.objects.filter(email__iexact=profile["email"]).exists()
    ):
        return "/login?google=account"
    if not signup_enabled():
        return failure
    request.session.flush()
    request.session["google_pending"] = {**profile, "created": int(time.time())}
    request.session.set_expiry(MAX_AGE)
    return "/cadastro?google=profile"


class GoogleChallengeView(GoogleEndpoint):
    def get(self, request):
        return google_config(request, configured())

    def post(self, request):
        require_google_origin(request)
        allow_request(request, "google-challenge", limit=30)
        data = validated(StartInput, request)
        owner = authorize_intent(request, data)
        if not request.session.session_key:
            request.session.create()
        now = timezone.now()
        expired = list(
            GoogleCredentialChallenge.objects.filter(expires_at__lte=now)
            .order_by("expires_at")
            .values_list("pk", flat=True)[:50]
        )
        if expired:
            GoogleCredentialChallenge.objects.filter(pk__in=expired).delete()
        nonce = secrets.token_urlsafe(32)
        GoogleCredentialChallenge.objects.create(
            nonce_digest=digest(nonce),
            session_digest=digest(request.session.session_key),
            intent=data["intent"],
            owner=owner,
            expires_at=now + timedelta(seconds=MAX_AGE),
        )
        response = Response({"client_id": settings.GOOGLE_OAUTH_CLIENT_ID, "nonce": nonce})
        response["Cache-Control"] = "no-store"
        return response


class GoogleCredentialView(GoogleEndpoint):
    def post(self, request):
        require_google_origin(request)
        allow_request(request, "google-credential", limit=30)
        data = validated(CredentialInput, request)
        invalid = AuthenticationFailed(
            "Não foi possível validar o acesso pelo Google. Tente novamente."
        )
        if not request.session.session_key:
            raise invalid
        pending = GoogleCredentialChallenge.objects.filter(
            pk=digest(data["nonce"]),
            session_digest=digest(request.session.session_key),
            used_at__isnull=True,
        )
        challenge = pending.filter(expires_at__gt=timezone.now()).first()
        if not challenge:
            raise invalid
        try:
            profile = verify_token(data["credential"], data["nonce"])
        except GoogleProviderError as error:
            log_provider_failure(request, error)
            raise GoogleUnavailable() from error
        except (
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            binascii.Error,
            InvalidSignature,
            ValidationError,
        ) as error:
            raise invalid from error
        # An atomic update prevents two workers from accepting the same signed nonce.
        now = timezone.now()
        if pending.filter(expires_at__gt=now).update(used_at=now) != 1:
            raise invalid
        failure = (
            "/cadastro?google=error" if challenge.intent == "signup" else "/login?google=error"
        )
        destination = finish_identity(
            request, challenge.intent, challenge.owner_id, profile, failure
        )
        response = Response({"next": destination})
        response["Cache-Control"] = "no-store"
        return response


class GoogleCallbackView(GoogleEndpoint):
    def get(self, request):
        flow = recent(request.session, "google_oauth")
        failure = (
            "/admin?google=link-error"
            if flow and flow["intent"] == "link"
            else "/login?google=error"
        )
        state = request.query_params.getlist("state")
        if (
            not configured()
            or not settings.GOOGLE_OAUTH_CLIENT_SECRET
            or not flow
            or len(state) != 1
            or not constant_time_compare(state[0], flow["state"])
        ):
            return redirect(failure)
        request.session.pop("google_oauth", None)
        code = request.query_params.getlist("code")
        if len(code) != 1 or not 0 < len(code[0]) <= 4096:
            return redirect(failure)
        try:
            reply, _ = provider_json(
                TOKEN_URL,
                {
                    "grant_type": "authorization_code",
                    "code": code[0],
                    "redirect_uri": callback_uri(),
                    "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
                    "client_secret": settings.GOOGLE_OAUTH_CLIENT_SECRET,
                    "code_verifier": flow["verifier"],
                },
            )
            profile = verify_token(reply.get("id_token"), flow["nonce"])
        except GoogleProviderError as error:
            log_provider_failure(request, error)
            return redirect(failure)
        except (
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            binascii.Error,
            InvalidSignature,
            ValidationError,
        ):
            return redirect(failure)
        return redirect(finish_identity(request, flow["intent"], flow["owner"], profile, failure))


class GoogleResumeView(GoogleEndpoint):
    def get(self, request):
        if configured() and signup_enabled() and (profile := recent(request.session, "google_pending")):
            return Response({"profile": {"email": profile["email"], "name": profile["name"]}})
        if not recent(request.session, "google_resume"):
            raise PermissionDenied()
        if request.session.get("owner_provision"):
            return Response({"needs_company": True})
        staff = getattr(request.auth, "staff", None)
        if staff and request.auth.strong:
            return Response(context_data(staff, True))
        if challenge_id := request.session.get("tapserve_mfa_challenge"):
            challenge = MfaChallenge.objects.filter(
                pk=challenge_id,
                realm="STAFF",
                used_at__isnull=True,
                expires_at__gt=timezone.now(),
            ).first()
            if challenge:
                return Response(challenge_data(challenge))
        raise PermissionDenied()

    def post(self, request):
        if not configured() or not signup_enabled():
            raise PermissionDenied()
        allow_request(request, "google-complete")
        profile = recent(request.session, "google_pending")
        if not profile or not profile["authoritative"]:
            raise PermissionDenied()
        by_code = activation_code_mode()
        data = validated(ActivationCompleteInput if by_code else CompleteInput, request)
        if not data["accepted"]:
            raise ValidationError({"accepted": TERMS_REQUIRED})
        email = profile["email"]
        try:
            with transaction.atomic():
                # ASVS V2/V8: the server-verified identity and locked invitation must both succeed.
                if by_code:
                    code = lock_available_code(data["activation_code"])
                if (
                    User.objects.filter(email__iexact=email).exists()
                    or OwnerRegistration.objects.filter(email__iexact=email).exists()
                ):
                    raise IntegrityError()
                owner = create_registration(
                    {"email": email, "name": data.get("name", profile["name"]), "phone": data.get("phone", "")},
                    make_password(None), active=True,
                )
                owner.verified_at = timezone.now()
                owner.save(update_fields=["verified_at"])
                GoogleIdentity.objects.create(
                    owner=owner,
                    subject=profile["subject"],
                    provider_email=email,
                    last_authenticated_at=timezone.now(),
                )
                if by_code:
                    activate_owner(code, owner, data["company"])
        except IntegrityError as error:
            raise ValidationError(
                {"email": "Já existe uma conta para este e-mail. Entre com sua senha."}
            ) from error
        request.session.pop("google_pending", None)
        return Response(sign_in_owner(request._request, owner), status=201)
