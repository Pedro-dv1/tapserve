from functools import wraps

from django.conf import settings
from django.http import JsonResponse
from django.urls import path


def activation_code_mode() -> bool:
    return settings.REGISTRATION_MODE == "ACTIVATION_CODE"


def commercial_only(view):
    @wraps(view)
    def guarded(*args, **kwargs):
        if activation_code_mode():
            return JsonResponse({"detail": "Recurso indisponível."}, status=404)
        return view(*args, **kwargs)

    return guarded


def commercial_path(route, view):
    return path(route, commercial_only(view))
