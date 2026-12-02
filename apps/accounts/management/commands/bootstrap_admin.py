"""Create or recover the administrator of a deployment from environment variables.

Runs on every Render build (build.sh):

- If no administrator exists, it creates one from the DJANGO_ADMIN_* variables.
- If the configured username already belongs to an administrator, it sets the
  password from DJANGO_ADMIN_PASSWORD and lifts any login block, so changing the
  variable and redeploying recovers access.
- Otherwise (another administrator exists, or the variable is empty) it does nothing.

Values are stripped: a space or newline pasted into the platform's form never
becomes part of the username or password. Remove DJANGO_ADMIN_PASSWORD from the
platform once you can log in, or every deploy will reset the password to it.
"""

import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts import throttle
from apps.accounts.models import normalize_account_email

PASSWORD_ENV = "DJANGO_ADMIN_PASSWORD"  # noqa: S105 - variable name, not a secret
REQUIRED_ENV = (
    "DJANGO_ADMIN_USERNAME",
    "DJANGO_ADMIN_EMAIL",
    "DJANGO_ADMIN_FIRST_NAME",
    "DJANGO_ADMIN_LAST_NAME",
)


def check_password_strength(password, user):
    try:
        validate_password(password, user=user)
    except ValidationError as error:
        raise CommandError("La contraseña no es válida: " + " ".join(error.messages)) from error


class Command(BaseCommand):
    help = "Crea el primer administrador o restablece su contraseña desde variables de entorno."

    def handle(self, *args, **options):
        User = get_user_model()
        password = os.environ.get(PASSWORD_ENV, "").strip()
        if not password:
            self.stdout.write(f"bootstrap_admin omitido: {PASSWORD_ENV} no está definida.")
            return
        username = os.environ.get("DJANGO_ADMIN_USERNAME", "").strip()

        existing = User.objects.filter(username__iexact=username).first() if username else None
        if existing is not None:
            self.update_password(existing, password)
            return
        if User.objects.filter(role=User.Role.ADMIN).exists():
            self.stdout.write(
                "bootstrap_admin omitido: ya existe un administrador con otro nombre de usuario."
            )
            return
        self.create_admin(User, password)

    def update_password(self, user, password):
        if user.role != user.Role.ADMIN:
            raise CommandError(
                "Ya existe un usuario con ese nombre de usuario y no es administrador."
            )
        check_password_strength(password, user)
        with transaction.atomic():
            user.set_password(password)
            user.is_active = True
            user.save(update_fields=["password", "is_active"])
        throttle.reset(user.username)
        self.stdout.write(
            self.style.SUCCESS(f"Contraseña actualizada. Entra con el usuario: {user.username}")
        )

    def create_admin(self, User, password):
        values = {name: os.environ.get(name, "").strip() for name in REQUIRED_ENV}
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise CommandError("Faltan variables de entorno: " + ", ".join(missing) + ".")

        username = values["DJANGO_ADMIN_USERNAME"]
        email = normalize_account_email(values["DJANGO_ADMIN_EMAIL"])
        if User.objects.filter(email__iexact=email).exists():
            raise CommandError("Ya existe un usuario con ese email.")

        candidate = User(
            username=username,
            email=email,
            first_name=values["DJANGO_ADMIN_FIRST_NAME"],
            last_name=values["DJANGO_ADMIN_LAST_NAME"],
        )
        check_password_strength(password, candidate)
        with transaction.atomic():
            User.objects.create_superuser(
                username,
                email,
                password,
                first_name=candidate.first_name,
                last_name=candidate.last_name,
            )
        self.stdout.write(
            self.style.SUCCESS(f"Administrador creado. Entra con el usuario: {username}")
        )
