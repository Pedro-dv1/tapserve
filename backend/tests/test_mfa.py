"""Regression coverage for historical Authenticator data after its removal."""

import secrets
from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from apps.access.services import cipher
from apps.identity.models import MfaChallenge, MfaCredential, PlatformOperator
from tests.test_identity import post_with_csrf

pytestmark = pytest.mark.django_db


def abandoned_challenge(client, user, realm, *, staff=None):
    factor = MfaCredential.objects.create(
        user=user,
        confirmed_at=timezone.now(),
        secret_ciphertext=cipher().encrypt(secrets.token_bytes(20)),
    )
    challenge = MfaChallenge.objects.create(
        user=user,
        realm=realm,
        staff=staff,
        credential_version=factor.version,
        staff_version=staff.credential_version if staff else None,
        password_digest=user.get_session_auth_hash(),
        expires_at=timezone.now() + timedelta(minutes=5),
    )
    session = client.session
    session["tapserve_mfa_challenge"] = str(challenge.pk)
    session["google_resume"] = {"created": int(timezone.now().timestamp())}
    session.set_expiry(300)
    session.save()
    return factor, challenge


@pytest.mark.parametrize("realm", ["staff", "platform"])
def test_abandoned_challenge_cannot_log_in_and_legacy_data_is_preserved(identity_data, realm):
    _, staff, _, _, password = identity_data
    client = Client(enforce_csrf_checks=True)
    if realm == "staff":
        user = staff.user
        login_path = "/api/v1/staff/password-login/"
        credentials = {"company": "company-a", "unit": "unit-a", "username": user.username}
    else:
        user = get_user_model().objects.create_user(username="platform", password=password)
        PlatformOperator.objects.create(user=user)
        login_path = "/api/v1/platform/login/"
        credentials = {"username": user.username}
    factor, challenge = abandoned_challenge(
        client, user, realm.upper(), staff=staff if realm == "staff" else None
    )
    session_key = client.session.session_key
    prefix = f"/api/v1/{realm}"

    assert client.get(f"{prefix}/me/").status_code == 401
    assert client.get(f"{prefix}/mfa/").status_code == 404
    assert post_with_csrf(client, f"{prefix}/mfa/challenge/", {"code": "123456"}).status_code == 404
    assert client.get("/api/v1/auth/google/resume/").status_code == 403
    assert client.get(f"{prefix}/me/").status_code == 401

    result = post_with_csrf(client, login_path, {**credentials, "password": password})
    assert result.status_code == 200
    assert result.json() == client.get(f"{prefix}/me/").json()
    assert client.session.session_key != session_key
    assert "tapserve_mfa_challenge" not in client.session
    assert "tapserve_mfa_version" not in client.session
    assert post_with_csrf(client, f"{prefix}/logout/", {}).status_code == 204
    assert client.get(f"{prefix}/me/").status_code == 401
    assert MfaCredential.objects.get(pk=factor.pk).secret_ciphertext == factor.secret_ciphertext
    assert MfaChallenge.objects.get(pk=challenge.pk).used_at is None
