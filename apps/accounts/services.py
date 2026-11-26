"""Account state mutations with business rules (AUTH-10..13)."""

from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


class TeamRuleError(Exception):
    """A business rule prevents the requested account change."""


@transaction.atomic
def deactivate_user(*, actor, target):
    """Deactivate ``target`` keeping at least one active admin.

    Rows are locked in a consistent order (admins by pk, then target) so concurrent
    requests on PostgreSQL cannot both pass the "last admin" check. SQLite serialises
    writes instead; the check is repeated inside the transaction either way.
    """
    admins = list(
        User.objects.select_for_update().filter(role=User.Role.ADMIN, is_active=True).order_by("pk")
    )
    target = User.objects.select_for_update().get(pk=target.pk)

    if target.pk == actor.pk:
        raise TeamRuleError("No puedes desactivar tu propia cuenta.")
    if not target.is_active:
        return target
    if target.role == User.Role.ADMIN:
        if len([admin for admin in admins if admin.pk != target.pk]) == 0:
            raise TeamRuleError("Debe quedar al menos un administrador activo.")
    else:
        from apps.clients.models import Client

        assigned = Client.objects.filter(assigned_to=target).count()
        if assigned:
            raise TeamRuleError(
                f"{target.get_full_name()} tiene {assigned} cliente(s) asignado(s), incluidos "
                "los cerrados. Reasígnalos antes de desactivar la cuenta."
            )

    target.is_active = False
    target.save(update_fields=["is_active"])
    return target


@transaction.atomic
def activate_user(*, target):
    target = User.objects.select_for_update().get(pk=target.pk)
    if not target.is_active:
        target.is_active = True
        target.save(update_fields=["is_active"])
    return target
