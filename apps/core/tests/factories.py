"""Plain helper functions to build test data (no external fixture library)."""

from django.contrib.auth import get_user_model

PASSWORD = "Clave-Segura-2026!"


def make_user(username, role="sales", **extra):
    User = get_user_model()
    extra.setdefault("first_name", username.capitalize())
    extra.setdefault("last_name", "Prueba")
    extra.setdefault("email", f"{username}@example.com")
    email = extra.pop("email")
    return User.objects.create_user(username, email, PASSWORD, role=role, **extra)


def make_admin(username="admin", **extra):
    return make_user(username, role="admin", **extra)


def make_sales(username="ana", **extra):
    return make_user(username, role="sales", **extra)


def make_company(name="Vortex Labs", **extra):
    from apps.companies.models import Company

    return Company.objects.create(name=name, **extra)
