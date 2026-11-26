"""Follow-up mutations (FOL-01..14). Every function is atomic and re-checks scope.

Locks: the client row is locked first (as in client services), then the follow-up,
so concurrent schedule/reschedule calls for the same client serialise on PostgreSQL.
The partial unique constraint remains the last line of defence; an IntegrityError
inside a savepoint is turned into a recoverable conflict instead of a 500.
"""

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.clients.scopes import visible_clients

from .models import FollowUp


class FollowUpError(Exception):
    """A business rule prevents the requested follow-up change."""


class FollowUpConflict(FollowUpError):
    """The client already has a pending follow-up; explicit confirmation is needed."""

    def __init__(self, pending):
        super().__init__("El cliente ya tiene un seguimiento pendiente.")
        self.pending = pending


class FollowUpStale(FollowUpError):
    """The pending follow-up changed since the confirmation screen was shown."""

    def __init__(self):
        super().__init__(
            "El seguimiento pendiente ha cambiado desde que se mostró la confirmación. "
            "Revisa los datos actuales antes de continuar."
        )


def _lock_client(actor, client):
    locked = visible_clients(actor).select_for_update().filter(pk=client.pk).first()
    if locked is None:
        raise FollowUpError("No tienes acceso a este cliente.")
    return locked


def _lock_followup(actor, followup):
    _lock_client(actor, followup.client)
    return FollowUp.objects.select_for_update().get(pk=followup.pk)


def _validate_date(due_date):
    if due_date < timezone.localdate():
        raise FollowUpError("La fecha del seguimiento no puede ser anterior a hoy.")


def _validate_source(client, source_interaction):
    if source_interaction is not None and source_interaction.client_id != client.pk:
        raise FollowUpError("La interacción de origen debe pertenecer al mismo cliente.")


def _pending_for(client):
    return FollowUp.objects.select_for_update().filter(client=client, status="pending").first()


@transaction.atomic
def schedule(*, actor, client, due_date, source_interaction=None):
    client = _lock_client(actor, client)
    _validate_date(due_date)
    _validate_source(client, source_interaction)
    pending = _pending_for(client)
    if pending is not None:
        raise FollowUpConflict(pending)
    try:
        with transaction.atomic():
            return FollowUp.objects.create(
                client=client, due_date=due_date, source_interaction=source_interaction
            )
    except IntegrityError as error:
        raise FollowUpConflict(_pending_for(client)) from error


@transaction.atomic
def reschedule(*, actor, followup, due_date, expected_version, source_interaction=None):
    """Move the pending follow-up. Keeps its source unless a new one is given (FOL-06)."""
    current = _lock_followup(actor, followup)
    if not current.is_pending:
        raise FollowUpError("Solo se pueden reprogramar seguimientos pendientes.")
    if current.version != expected_version:
        raise FollowUpStale()
    _validate_date(due_date)
    _validate_source(current.client, source_interaction)
    current.due_date = due_date
    if source_interaction is not None:
        current.source_interaction = source_interaction
    current.save(update_fields=["due_date", "source_interaction", "updated_at"])
    return current


@transaction.atomic
def complete(*, actor, followup):
    current = _lock_followup(actor, followup)
    if current.status == FollowUp.Status.COMPLETED:
        return current  # Idempotent: the original completed_at is kept (FOL-07).
    if current.status == FollowUp.Status.CANCELLED:
        raise FollowUpError("Un seguimiento cancelado no se puede completar.")
    current.status = FollowUp.Status.COMPLETED
    current.completed_at = timezone.now()
    current.save(update_fields=["status", "completed_at", "updated_at"])
    return current


@transaction.atomic
def cancel(*, actor, followup):
    current = _lock_followup(actor, followup)
    if current.status == FollowUp.Status.CANCELLED:
        return current
    if current.status == FollowUp.Status.COMPLETED:
        raise FollowUpError("Un seguimiento completado no se puede cancelar.")
    current.status = FollowUp.Status.CANCELLED
    current.save(update_fields=["status", "updated_at"])
    return current


@transaction.atomic
def create_interaction_with_followup(
    *, actor, interaction, due_date=None, confirm_followup_id=None, expected_version=None
):
    """Save ``interaction`` and, optionally, schedule or move the pending follow-up.

    Everything happens in one transaction (FOL-14): any rule failure leaves neither
    the interaction nor the follow-up changed. With a pending follow-up the caller
    must confirm explicitly with its id and version (FOL-05); the new interaction then
    becomes the follow-up's source (FOL-06).
    """
    client = _lock_client(actor, interaction.client)
    interaction.created_by = actor
    if due_date is None:
        interaction.save()
        return None

    _validate_date(due_date)
    pending = _pending_for(client)
    if pending is not None:
        if confirm_followup_id is None:
            raise FollowUpConflict(pending)
        if pending.pk != confirm_followup_id or pending.version != expected_version:
            raise FollowUpStale()
    elif confirm_followup_id is not None:
        raise FollowUpStale()

    interaction.save()
    if pending is None:
        return schedule(
            actor=actor, client=client, due_date=due_date, source_interaction=interaction
        )
    return reschedule(
        actor=actor,
        followup=pending,
        due_date=due_date,
        expected_version=expected_version,
        source_interaction=interaction,
    )
