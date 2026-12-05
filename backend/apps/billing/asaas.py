"""Asaas transport. Never follow redirects with the API credential."""

import json
import logging
import re
from decimal import Decimal
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from django.conf import settings
from rest_framework.exceptions import APIException

BASE = "https://api-sandbox.asaas.com/v3"
PRODUCTION_BASE = "https://api.asaas.com/v3"
RESOURCE_ID = re.compile(r"[a-zA-Z0-9_-]{1,100}")
logger = logging.getLogger("tapserve.billing")


class AsaasUnavailable(APIException):
    status_code = 503
    default_detail = "O Asaas está temporariamente indisponível."


class AsaasRejected(APIException):
    status_code = 422
    default_detail = "O Asaas recusou a solicitação. Confira os dados ou tente outra modalidade."

    def __init__(self, provider_status=400):
        self.provider_status = provider_status
        super().__init__()


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def configured():
    if settings.ASAAS_ENVIRONMENT == "production":
        return (
            settings.ASAAS_API_URL == PRODUCTION_BASE
            and settings.ASAAS_API_KEY.startswith("$aact_prod_")
            and settings.PUBLIC_APP_ORIGIN.startswith("https://")
        )
    return (
        settings.ASAAS_ENVIRONMENT == "sandbox"
        and settings.SETTINGS_MODULE != "config.settings.prod"
        and settings.ASAAS_API_URL in {BASE, "https://sandbox.asaas.com/api/v3"}
        and settings.ASAAS_API_KEY.startswith("$aact_hmlg_")
    )


def webhook_configured():
    token = settings.ASAAS_WEBHOOK_TOKEN
    return bool(token and token != settings.ASAAS_API_KEY)


def resource(value):
    if not isinstance(value, str) or not RESOURCE_ID.fullmatch(value):
        raise ValueError("invalid_provider_id")
    return value


def money(cents):
    return Decimal(cents).scaleb(-2)


def json_body(fields):
    # The two provider amount fields are JSON numbers, serialized exactly from cents.
    return (
        "{"
        + ",".join(
            json.dumps(name)
            + ":"
            + (
                format(value, "f")
                if isinstance(value, Decimal)
                else "[" + ",".join(json_body(item) for item in value) + "]"
                if name == "items"
                else json.dumps(value, allow_nan=False)
            )
            for name, value in fields.items()
        )
        + "}"
    )


def api(method, path, payload=None, *, timeout=8, **query):
    if not configured():
        raise AsaasUnavailable()
    request = Request(  # noqa: S310 - origin is fixed and paths use validated resource IDs.
        (PRODUCTION_BASE if settings.ASAAS_ENVIRONMENT == "production" else BASE)
        + path + ("?" + urlencode(query) if query else ""),
        data=json_body(payload).encode() if payload is not None else None,
        method=method,
        headers={
            "access_token": settings.ASAAS_API_KEY,
            "User-Agent": "TapServe/1",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
    )
    try:
        with build_opener(NoRedirects).open(request, timeout=timeout) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise AsaasUnavailable()
            data = json.loads(raw, parse_float=Decimal) if raw else {}
            if not isinstance(data, dict):
                raise AsaasUnavailable()
            return data
    except HTTPError as error:
        logger.warning(
            "billing_provider_http_error", extra={"method": method, "status": error.code}
        )
        if error.code in {400, 404, 422}:
            raise AsaasRejected(error.code) from None
        raise AsaasUnavailable() from None
    except (OSError, HTTPException, ValueError) as error:
        logger.warning(
            "billing_provider_transport_error",
            extra={"method": method, "error_type": type(getattr(error, "reason", error)).__name__},
        )
        raise AsaasUnavailable() from None


def hosted_checkout(external_id):
    host = "asaas.com" if settings.ASAAS_ENVIRONMENT == "production" else "sandbox.asaas.com"
    return f"https://{host}/checkoutSession/show?" + urlencode(
        {"id": resource(external_id)}
    )


def hosted_document(value):
    if not isinstance(value, str) or len(value) > 500:
        return ""
    try:
        parsed = urlsplit(value)
        if parsed.scheme == "https" and parsed.netloc in {
            "sandbox.asaas.com",
            "api-sandbox.asaas.com",
            "www.asaas.com",
            "asaas.com",
        }:
            return value
    except ValueError:
        pass
    return ""
