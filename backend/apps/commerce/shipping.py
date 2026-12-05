"""Melhor Envio API, with a single TapServe sender account per deployment."""

import base64
import hashlib
import hmac
import json
import re
import uuid
from datetime import timedelta
from http.client import HTTPException
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener

from django.conf import settings
from django.db import DatabaseError, transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework.exceptions import APIException, ValidationError

from apps.access.services import cipher
from apps.billing.asaas import NoRedirects
from apps.billing.reconcile import provider_cents

from .models import ShippingConnection, ShippingEvent

ORIGINS = {
    "sandbox": "https://sandbox.melhorenvio.com.br",
    "production": "https://melhorenvio.com.br",
}
CALLBACK = "/api/v1/platform/commerce/melhor-envio/callback/"
SCOPES = (
    "cart-write orders-read shipping-calculate shipping-checkout shipping-generate "
    "shipping-print shipping-cancel"
)
API = "/api/v2/me"
MAX_BODY = 64 * 1024


class ShippingUnavailable(APIException):
    status_code = 503
    default_detail = "O Melhor Envio está indisponível ou ainda precisa ser autorizado."


class ShippingRejected(APIException):
    status_code = 422
    default_detail = "O Melhor Envio recusou a operação. Confira os dados e a conta do remetente."

    def __init__(self, provider_status):
        self.provider_status = provider_status
        super().__init__()


def configured():
    uri = settings.MELHOR_ENVIO_REDIRECT_URI
    return bool(
        settings.MELHOR_ENVIO_ENVIRONMENT in ORIGINS
        and (
            settings.SETTINGS_MODULE != "config.settings.prod"
            or settings.MELHOR_ENVIO_ENVIRONMENT == "production"
        )
        and settings.MELHOR_ENVIO_CLIENT_ID
        and settings.MELHOR_ENVIO_CLIENT_SECRET
        and settings.MELHOR_ENVIO_CONTACT_EMAIL
        and uri == settings.PUBLIC_APP_ORIGIN + CALLBACK
        and urlsplit(uri).scheme == "https"
    )


def connection():
    return ShippingConnection.objects.filter(
        environment=settings.MELHOR_ENVIO_ENVIRONMENT,
        client_id=settings.MELHOR_ENVIO_CLIENT_ID,
    )


def connected():
    return configured() and connection().exists()


def authorization_url(state):
    if not configured():
        raise ShippingUnavailable()
    return (
        ORIGINS[settings.MELHOR_ENVIO_ENVIRONMENT]
        + "/oauth/authorize?"
        + urlencode(
            {
                "client_id": settings.MELHOR_ENVIO_CLIENT_ID,
                "redirect_uri": settings.MELHOR_ENVIO_REDIRECT_URI,
                "response_type": "code",
                "scope": SCOPES,
                "state": state,
            }
        )
    )


def transport(method, path, body=None, *, token=""):
    if not configured():
        raise ShippingUnavailable()
    req = Request(  # noqa: S310 - fixed provider origins and internal paths.
        ORIGINS[settings.MELHOR_ENVIO_ENVIRONMENT] + path,
        data=json.dumps(body, allow_nan=False).encode() if body is not None else None,
        method=method,
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"TapServe ({settings.MELHOR_ENVIO_CONTACT_EMAIL})",
            **({"Authorization": "Bearer " + token} if token else {}),
        },
    )
    try:
        with build_opener(NoRedirects).open(req, timeout=8) as response:
            raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ShippingUnavailable()
            return json.loads(raw) if raw else {}
    except HTTPError as exc:
        if exc.code in {400, 401, 402, 403, 404, 422}:
            raise ShippingRejected(exc.code) from None
        raise ShippingUnavailable() from None
    except (OSError, HTTPException, ValueError):
        raise ShippingUnavailable() from None


def token_fields(**grant):
    reply = transport(
        "POST",
        "/oauth/token",
        {
            "client_id": settings.MELHOR_ENVIO_CLIENT_ID,
            "client_secret": settings.MELHOR_ENVIO_CLIENT_SECRET,
            **grant,
        },
    )
    try:
        if reply["token_type"].lower() != "bearer" or not 1 <= reply["expires_in"] <= 2_592_000:
            raise ValueError()
        return {
            "client_id": settings.MELHOR_ENVIO_CLIENT_ID,
            "access": cipher().encrypt(reply["access_token"].encode()),
            "refresh": cipher().encrypt(reply["refresh_token"].encode()),
            "expires_at": timezone.now() + timedelta(seconds=reply["expires_in"]),
        }
    except (AttributeError, KeyError, TypeError, ValueError):
        raise ShippingUnavailable() from None


def exchange_code(code):
    fields = token_fields(
        grant_type="authorization_code",
        code=code,
        redirect_uri=settings.MELHOR_ENVIO_REDIRECT_URI,
    )
    ShippingConnection.objects.update_or_create(
        environment=settings.MELHOR_ENVIO_ENVIRONMENT,
        defaults=fields,
    )


@transaction.atomic
def access_token(rejected=None):
    row = connection().select_for_update().first()
    if not row:
        raise ShippingUnavailable()
    token = cipher().decrypt(bytes(row.access)).decode()
    if token == rejected or row.expires_at <= timezone.now() + timedelta(minutes=5):
        fields = token_fields(
            grant_type="refresh_token",
            refresh_token=cipher().decrypt(bytes(row.refresh)).decode(),
        )
        for key, value in fields.items():
            setattr(row, key, value)
        row.save(update_fields=list(fields))
        token = cipher().decrypt(bytes(row.access)).decode()
    return token


def api(method, path, body=None):
    token = access_token()
    try:
        return transport(method, API + path, body, token=token)
    except ShippingRejected as exc:
        if exc.provider_status != 401:
            raise
        return transport(method, API + path, body, token=access_token(rejected=token))


def quotes(config, address, quantity):
    if (
        not connected()
        or not config.plate_cents
        or not (config.sender and config.package and config.services)
    ):
        raise ShippingUnavailable()
    box = config.package
    full, remainder = divmod(quantity, box["capacity"])
    if full + bool(remainder) > 25:
        raise ValidationError("A quantidade exige mais de 25 volumes para esta unidade.")
    groups = [(box["capacity"], full)] if full else []
    if remainder:
        groups.append((remainder, 1))
    combined: dict[int, dict[str, Any]] = {}
    for quantity_per_box, count in groups:
        options = {row["service"]: row for row in parcel_quotes(config, address, quantity_per_box)}
        if not combined:
            combined = {
                service: {
                    **row,
                    "cents": 0,
                    "days": 0,
                    "parcels": [],
                }
                for service, row in options.items()
            }
        for service in list(combined):
            if service not in options:
                del combined[service]
                continue
            row, option = combined[service], options[service]
            row["cents"] += count * option["cents"]
            row["days"] = max(row["days"], option["days"])
            row["parcels"].extend([{"quantity": quantity_per_box, "quote": option}] * count)
        if not combined:
            return []
    return list(combined.values())


def parcel_quotes(config, address, quantity):
    box = config.package
    volume = {
        "height": box["height"],
        "width": box["width"],
        "length": box["length"],
        "weight": (box["tare_grams"] + quantity * box["plate_grams"]) / 1000,
    }
    declared = quantity * config.plate_cents / 100
    rows = api(
        "POST",
        "/shipment/calculate",
        {
            "from": {"postal_code": config.sender["postal_code"]},
            "to": {"postal_code": address["postal_code"]},
            "volumes": [{**volume, "insurance": declared}],
            "options": {"receipt": False, "own_hand": False},
            "services": ",".join(map(str, config.services)),
        },
    )
    if not isinstance(rows, list):
        raise ShippingUnavailable()
    result = []
    for row in rows:
        try:
            if row.get("error") or row["id"] not in config.services:
                continue
            cents = provider_cents(row.get("custom_price") or row["price"])
            package = row.get("packages", [])
            if len(package) != 1:
                continue
            dimensions = package[0]["dimensions"]
            actual = {
                **{key: float(dimensions[key]) for key in ("height", "width", "length")},
                "weight": float(package[0]["weight"]),
            }
            if not all(0 < value <= 1000 for value in actual.values()):
                continue
            result.append(
                {
                    "service": row["id"],
                    "name": str(row["name"])[:100],
                    "cents": cents,
                    "days": int(row.get("custom_delivery_time") or row["delivery_time"]),
                    "volume": actual,
                    "sender": config.sender,
                    "environment": settings.MELHOR_ENVIO_ENVIRONMENT,
                    "client_id": settings.MELHOR_ENVIO_CLIENT_ID,
                    "package_config": box,
                    "agency": box.get("agency"),
                }
            )
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
            continue
    return result


@csrf_exempt
@require_POST
@never_cache
def webhook(request):
    if not configured() or (settings.AUTHENTICATION_REQUIRE_HTTPS and not request.is_secure()):
        return JsonResponse({}, status=403)
    if request.content_type != "application/json":
        return JsonResponse({}, status=415)
    try:
        body = request.read(MAX_BODY + 1)
        if len(body) > MAX_BODY:
            return JsonResponse({}, status=413)
        sign = base64.b64encode(
            hmac.digest(settings.MELHOR_ENVIO_CLIENT_SECRET.encode(), body, "sha256")
        )
        if not hmac.compare_digest(sign, request.headers.get("X-ME-Signature", "").encode()):
            return JsonResponse({}, status=403)
        payload = json.loads(body)
        kind = payload["event"]
        if not re.fullmatch(r"order\.[a-z-]{1,30}", kind):
            raise ValueError()
        row = payload["data"]
        identifier = uuid.UUID(row["id"])
        fingerprint = hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        ShippingEvent.objects.get_or_create(
            key=fingerprint,
            defaults={
                "resource_id": identifier,
                "kind": kind,
                "retry_at": timezone.now(),
            },
        )
    except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
        return JsonResponse({}, status=400)
    except DatabaseError:
        return JsonResponse({}, status=503)
    return JsonResponse({})
