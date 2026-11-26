from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Client(models.Model):
    """A contact and its single commercial opportunity (one per client)."""

    class Status(models.TextChoices):
        NEW = "new", "Nuevo contacto"
        CONTACTED = "contacted", "Contactado"
        NEGOTIATION = "negotiation", "En negociación"
        PROPOSAL_SENT = "proposal_sent", "Propuesta enviada"
        WON = "won", "Ganado"
        LOST = "lost", "Perdido"

    class Service(models.TextChoices):
        WEB = "web", "Desarrollo web"
        ECOMMERCE = "ecommerce", "Comercio electrónico"
        WEB_APP = "web_app", "Aplicación web"
        MOBILE_APP = "mobile_app", "Aplicación móvil"
        REDESIGN = "redesign", "Rediseño web"
        MAINTENANCE = "maintenance", "Mantenimiento"
        CONSULTING = "consulting", "Consultoría tecnológica"
        SEO = "seo", "SEO"
        OTHER = "other", "Otros"

    ACTIVE_STATUSES = (Status.NEW, Status.CONTACTED, Status.NEGOTIATION, Status.PROPOSAL_SENT)
    CLOSED_STATUSES = (Status.WON, Status.LOST)

    first_name = models.CharField("nombre", max_length=100)
    last_name = models.CharField("apellidos", max_length=100)
    email = models.EmailField("email", blank=True)
    phone = models.CharField("teléfono", max_length=30, blank=True)
    position = models.CharField("cargo", max_length=100, blank=True)
    company = models.ForeignKey(
        "companies.Company",
        verbose_name="empresa",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="clients",
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="comercial responsable",
        on_delete=models.PROTECT,
        related_name="assigned_clients",
    )
    service = models.CharField("servicio", max_length=32, choices=Service.choices)
    status = models.CharField(
        "estado comercial", max_length=20, choices=Status.choices, default=Status.NEW
    )
    estimated_value = models.DecimalField(
        "valor estimado",
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
    )
    notes = models.TextField("observaciones", blank=True)
    closed_at = models.DateTimeField("fecha de cierre", null=True, blank=True, editable=False)
    created_at = models.DateTimeField("fecha de creación", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "cliente"
        verbose_name_plural = "clientes"
        ordering = ["-created_at", "-pk"]
        indexes = [
            models.Index(fields=["status"], name="clients_status_idx"),
            models.Index(fields=["created_at"], name="clients_created_idx"),
            models.Index(fields=["closed_at"], name="clients_closed_idx"),
            models.Index(fields=["assigned_to", "status"], name="clients_owner_status_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    status__in=["new", "contacted", "negotiation", "proposal_sent", "won", "lost"]
                ),
                name="clients_status_valid",
            ),
            models.CheckConstraint(
                condition=Q(
                    service__in=[
                        "web",
                        "ecommerce",
                        "web_app",
                        "mobile_app",
                        "redesign",
                        "maintenance",
                        "consulting",
                        "seo",
                        "other",
                    ]
                ),
                name="clients_service_valid",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        status__in=["new", "contacted", "negotiation", "proposal_sent"],
                        closed_at__isnull=True,
                    )
                    | Q(status__in=["won", "lost"], closed_at__isnull=False)
                ),
                name="clients_closed_at_matches_status",
            ),
            models.CheckConstraint(
                condition=~(Q(email="") & Q(phone="")),
                name="clients_email_or_phone",
            ),
            models.CheckConstraint(
                condition=Q(estimated_value__gte=0), name="clients_value_not_negative"
            ),
            models.CheckConstraint(
                condition=~Q(first_name="") & ~Q(last_name=""), name="clients_names_not_empty"
            ),
        ]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def is_closed(self):
        return self.status in self.CLOSED_STATUSES
