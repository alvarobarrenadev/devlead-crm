from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import UserManager as DjangoUserManager
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower


def normalize_account_email(email):
    return (email or "").strip().lower()


class UserManager(DjangoUserManager):
    """Enforces normalized, mandatory identity fields on every creation path."""

    def _prepare(self, username, email, extra_fields):
        username = (username or "").strip()
        email = normalize_account_email(email)
        if not email:
            raise ValueError("El email es obligatorio.")
        for field in ("first_name", "last_name"):
            value = (extra_fields.get(field) or "").strip()
            if not value:
                raise ValueError("Nombre y apellidos son obligatorios.")
            extra_fields[field] = value
        return username, email

    def create_user(self, username, email=None, password=None, **extra_fields):
        username, email = self._prepare(username, email, extra_fields)
        extra_fields.setdefault("role", User.Role.SALES)
        return super().create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        username, email = self._prepare(username, email, extra_fields)
        extra_fields.setdefault("role", User.Role.ADMIN)
        if extra_fields["role"] != User.Role.ADMIN:
            raise ValueError("Un superusuario debe tener rol de administrador.")
        return super().create_superuser(username, email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrador"
        SALES = "sales", "Comercial"

    first_name = models.CharField("nombre", max_length=150)
    last_name = models.CharField("apellidos", max_length=150)
    email = models.EmailField("email", max_length=254)
    role = models.CharField("rol", max_length=10, choices=Role.choices, default=Role.SALES)

    REQUIRED_FIELDS = ["email", "first_name", "last_name"]

    objects = UserManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["first_name", "last_name", "pk"]
        constraints = [
            models.UniqueConstraint(
                Lower("username"),
                name="accounts_user_username_ci_unique",
                violation_error_message="Ya existe un usuario con ese nombre de usuario.",
            ),
            models.UniqueConstraint(
                Lower("email"),
                name="accounts_user_email_ci_unique",
                violation_error_message="Ya existe un usuario con ese email.",
            ),
            models.CheckConstraint(
                condition=~Q(email=""),
                name="accounts_user_email_not_empty",
            ),
            models.CheckConstraint(
                condition=Q(role__in=["admin", "sales"]),
                name="accounts_user_role_valid",
            ),
        ]

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_admin(self):
        """Business administrator. ``is_staff``/``is_superuser`` never grant this."""
        return self.is_active and self.role == self.Role.ADMIN

    @property
    def is_sales(self):
        return self.is_active and self.role == self.Role.SALES

    @property
    def initials(self):
        parts = self.get_full_name().split()
        return "".join(part[0] for part in parts[:2]).upper()
