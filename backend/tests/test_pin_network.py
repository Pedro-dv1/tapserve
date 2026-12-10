import pytest
from django.test import Client, RequestFactory, override_settings
from rest_framework.exceptions import PermissionDenied

from common.network import client_address


def test_forwarded_client_address_requires_explicit_proxy_trust():
    factory = RequestFactory()
    request = factory.get(
        "/",
        REMOTE_ADDR="198.51.100.10",
        HTTP_X_TAPSERVE_CLIENT_IP="127.0.0.1",
        HTTP_X_FORWARDED_FOR="127.0.0.1",
    )
    assert client_address(request) == "198.51.100.10"
    with override_settings(TRUSTED_PROXY_NETWORKS=["198.51.100.10/32"]):
        assert client_address(request) == "127.0.0.1"
        for value in ("", "bad", "127.0.0.1,198.51.100.10"):
            request.META["HTTP_X_TAPSERVE_CLIENT_IP"] = value
            with pytest.raises(PermissionDenied):
                client_address(request)


@override_settings(AUTHENTICATION_REQUIRE_HTTPS=True, TRUSTED_PROXY_NETWORKS=["127.0.0.1/32"])
def test_pin_login_from_public_address_requires_https(identity_data):
    client = Client(
        enforce_csrf_checks=True,
        REMOTE_ADDR="127.0.0.1",
        HTTP_X_TAPSERVE_CLIENT_IP="198.51.100.10",
        HTTP_REFERER="https://testserver/staff/login",
    )
    token = client.get("/api/v1/csrf/", secure=True).json()["csrf_token"]
    path = "/api/v1/staff/login/"
    payload = {"company": "company-a", "unit": "unit-a", "login_code": "waiter", "pin": "123456"}
    headers = {"content_type": "application/json", "HTTP_X_CSRFTOKEN": token}

    assert client.post(path, payload, **headers).status_code == 403
    response = client.post(path, payload, secure=True, **headers)
    assert response.status_code == 200, response.content
    assert response.json()["staff"]["id"] == str(identity_data[2].id)
