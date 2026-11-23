"""Interactive, idempotent first-unit setup without printing credentials."""

import getpass
import re

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_slug
from django.db import transaction

from apps.identity.permissions import ROLE_DEFAULTS
from apps.identity.provisioning import provision_first_unit


class Command(BaseCommand):
    help = "Configure company/unit and strong owner; prompts hide the password and individual PIN."

    def add_arguments(self, parser):
        parser.add_argument("--company", required=True)
        parser.add_argument("--company-name", required=True)
        parser.add_argument("--unit", required=True)
        parser.add_argument("--unit-name", required=True)
        parser.add_argument("--username", required=True)
        parser.add_argument("--name", required=True)
        parser.add_argument("--role", choices=list(ROLE_DEFAULTS), default="OWNER")
        parser.add_argument(
            "--refresh-role-grants",
            action="store_true",
            help="Explicitly replace this staff's grants with the current role template after credential verification.",
        )

    def handle(self, *args, **options):
        password = getpass.getpass("Senha forte do responsável: ")
        if password != getpass.getpass("Confirme a senha: "):
            raise CommandError("Senhas diferentes.")
        pin = getpass.getpass("PIN individual do responsável (6–12 dígitos; gestão exige senha): ")
        configure_unit(options, password, pin)
        self.stdout.write(
            "Empresa/unidade configurada. Credenciais não foram exibidas nem sobrescritas."
        )


def configure_unit(options, password, pin):
    """The same validated bootstrap for the interactive command and synthetic local seed."""
    for key in ("company", "unit"):
        try:
            validate_slug(options[key])
        except ValidationError as error:
            raise CommandError("Company/unit codes must be valid slugs.") from error
        if len(options[key]) > 80:
            raise CommandError("Company/unit code is too long.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", options["username"]):
        raise CommandError("Username must have 1–32 letters/digits/_/-.")
    for key, maximum in (("company_name", 120), ("unit_name", 120), ("name", 100)):
        if not options[key].strip() or len(options[key]) > maximum:
            raise CommandError("Names must be nonempty and within their field limits.")
    if not re.fullmatch(r"[0-9]{6,12}", pin):
        raise CommandError("PIN inválido.")
    user_type = get_user_model()
    user = user_type.objects.filter(username=options["username"]).first()
    try:
        validate_password(password, user or user_type(username=options["username"]))
    except ValidationError as error:
        raise CommandError("A senha não atende à política de segurança.") from error
    if user is not None and (not user.is_active or not user.check_password(password)):
        raise CommandError("Credenciais inválidas para a identidade existente.")
    with transaction.atomic():
        if user is None:
            user = user_type.objects.create_user(username=options["username"], password=password)
        return provision_first_unit(
            user=user, company_slug=options["company"], company_name=options["company_name"],
            unit_slug=options["unit"], unit_name=options["unit_name"], name=options["name"],
            login_code=options["username"], pin_hash=make_password(pin, hasher="argon2"),
            role_name=options["role"], refresh_grants=options["refresh_role_grants"],
        )
