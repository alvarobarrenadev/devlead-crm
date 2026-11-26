from django import forms
from django.utils import timezone

from apps.clients.scopes import visible_clients

from .models import Interaction

DATETIME_INPUT = "%Y-%m-%dT%H:%M"


class ClientChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        company = f" · {obj.company.name}" if obj.company_id else ""
        return f"{obj.full_name}{company}"


class InteractionFormMixin:
    def clean_description(self):
        value = (self.cleaned_data.get("description") or "").strip()
        if not value:
            raise forms.ValidationError("La descripción es obligatoria.")
        return value

    def clean_occurred_at(self):
        value = self.cleaned_data.get("occurred_at")
        if value and value > timezone.now():
            raise forms.ValidationError("La fecha y hora no puede ser futura.")
        return value


def occurred_at_field():
    return forms.DateTimeField(
        label="Fecha y hora",
        input_formats=[DATETIME_INPUT],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_INPUT),
    )


class InteractionCreateForm(InteractionFormMixin, forms.ModelForm):
    """Author comes from the request; the client must be authorised (INT-01/02)."""

    occurred_at = occurred_at_field()
    next_followup = forms.DateField(
        label="Próximo seguimiento",
        required=False,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        help_text="Opcional. Programa o reprograma el próximo contacto con este cliente.",
    )

    class Meta:
        model = Interaction
        fields = ["client", "type", "occurred_at", "description"]
        labels = {"client": "Cliente", "type": "Tipo", "description": "Descripción"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"] = ClientChoiceField(
            queryset=visible_clients(user)
            .select_related("company")
            .order_by("first_name", "last_name", "pk"),
            label="Cliente",
            empty_label="Selecciona un cliente",
        )
        self.fields["type"].choices = Interaction.Type.choices
        if not self.is_bound and "occurred_at" not in self.initial:
            self.initial["occurred_at"] = timezone.localtime().strftime(DATETIME_INPUT)


class InteractionUpdateForm(InteractionFormMixin, forms.ModelForm):
    """Client and author are immutable: they are simply not fields here (INT-02)."""

    occurred_at = occurred_at_field()

    class Meta:
        model = Interaction
        fields = ["type", "occurred_at", "description"]
        labels = {"type": "Tipo", "description": "Descripción"}
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["type"].choices = Interaction.Type.choices
