from django.db import models
from django.db.models import Q
from django.utils import timezone


class FollowUp(models.Model):
    """A scheduled next contact. At most one pending per client (FOL-01).

    The owner is always the client's current owner (FOL-10); there is no owner or
    "next date" stored anywhere else.
    """

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        COMPLETED = "completed", "Completado"
        CANCELLED = "cancelled", "Cancelado"

    CATEGORY_LABELS = {
        "overdue": "Vencido",
        "today": "Para hoy",
        "upcoming": "Próximo",
        "completed": "Completado",
        "cancelled": "Cancelado",
    }

    client = models.ForeignKey(
        "clients.Client",
        verbose_name="cliente",
        on_delete=models.CASCADE,
        related_name="followups",
    )
    source_interaction = models.ForeignKey(
        "interactions.Interaction",
        verbose_name="interacción de origen",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="followups",
    )
    due_date = models.DateField("fecha prevista")
    status = models.CharField(
        "estado", max_length=12, choices=Status.choices, default=Status.PENDING
    )
    completed_at = models.DateTimeField("completado el", null=True, blank=True)
    created_at = models.DateTimeField("creado", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "seguimiento"
        verbose_name_plural = "seguimientos"
        ordering = ["due_date", "pk"]
        indexes = [models.Index(fields=["status", "due_date"], name="followups_status_due_idx")]
        constraints = [
            models.UniqueConstraint(
                fields=["client"],
                condition=Q(status="pending"),
                name="followups_one_pending_per_client",
                violation_error_message="El cliente ya tiene un seguimiento pendiente.",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["pending", "completed", "cancelled"]),
                name="followups_status_valid",
            ),
            models.CheckConstraint(
                condition=(
                    Q(status="completed", completed_at__isnull=False)
                    | (~Q(status="completed") & Q(completed_at__isnull=True))
                ),
                name="followups_completed_at_matches_status",
            ),
        ]

    def __str__(self):
        return f"Seguimiento de {self.client} ({self.due_date:%d/%m/%Y})"

    @property
    def is_pending(self):
        return self.status == self.Status.PENDING

    @property
    def category(self):
        """FOL-15: computed against the local date, never stored."""
        if self.status != self.Status.PENDING:
            return self.status
        today = timezone.localdate()
        if self.due_date < today:
            return "overdue"
        if self.due_date == today:
            return "today"
        return "upcoming"

    @property
    def category_label(self):
        return self.CATEGORY_LABELS[self.category]

    @property
    def version(self):
        """Optimistic-concurrency token for confirmations (FOL-05)."""
        return self.updated_at.isoformat() if self.updated_at else ""
