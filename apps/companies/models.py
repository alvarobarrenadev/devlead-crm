from django.core.validators import URLValidator
from django.db import models


class Company(models.Model):
    """A customer organisation. It has no commercial owner of its own (COM-04)."""

    name = models.CharField("nombre", max_length=150)
    sector = models.CharField("sector", max_length=100, blank=True)
    website = models.URLField(
        "sitio web",
        max_length=200,
        blank=True,
        validators=[URLValidator(schemes=["http", "https"])],
    )
    email = models.EmailField("email corporativo", blank=True)
    phone = models.CharField("teléfono", max_length=30, blank=True)
    address = models.CharField("dirección", max_length=255, blank=True)
    description = models.TextField("descripción", blank=True)
    created_at = models.DateTimeField("creada", auto_now_add=True)
    updated_at = models.DateTimeField("actualizada", auto_now=True)

    class Meta:
        verbose_name = "empresa"
        verbose_name_plural = "empresas"
        ordering = ["name", "pk"]
        constraints = [
            models.CheckConstraint(condition=~models.Q(name=""), name="companies_name_not_empty"),
        ]

    def __str__(self):
        return self.name
