"""Client mutations shared by forms, the pipeline and team management.

All status changes go through ``resolve_closed_at`` (PIP-02..06, CLI-06) and every
owner change re-validates the owner inside the transaction (CLI-01, CLI-07, AUTH-12).
Row locks are taken user-first, then clients, the same order used when deactivating
a user, so concurrent operations on PostgreSQL cannot interleave inconsistently.
"""

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from .models import Client

User = get_user_model()


class ClientRuleError(Exception):
    """A business rule prevents the requested client change."""


def resolve_closed_at(old_status, old_closed_at, new_status, now):
    if new_status in Client.CLOSED_STATUSES:
        if old_status == new_status and old_closed_at is not None:
            return old_closed_at
        return now
    return None


def _lock_active_sales(user):
    owner = User.objects.select_for_update().filter(pk=getattr(user, "pk", None)).first()
    if owner is None or not owner.is_active or owner.role != User.Role.SALES:
        raise ClientRuleError("El responsable debe ser un comercial activo.")
    return owner


@transaction.atomic
def save_client(client, *, actor, owner=None):
    """Create or update ``client`` (already populated by a validated form).

    Sales users always own what they create and cannot change the owner. Only an
    admin may pick or change ``owner``. ``closed_at`` is derived from the status
    stored in the database, never from user input.
    """
    if actor.is_admin:
        target_owner = owner or (client.assigned_to if client.assigned_to_id else None)
    elif actor.is_sales:
        target_owner = actor if client.pk is None else client.assigned_to
    else:
        raise ClientRuleError("No tienes permisos para guardar clientes.")
    if client.pk is None or target_owner.pk != client.assigned_to_id:
        target_owner = _lock_active_sales(target_owner)
    client.assigned_to = target_owner

    if client.pk is None:
        old_status, old_closed_at = None, None
    else:
        current = Client.objects.select_for_update().only("status", "closed_at").get(pk=client.pk)
        old_status, old_closed_at = current.status, current.closed_at
    client.closed_at = resolve_closed_at(old_status, old_closed_at, client.status, timezone.now())
    client.save()
    return client


@transaction.atomic
def apply_status(client, new_status):
    """Change only the commercial status (pipeline selector, PIP-08)."""
    if new_status not in Client.Status.values:
        raise ClientRuleError("Estado comercial no válido.")
    current = Client.objects.select_for_update().get(pk=client.pk)
    closed_at = resolve_closed_at(current.status, current.closed_at, new_status, timezone.now())
    if current.status == new_status and current.closed_at == closed_at:
        return current
    current.status = new_status
    current.closed_at = closed_at
    current.save(update_fields=["status", "closed_at", "updated_at"])
    client.status, client.closed_at = current.status, current.closed_at
    return current


@transaction.atomic
def reassign_clients(*, actor, clients, new_owner):
    """Admin-only reassignment to an active sales user (CLI-07). Authorship is untouched."""
    if not actor.is_admin:
        raise ClientRuleError("Solo un administrador puede reasignar clientes.")
    owner = _lock_active_sales(new_owner)
    ids = [client.pk for client in clients]
    moved = 0
    for client in Client.objects.select_for_update().filter(pk__in=ids).order_by("pk"):
        if client.assigned_to_id != owner.pk:
            client.assigned_to = owner
            client.save(update_fields=["assigned_to", "updated_at"])
            moved += 1
    return moved
