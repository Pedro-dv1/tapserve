from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403
from .base import (
    ALLOWED_HOSTS,
    ASAAS_ENVIRONMENT,
    CSRF_TRUSTED_ORIGINS,
    DATABASES,
    MELHOR_ENVIO_CLIENT_ID,
    MELHOR_ENVIO_ENVIRONMENT,
    PUBLIC_APP_ORIGIN,
    REGISTRATION_MODE,
    TAPSERVE_DIGITAL_PILOT_ENABLED,
    TAPSERVE_PHYSICAL_CHECKOUT_ENABLED,
    TAPSERVE_TOKEN_KEYS,
    env,
)

if REGISTRATION_MODE == "COMMERCIAL" and TAPSERVE_DIGITAL_PILOT_ENABLED:
    raise ImproperlyConfigured("Digital pilot requires a separate Asaas Sandbox deployment")

if REGISTRATION_MODE == "COMMERCIAL" and TAPSERVE_PHYSICAL_CHECKOUT_ENABLED and (
    ASAAS_ENVIRONMENT != "production"
    or (MELHOR_ENVIO_CLIENT_ID and MELHOR_ENVIO_ENVIRONMENT != "production")
):
    raise ImproperlyConfigured("Production commercial checkout requires production providers")

if not ALLOWED_HOSTS or any(
    host in {"*", "localhost", "127.0.0.1"} or host.startswith(".") for host in ALLOWED_HOSTS
):
    raise ImproperlyConfigured("Production requires explicit non-wildcard public hosts")
if not CSRF_TRUSTED_ORIGINS or any(
    not origin.startswith("https://") or "*" in origin for origin in CSRF_TRUSTED_ORIGINS
):
    raise ImproperlyConfigured("Production requires explicit HTTPS CSRF origins")
if env.bool("DJANGO_DEBUG", default=False):
    raise ImproperlyConfigured("Production cannot enable DJANGO_DEBUG")
origin = urlsplit(PUBLIC_APP_ORIGIN)
if (
    not TAPSERVE_TOKEN_KEYS
    or origin.scheme != "https"
    or not origin.netloc
    or origin.hostname in {"localhost", "127.0.0.1", "::1"}
    or origin.path
    or origin.query
    or origin.fragment
    or origin.username
    or origin.password
):
    raise ImproperlyConfigured(
        "Production requires independent token keys and an explicit public HTTPS app origin"
    )
DATABASES["default"]["OPTIONS"]["sslmode"] = "verify-full"
media_root = env("TAPSERVE_MEDIA_ROOT", default="")
if media_root and (not Path(media_root).is_absolute() or Path(media_root).parent == Path(media_root)):
    raise ImproperlyConfigured("Production media requires an absolute, dedicated directory")
STORAGES = {
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
if media_root:
    STORAGES["default"] = {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {
            "location": media_root,
            "file_permissions_mode": 0o600,
            "directory_permissions_mode": 0o700,
        },
    }
else:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env("TAPSERVE_MEDIA_BUCKET"),
            "region_name": env("TAPSERVE_MEDIA_REGION"),
            "default_acl": None,
            "querystring_auth": True,
            "file_overwrite": False,
            "object_parameters": {
                "CacheControl": "private, no-store",
                "ServerSideEncryption": "AES256",
            },
        },
    }
DATABASES["default"]["OPTIONS"]["sslrootcert"] = env("POSTGRES_SSL_ROOT_CERT")
SESSION_COOKIE_NAME = "__Host-tapserve-session"
CSRF_COOKIE_NAME = "__Host-tapserve-csrf"
DEVICE_COOKIE_NAME = "__Host-tapserve-device"
BROWSER_COOKIE_NAME = "__Host-tapserve-browser"
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = False
# Trust SECURE_PROXY_SSL_HEADER only after a deployment verifies overwritten headers.
