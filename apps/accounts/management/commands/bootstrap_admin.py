"""Create the first administrator of a fresh deployment from environment variables.

Runs on every Render build (build.sh) and is idempotent: if any administrator
already exists, or no password is configured, it does nothing. It never modifies
existing accounts. Remove DJANGO_ADMIN_PASSWORD from the platform once the
account exists and change the password from the profile page.
"""

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import normalize_account_email

PASSWORD_ENV = "DJANGO_ADMIN_PASSWORD"  # noqa: S105 - variable name, not a secret
REQUIRED_ENV = (
    "DJANGO_ADMIN_USERNAME",
    "DJANGO_ADMIN_EMAIL",
    "DJANGO_ADMIN_FIRST_NAME",
    "DJANGO_ADMIN_LAST_NAME",
)


class Command(BaseCommand):
    help = "Crea el primer administrador desde variables de entorno (idempotente)."

    def handle(self, *args, **options):
        User = get_user_model()
        password = os.environ.get(PASSWORD_ENV, "")
        if not password:
            self.stdout.write(f"bootstrap_admin omitido: {PASSWORD_ENV} no está definida.")
            return
        if User.objects.filter(role=User.Role.ADMIN).exists():
            self.stdout.write("bootstrap_admin omitido: ya existe un administrador.")
            return

        values = {name: os.environ.get(name, "").strip() for name in REQUIRED_ENV}
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise CommandError("Faltan variables de entorno: " + ", ".join(missing) + ".")

        username = values["DJANGO_ADMIN_USERNAME"]
        email = normalize_account_email(values["DJANGO_ADMIN_EMAIL"])
        if User.objects.filter(username__iexact=username).exists():
            raise CommandError("Ya existe un usuario con ese nombre de usuario.")
        if User.objects.filter(email__iexact=email).exists():
            raise CommandError("Ya existe un usuario con ese email.")

        candidate = User(
            username=username,
            email=email,
            first_name=values["DJANGO_ADMIN_FIRST_NAME"],
            last_name=values["DJANGO_ADMIN_LAST_NAME"],
        )
        try:
            validate_password(password, user=candidate)
        except ValidationError as error:
            raise CommandError("La contraseña no es válida: " + " ".join(error.messages)) from error

        with transaction.atomic():
            User.objects.create_superuser(
                username,
                email,
                password,
                first_name=candidate.first_name,
                last_name=candidate.last_name,
            )
        self.stdout.write(self.style.SUCCESS(f"Administrador creado: {username}."))
