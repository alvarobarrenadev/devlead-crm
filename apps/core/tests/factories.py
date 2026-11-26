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


def make_client(owner, first_name="Elena", last_name="Ruiz", **extra):
    """Create a client through the model directly, keeping DB invariants coherent."""
    from django.utils import timezone

    from apps.clients.models import Client

    extra.setdefault("email", f"{first_name.lower()}.{last_name.lower()}@example.com")
    extra.setdefault("service", "web")
    status = extra.setdefault("status", "new")
    if status in ("won", "lost"):
        extra.setdefault("closed_at", timezone.now())
    return Client.objects.create(
        first_name=first_name, last_name=last_name, assigned_to=owner, **extra
    )


def make_interaction(client, author, type="call", occurred_at=None, **extra):
    from django.utils import timezone

    from apps.interactions.models import Interaction

    extra.setdefault("description", "Conversación de seguimiento.")
    return Interaction.objects.create(
        client=client,
        created_by=author,
        type=type,
        occurred_at=occurred_at or timezone.now(),
        **extra,
    )


def make_followup(client, due_date=None, status="pending", **extra):
    from django.utils import timezone

    from apps.followups.models import FollowUp

    if status == "completed":
        extra.setdefault("completed_at", timezone.now())
    return FollowUp.objects.create(
        client=client, due_date=due_date or timezone.localdate(), status=status, **extra
    )
