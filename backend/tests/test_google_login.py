import base64
import hashlib
import json
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from email.message import Message
from email.utils import formatdate
from io import BytesIO
from threading import Barrier
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import pytest
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.core.cache import cache
from django.db import connections
from django.test import Client
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.billing import asaas, google_login
from apps.billing.models import (
    GoogleCredentialChallenge,
    GoogleIdentity,
    OwnerRegistration,
    Plan,
    Subscription,
)
from apps.identity.models import MfaCredential, Role, Staff

ROOT = "/api/v1/auth/google/"
ORIGIN = "http://localhost:5177"
PROFILE = {"name": "Ana Silva", "phone": "11999999999", "accepted": True}


def b64(value):
    return base64.urlsafe_b64encode(value).decode().rstrip("=")


@pytest.fixture
def google(settings, monkeypatch):
    settings.GOOGLE_OAUTH_CLIENT_ID = "test.apps.googleusercontent.com"
    settings.GOOGLE_OAUTH_CLIENT_SECRET = "integration-fixture"
    settings.SAAS_SELF_SERVICE_ENABLED = True
    settings.SAAS_TERMS_VERSION = "test-terms"
    settings.SAAS_PRIVACY_VERSION = "test-policy"
    settings.PUBLIC_APP_ORIGIN = ORIGIN
    settings.CSRF_TRUSTED_ORIGINS = [ORIGIN, "http://another-origin.example"]
    cache.delete(google_login.JWKS_CACHE_KEY)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    issued = int(time.time())
    claims = {
        "iss": "https://accounts.google.com",
        "aud": settings.GOOGLE_OAUTH_CLIENT_ID,
        "iat": issued,
        "exp": issued + 3600,
        "sub": "google-owner-001",
        "name": "Ana Silva",
        "email": "dona@example.test",
        "hd": "example.test",
        "email_verified": True,
        "nonce": "nonce",
    }
    calls = []

    def token(overrides=None):
        header = b64(json.dumps({"alg": "RS256", "kid": "test"}).encode())
        body = b64(json.dumps({**claims, **(overrides or {})}).encode())
        signing_input = f"{header}.{body}".encode()
        return (
            f"{header}.{body}.{b64(key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256()))}"
        )

    def provider(url, fields=None):
        if url == google_login.TOKEN_URL:
            calls.append(fields)
            return {"id_token": token()}, Message()
        assert url == google_login.CERTS_URL
        numbers = key.public_key().public_numbers()

        def number(value):
            return b64(value.to_bytes((value.bit_length() + 7) // 8, "big"))

        headers = Message()
        headers["Cache-Control"] = "public, max-age=300"
        return {
            "keys": [
                {
                    "alg": "RS256",
                    "kid": "test",
                    "kty": "RSA",
                    "e": number(numbers.e),
                    "n": number(numbers.n),
                }
            ]
        }, headers

    monkeypatch.setattr(google_login, "provider_json", provider)
    yield claims, calls, token
    cache.delete(google_login.JWKS_CACHE_KEY)


@pytest.mark.parametrize(
    ("control", "age", "expected"),
    [
        ("public, max-age=120", "20", 100),
        ("max-age=120, s-maxage=60", "20", 40),
        ("max-age=120", "120", 0),
        ("max-age=120, no-store", "0", 0),
        ("max-age=120, no-cache", "0", 0),
        ("max-age=120, private", "0", 0),
        ("max-age=120, max-age=240", "0", 0),
        ("public", "0", 0),
    ],
)
def test_google_key_cache_follows_provider_freshness(control, age, expected):
    headers = Message()
    headers["Cache-Control"] = control
    headers["Age"] = age
    assert google_login.jwks_ttl(headers) == expected


def test_google_key_cache_accounts_for_date_and_download_time(monkeypatch):
    monkeypatch.setattr(time, "time", lambda: 10_000)
    headers = Message()
    headers["Cache-Control"] = "public, max-age=120"
    headers["Date"] = formatdate(9_950, usegmt=True)
    headers["Age"] = "20"
    assert google_login.jwks_ttl(headers, elapsed=8) == 70
    headers.replace_header("Age", "55")
    assert google_login.jwks_ttl(headers, elapsed=8) == 57


def test_google_key_cache_refreshes_on_rotation_and_fails_closed_after_expiration(
    google, monkeypatch
):
    provider = google_login.provider_json
    calls = []

    def rotated(url):
        calls.append(url)
        result, headers = provider(url)
        result["keys"][0]["kid"] = "rotated"
        headers.replace_header("Cache-Control", "max-age=1")
        return result, headers

    assert google_login.verify_token(google[2](), "nonce")["subject"] == "google-owner-001"
    monkeypatch.setattr(google_login, "provider_json", rotated)
    google_login.signing_key({"alg": "RS256", "kid": "test"})
    assert calls == []
    google_login.signing_key({"alg": "RS256", "kid": "rotated"})
    assert calls == [google_login.CERTS_URL]
    assert set(cache.get(google_login.JWKS_CACHE_KEY)) == {"rotated"}
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now + 2)
    assert cache.get(google_login.JWKS_CACHE_KEY) is None


@pytest.mark.parametrize(
    "payload", [b"malformed JSON", b"[]", b"{}", b'{"keys":[null]}', b'{"keys":[]}']
)
def test_google_rejects_unexpected_key_responses(monkeypatch, payload):
    class Reply(BytesIO):
        headers = Message()

    class Opener:
        def open(self, request, timeout):
            assert request.full_url == google_login.CERTS_URL
            assert timeout == 8
            return Reply(payload)

    cache.delete(google_login.JWKS_CACHE_KEY)
    monkeypatch.setattr(google_login, "build_opener", lambda *handlers: Opener())
    with pytest.raises(google_login.GoogleProviderError):
        google_login.fetch_signing_keys()
    assert cache.get(google_login.JWKS_CACHE_KEY) is None


def test_google_preserves_a_configured_unreachable_proxy(monkeypatch):
    monkeypatch.setattr("urllib.request.getproxies", lambda: {"https": "http://127.0.0.1:9"})
    monkeypatch.setattr("urllib.request.proxy_bypass", lambda host: False)

    def refused(address, *args, **kwargs):
        assert address == ("127.0.0.1", 9)
        raise ConnectionRefusedError()

    monkeypatch.setattr("socket.create_connection", refused)
    with pytest.raises(google_login.GoogleProviderError) as captured:
        google_login.fetch_signing_keys()
    assert isinstance(captured.value.__cause__, URLError)
    assert isinstance(captured.value.__cause__.reason, ConnectionRefusedError)


def post(client, url, value, **headers):
    csrf = client.get("/api/v1/csrf/").json()["csrf_token"]
    return client.post(
        url, value, content_type="application/json", HTTP_X_CSRFTOKEN=csrf, **headers
    )


def start(client, provider, intent, **fields):
    response = post(client, ROOT, {"intent": intent, **fields})
    assert response.status_code == 200
    parsed = urlsplit(response.json()["url"])
    assert parsed.scheme == "https" and parsed.netloc == "accounts.google.com"
    params = {key: values[0] for key, values in parse_qs(parsed.query).items()}
    provider[0]["nonce"] = params["nonce"]
    return params


@pytest.mark.parametrize(
    "invalid",
    [
        {"aud": "foreign-client"},
        {"iss": "https://example.com"},
        {"nonce": "wrong"},
        {"exp": 1},
        {"email_verified": False},
        {"sub": ""},
    ],
)
def test_id_token_claims_are_verified(google, invalid):
    assert google_login.verify_token(google[2](), "nonce")["subject"] == "google-owner-001"
    with pytest.raises((ValueError, ValidationError)):
        google_login.verify_token(google[2](invalid), "nonce")


@pytest.mark.django_db
def test_google_signup_requires_state_pkce_profile_and_acceptance(google):
    client = Client(enforce_csrf_checks=True)
    assert (
        client.post(ROOT, {"intent": "signup"}, content_type="application/json").status_code == 403
    )
    params = start(client, google, "signup")
    assert params["code_challenge_method"] == "S256"
    assert (
        client.get(ROOT + "callback/", {"state": "wrong", "code": "test"}).url
        == "/login?google=error"
    )
    assert not google[1]
    callback = client.get(ROOT + "callback/", {"state": params["state"], "code": "test"})
    assert callback.url == "/cadastro?google=profile"
    verifier = google[1][-1]["code_verifier"]
    assert params["code_challenge"] == b64(hashlib.sha256(verifier.encode()).digest())
    assert not OwnerRegistration.objects.exists()
    assert client.get(ROOT + "resume/").json()["profile"]["email"] == "dona@example.test"
    assert (
        client.get(ROOT + "callback/", {"state": params["state"], "code": "test"}).url
        == "/login?google=error"
    )
    profile = {"name": "Ana Silva", "phone": "11999999999", "accepted": False}
    assert post(client, ROOT + "resume/", profile).status_code == 400
    result = post(client, ROOT + "resume/", {**profile, "accepted": True})
    assert result.status_code == 201 and result.json()["needs_company"]
    owner = GoogleIdentity.objects.get().owner
    assert (
        owner.verified_at
        and owner.terms_version == "test-terms"
        and not owner.user.has_usable_password()
    )
    assert post(client, ROOT + "resume/", {**profile, "accepted": True}).status_code == 403


@pytest.mark.django_db
def test_existing_email_is_linked_only_after_password_authentication(identity_data, google):
    unit, staff, _, _, password = identity_data
    owner = OwnerRegistration.objects.create(
        user=staff.user,
        company=unit.company,
        email="dona@example.test",
        name="Ana Silva",
        phone="11999999999",
        terms_version="test",
        privacy_version="test",
        verified_at=timezone.now(),
    )
    client = Client(enforce_csrf_checks=True)
    params = start(client, google, "login")
    assert (
        client.get(ROOT + "callback/", {"state": params["state"], "code": "test"}).url
        == "/login?google=account"
    )
    assert not GoogleIdentity.objects.exists()
    assert post(client, ROOT, {"intent": "link", "password": password}).status_code == 403
    assert (
        post(
            client, "/api/v1/auth/login/", {"email": owner.email, "password": password}
        ).status_code
        == 200
    )
    assert post(client, ROOT, {"intent": "link", "password": password + "x"}).status_code == 401
    params = start(client, google, "link", password=password)
    assert (
        client.get(ROOT + "callback/", {"state": params["state"], "code": "test"}).url
        == "/admin?google=linked"
    )
    assert GoogleIdentity.objects.get().owner_id == owner.pk
    client = Client(enforce_csrf_checks=True)
    params = start(client, google, "login")
    assert (
        client.get(ROOT + "callback/", {"state": params["state"], "code": "test"}).url
        == "/login?google=resume"
    )
    assert client.get(ROOT + "resume/").json()["staff"]["id"] == str(staff.pk)


@pytest.mark.django_db
def test_non_authoritative_google_email_requires_traditional_signup(google):
    client = Client(enforce_csrf_checks=True)
    google[0].pop("hd")
    params = start(client, google, "signup")
    response = client.get(ROOT + "callback/", {"state": params["state"], "code": "test"})
    assert response.url == "/cadastro?google=email-first"
    assert not OwnerRegistration.objects.exists()


def gis_start(client, intent="login", **fields):
    response = post(client, ROOT + "challenge/", {"intent": intent, **fields}, HTTP_ORIGIN=ORIGIN)
    assert response.status_code == 200, response.json()
    assert response["Cache-Control"] == "no-store"
    return response.json()


def gis_submit(client, nonce, credential):
    return post(
        client, ROOT + "credential/", {"nonce": nonce, "credential": credential}, HTTP_ORIGIN=ORIGIN
    )


@pytest.mark.django_db
def test_gis_activation_creates_owner_only_after_valid_invitation(google, settings):
    from apps.billing.models import ActivationCode
    from tests.test_activation_codes import generate, operator, registration

    settings.REGISTRATION_MODE = "ACTIVATION_CODE"
    settings.SAAS_SELF_SERVICE_ENABLED = False
    invite = generate(operator())[0]
    client = Client(enforce_csrf_checks=True)
    nonce = gis_start(client, "signup")["nonce"]
    credential = google[2]({"nonce": nonce})
    response = gis_submit(client, nonce, credential)
    assert response.status_code == 200 and response.json()["next"] == "/cadastro?google=profile"
    profile = client.get(ROOT + "resume/").json()["profile"]
    assert profile["email"] == "dona@example.test"
    assert not OwnerRegistration.objects.exists()
    company = registration(invite["code"])["company"]
    body = {"company": company, "accepted": True}
    assert post(client, ROOT + "resume/", body).status_code == 400
    assert post(client, ROOT + "resume/", {**body, "activation_code": "TS-AAAA-BBBB-CCCC-DDDD"}).status_code == 400
    assert post(client, ROOT + "resume/", {**body, "activation_code": invite["code"], "email": "other@example.test"}).status_code == 400
    assert not OwnerRegistration.objects.exists()
    body["activation_code"] = invite["code"]
    assert post(Client(enforce_csrf_checks=True), ROOT + "resume/", body).status_code == 403
    result = post(client, ROOT + "resume/", body)
    assert result.status_code == 201, result.content
    owner = GoogleIdentity.objects.get().owner
    assert owner.verified_at and owner.company.units.get().name == "Centro"
    assert not owner.user.has_usable_password()
    assert ActivationCode.objects.get().used_by_id == owner.user_id
    assert post(client, ROOT + "resume/", body).status_code == 403


@pytest.mark.django_db
@pytest.mark.parametrize("method", ["CARD", "PIX", "PIX_OFFER"])
def test_gis_signup_reaches_company_plans_and_checkout(google, settings, monkeypatch, method):
    settings.GOOGLE_OAUTH_CLIENT_SECRET = ""
    client = Client(enforce_csrf_checks=True)
    assert client.get(ROOT + "challenge/").json()["available"]
    assert not client.get(ROOT).json()["available"]
    session = gis_start(client, "signup")
    assert session["client_id"] == settings.GOOGLE_OAUTH_CLIENT_ID
    before = client.cookies[settings.SESSION_COOKIE_NAME].value
    token = google[2]({"nonce": session["nonce"]})
    result = gis_submit(client, session["nonce"], token)
    assert result.json() == {"next": "/cadastro?google=profile"}
    assert result["Cache-Control"] == "no-store"
    assert client.cookies[settings.SESSION_COOKIE_NAME].value != before
    assert client.get(ROOT + "resume/").json()["profile"] == {
        "email": "dona@example.test",
        "name": "Ana Silva",
    }
    assert not OwnerRegistration.objects.exists()
    assert post(client, ROOT + "resume/", {**PROFILE, "accepted": False}).status_code == 400
    assert post(client, ROOT + "resume/", {"accepted": True}).json() == {"needs_company": True}
    identity = GoogleIdentity.objects.get()
    assert identity.provider_email == identity.owner.email and identity.last_authenticated_at
    assert not identity.owner.user.has_usable_password()
    assert not Subscription.objects.exists()
    assert client.get("/api/v1/billing/plans/").status_code in {401, 403}
    assert client.get("/api/v1/onboarding/company/").json() == {
        "owner_name": "Ana Silva",
        "phone": "",
    }
    company = post(
        client,
        "/api/v1/onboarding/company/",
        {
            "owner_name": "Ana Silva Editada",
            "phone": "11912341234",
            "name": "Cafeteria",
            "unit_name": "Centro",
            "city": "São Paulo",
            "state": "SP",
            "mode": "TABLE",
            "tables": 2,
        },
    )
    assert company.status_code in {200, 201}
    assert company.json()["staff"]["name"] == "Ana Silva Editada"
    assert company.json()["financial_access"] is False
    assert client.get("/api/v1/billing/plans/").status_code == 200
    assert client.get("/api/v1/billing/subscription/").json()["subscription"] is None
    assert not Subscription.objects.exists()
    settings.ASAAS_ENVIRONMENT = "sandbox"
    settings.ASAAS_API_URL = asaas.BASE
    settings.ASAAS_API_KEY = "$aact_hmlg_" + secrets.token_hex(14)
    settings.ASAAS_WEBHOOK_TOKEN = secrets.token_urlsafe(32)
    settings.ASAAS_PIX_OFFER_ENABLED = True
    sent = []

    def sandbox(verb, path, body=None, **query):
        if path == "/customers":
            return {"data": []} if verb == "GET" else {"id": "cus_fixture"}
        assert verb == "POST"
        sent.append((path, body))
        return {"id": "checkout_fixture" if path == "/checkouts" else "sub_fixture"}

    monkeypatch.setattr(asaas, "api", sandbox)
    choice = {"plan": "ESSENTIAL", "method": method, "extra_blocks": 0}
    if method != "CARD":
        choice["tax_id"] = "12345678901"
    checkout = post(client, "/api/v1/billing/checkouts/", choice)
    assert checkout.status_code in {200, 201}, checkout.json()
    assert Subscription.objects.get().status == "PENDING_PAYMENT"
    path, payload = sent[0]
    if method == "CARD":
        assert path == "/checkouts" and payload["billingTypes"] == ["CREDIT_CARD"]
    else:
        assert path == "/subscriptions"
        assert payload["pixAutomaticAuthorizationMode"] == (
            "OPTIONAL" if method == "PIX_OFFER" else "DISABLED"
        )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "kind", ["malformed", "invalid-signature", "expired", "audience", "unverified", "wrong-nonce"]
)
def test_gis_rejects_invalid_credentials(google, kind):
    client = Client(enforce_csrf_checks=True)
    nonce = gis_start(client, "signup")["nonce"]
    claims = {
        "expired": {"exp": 1},
        "audience": {"aud": "wrong-client"},
        "unverified": {"email_verified": False},
        "wrong-nonce": {"nonce": "wrong"},
    }.get(kind, {})
    token = google[2]({"nonce": nonce, **claims})
    if kind == "malformed":
        token = "not a JWT"
    if kind == "invalid-signature":
        header, payload, signature = token.split(".")
        token = f"{header}.{payload}.{'A' if signature[0] != 'A' else 'B'}{signature[1:]}"
    rejected = gis_submit(client, nonce, token)
    assert rejected.status_code == (400 if kind == "malformed" else 401)
    assert not GoogleCredentialChallenge.objects.filter(used_at__isnull=False).exists()
    assert not GoogleIdentity.objects.exists()


@pytest.mark.django_db
def test_gis_csrf_session_binding_replay_and_provider_failure(google, monkeypatch, caplog):
    client = Client(enforce_csrf_checks=True)
    assert client.post(ROOT + "challenge/", {"intent": "signup"}).status_code == 403
    nonce = gis_start(client, "signup")["nonce"]
    token = google[2]({"nonce": nonce})
    assert (
        client.post(ROOT + "credential/", {"nonce": nonce, "credential": token}).status_code == 403
    )
    payload = {"nonce": nonce, "credential": token}
    assert (
        post(
            client, ROOT + "credential/", payload, HTTP_ORIGIN="http://another-origin.example"
        ).status_code
        == 403
    )
    other_browser = Client(enforce_csrf_checks=True)
    gis_start(other_browser, "signup")
    assert gis_submit(other_browser, nonce, token).status_code == 401
    with monkeypatch.context() as patch:

        def unreachable(*args):
            raise google_login.GoogleProviderError("google_jwks") from URLError(
                ConnectionRefusedError("details must stay private")
            )

        patch.setattr(google_login, "provider_json", unreachable)
        response = gis_submit(client, nonce, token)
        assert response.status_code == 503
        record = next(
            r for r in caplog.records if r.getMessage() == "google_verification_unavailable"
        )
        assert record.request_id == response["X-Request-ID"]
        assert record.endpoint == "google_jwks"
        assert record.error_type == "ConnectionRefusedError"
        assert "details must stay private" not in caplog.text
    assert not GoogleCredentialChallenge.objects.filter(used_at__isnull=False).exists()
    assert gis_submit(client, nonce, token).json()["next"] == "/cadastro?google=profile"
    assert gis_submit(client, nonce, token).status_code == 401
    assert not GoogleIdentity.objects.exists()


@pytest.mark.django_db
def test_gis_requires_reauthentication_for_link_and_rejects_conflicts(identity_data, google):
    unit, staff, _, _, password = identity_data
    owner = OwnerRegistration.objects.create(
        user=staff.user,
        company=unit.company,
        email="dona@example.test",
        verified_at=timezone.now(),
        terms_version="test",
        privacy_version="test",
    )
    client = Client(enforce_csrf_checks=True)
    nonce = gis_start(client)["nonce"]
    assert (
        gis_submit(client, nonce, google[2]({"nonce": nonce})).json()["next"]
        == "/login?google=account"
    )
    assert not GoogleIdentity.objects.exists()
    payload = {"intent": "link", "password": password}
    assert post(client, ROOT + "challenge/", payload, HTTP_ORIGIN=ORIGIN).status_code == 403
    assert (
        post(
            client, "/api/v1/auth/login/", {"email": owner.email, "password": password}
        ).status_code
        == 200
    )
    assert (
        post(
            client, ROOT + "challenge/", {**payload, "password": "wrong"}, HTTP_ORIGIN=ORIGIN
        ).status_code
        == 401
    )

    other = OwnerRegistration.objects.create(
        user=google_login.User.objects.create_user(username="another", email="outra@example.test"),
        email="outra@example.test",
    )
    GoogleIdentity.objects.create(owner=other, subject="already-linked")
    nonce = gis_start(client, "link", password=password)["nonce"]
    assert (
        gis_submit(client, nonce, google[2]({"nonce": nonce, "sub": "already-linked"})).json()[
            "next"
        ]
        == "/admin?google=link-error"
    )
    nonce = gis_start(client, "link", password=password)["nonce"]
    assert (
        gis_submit(
            client, nonce, google[2]({"nonce": nonce, "email": "outra@example.test"})
        ).json()["next"]
        == "/admin?google=link-error"
    )
    nonce = gis_start(client, "link", password=password)["nonce"]
    assert (
        gis_submit(client, nonce, google[2]({"nonce": nonce})).json()["next"]
        == "/admin?google=linked"
    )
    assert GoogleIdentity.objects.get(subject="google-owner-001").owner_id == owner.pk
    assert GoogleIdentity.objects.get(subject="already-linked").owner_id == other.pk


@pytest.mark.django_db
@pytest.mark.parametrize("status", ["ACTIVE", "PENDING_PAYMENT", "PAST_DUE", None])
def test_gis_login_preserves_context_and_billing_state(identity_data, google, settings, status):
    unit, staff, _, _, _ = identity_data
    owner = OwnerRegistration.objects.create(
        user=staff.user,
        company=unit.company,
        email="dona@example.test",
        verified_at=timezone.now(),
    )
    second = unit.company.units.exclude(pk=unit.pk).get()
    second_role = Role.objects.get(unit=second, name="OWNER")
    second_staff = Staff.objects.create(
        unit=second, user=staff.user, role=second_role, name="Ana Silva", login_code="ana"
    )
    second_staff.permissions.set(second_role.suggested_permissions.all())
    GoogleIdentity.objects.create(owner=owner, subject="google-owner-001")
    if status:
        plan = Plan.objects.get(code="ESSENTIAL")
        Subscription.objects.create(
            company=unit.company, plan=plan, method="PIX", monthly_cents=15990, status=status
        )
    snapshots = list(Subscription.objects.values())
    client = Client(enforce_csrf_checks=True)
    nonce = gis_start(client)["nonce"]
    before = client.cookies[settings.SESSION_COOKIE_NAME].value
    token = google[2]({"nonce": nonce, "email": "renamed@example.test"})
    assert gis_submit(client, nonce, token).json()["next"] == "/login?google=resume"
    assert client.cookies[settings.SESSION_COOKIE_NAME].value != before
    assert client.get(ROOT + "resume/").json()["staff"]["id"] in {
        str(staff.pk),
        str(second_staff.pk),
    }
    assert {item["unit"] for item in client.get("/api/v1/auth/contexts/").json()} == {
        unit.name,
        second.name,
    }
    selected = post(client, "/api/v1/auth/contexts/", {"id": str(second_staff.pk)})
    assert selected.status_code == 200
    assert selected.json()["unit_id"] == str(second.pk)
    assert client.get("/api/v1/billing/subscription/").status_code == 200
    assert list(Subscription.objects.values()) == snapshots
    owner.refresh_from_db()
    assert owner.email == "dona@example.test"


@pytest.mark.django_db
def test_gis_login_accepts_owners_with_existing_mfa(identity_data, google):
    unit, staff, _, _, _ = identity_data
    owner = OwnerRegistration.objects.create(
        user=staff.user,
        company=unit.company,
        email="dona@example.test",
        verified_at=timezone.now(),
    )
    GoogleIdentity.objects.create(owner=owner, subject="google-owner-001")
    factor = MfaCredential.objects.create(user=staff.user, confirmed_at=timezone.now())
    client = Client(enforce_csrf_checks=True)
    nonce = gis_start(client)["nonce"]
    assert (
        gis_submit(client, nonce, google[2]({"nonce": nonce})).json()["next"]
        == "/login?google=resume"
    )
    assert client.get(ROOT + "resume/").json()["staff"]["id"] == str(staff.pk)
    assert client.get("/api/v1/billing/subscription/").status_code == 200
    assert MfaCredential.objects.get(pk=factor.pk).confirmed_at == factor.confirmed_at


@pytest.mark.django_db(transaction=True)
def test_gis_concurrent_completion_creates_one_owner(google):
    browsers = [Client(enforce_csrf_checks=True) for _ in range(2)]
    for browser in browsers:
        nonce = gis_start(browser, "signup")["nonce"]
        assert (
            gis_submit(browser, nonce, google[2]({"nonce": nonce})).json()["next"]
            == "/cadastro?google=profile"
        )

    ready = Barrier(2, timeout=25)

    def accept(browser):
        try:
            ready.wait()
            return post(browser, ROOT + "resume/", PROFILE).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(accept, browsers)) == [201, 400]
    assert OwnerRegistration.objects.count() == GoogleIdentity.objects.count() == 1
