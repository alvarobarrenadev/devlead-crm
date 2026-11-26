from django.conf import settings
from django.db import models
from django.db.models import Q


class Interaction(models.Model):
    """A logged communication with a client. Author and client never change."""

    class Type(models.TextChoices):
        CALL = "call", "Llamada telefónica"
        EMAIL = "email", "Correo electrónico"
        MEETING = "meeting", "Reunión"
        VIDEO_CALL = "video_call", "Videollamada"
        NOTE = "note", "Nota interna"

    # Notes are internal and never count as a contact (INT-09).
    CONTACT_TYPES = (Type.CALL, Type.EMAIL, Type.MEETING, Type.VIDEO_CALL)
    ICONS = {
        "call": "phone",
        "email": "mail",
        "meeting": "users",
        "video_call": "video",
        "note": "file-text",
    }

    client = models.ForeignKey(
        "clients.Client",
        verbose_name="cliente",
        on_delete=models.CASCADE,
        related_name="interactions",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="autor",
        on_delete=models.PROTECT,
        related_name="created_interactions",
        editable=False,
    )
    type = models.CharField("tipo", max_length=16, choices=Type.choices)
    description = models.TextField("descripción")
    occurred_at = models.DateTimeField("fecha y hora")
    created_at = models.DateTimeField("registrada", auto_now_add=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "interacción"
        verbose_name_plural = "interacciones"
        ordering = ["-occurred_at", "-pk"]
        indexes = [
            models.Index(fields=["client", "occurred_at"], name="interactions_client_date_idx")
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(type__in=["call", "email", "meeting", "video_call", "note"]),
                name="interactions_type_valid",
            ),
            models.CheckConstraint(
                condition=~Q(description=""), name="interactions_description_not_empty"
            ),
        ]

    def __str__(self):
        return f"{self.get_type_display()} · {self.client}"

    @property
    def icon(self):
        return self.ICONS.get(self.type, "file-text")

    def can_be_modified_by(self, user):
        """INT-06/07: admins modify any visible interaction; sales only their own
        interactions on clients currently assigned to them."""
        if user.is_admin:
            return True
        return (
            user.is_sales
            and self.created_by_id == user.pk
            and self.client.assigned_to_id == user.pk
        )
