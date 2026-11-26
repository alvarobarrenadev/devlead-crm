from django import forms
from django.contrib.auth import get_user_model

from apps.companies.models import Company

from .models import Client

User = get_user_model()


def active_sales_users():
    return User.objects.filter(role=User.Role.SALES, is_active=True).order_by(
        "first_name", "last_name", "pk"
    )


class OwnerChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return obj.get_full_name()


class CompanyChoiceField(forms.ModelChoiceField):
    """Minimal selector (CLI-02): exposes only id and name of every company."""

    def label_from_instance(self, obj):
        return obj.name


class ClientForm(forms.ModelForm):
    """Explicit fields only. ``assigned_to`` exists only for admins (CLI-01)."""

    company = CompanyChoiceField(
        queryset=Company.objects.only("id", "name").order_by("name", "pk"),
        required=False,
        empty_label="Sin empresa asociada",
        label="Empresa",
    )
    estimated_value = forms.DecimalField(
        label="Valor estimado (€)",
        max_digits=12,
        decimal_places=2,
        min_value=0,
        initial=0,
        localize=True,
        widget=forms.TextInput(attrs={"inputmode": "decimal"}),
        error_messages={"min_value": "El valor no puede ser negativo."},
    )

    class Meta:
        model = Client
        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
            "position",
            "company",
            "status",
            "service",
            "estimated_value",
            "notes",
        ]
        labels = {
            "first_name": "Nombre",
            "last_name": "Apellidos",
            "email": "Email",
            "phone": "Teléfono",
            "position": "Cargo",
            "status": "Estado comercial",
            "service": "Servicio",
            "notes": "Observaciones",
        }
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service"].choices = Client.Service.choices
        if user.is_admin:
            self.fields["assigned_to"] = OwnerChoiceField(
                queryset=active_sales_users(),
                label="Comercial responsable",
                empty_label="Selecciona un comercial",
                initial=self.instance.assigned_to_id if self.instance.pk else None,
            )
            self.order_fields(["assigned_to", *self.Meta.fields])

    def clean(self):
        cleaned = super().clean()
        for field in ("first_name", "last_name", "phone", "position", "notes"):
            if isinstance(cleaned.get(field), str):
                cleaned[field] = cleaned[field].strip()
        for field in ("first_name", "last_name"):
            if field in cleaned and not cleaned[field]:
                self.add_error(field, "Este campo es obligatorio.")
        if cleaned.get("email"):
            cleaned["email"] = cleaned["email"].strip().lower()
        if "email" not in self.errors and not cleaned.get("email") and not cleaned.get("phone"):
            raise forms.ValidationError("Indica al menos un email o un teléfono.")
        return cleaned


class ReassignForm(forms.Form):
    assigned_to = OwnerChoiceField(
        queryset=active_sales_users(),
        label="Nuevo comercial responsable",
        empty_label="Selecciona un comercial",
    )


class AssignClientsForm(forms.Form):
    """Team page: move selected clients (owned by others) to one active sales user."""

    clients = forms.ModelMultipleChoiceField(
        queryset=Client.objects.none(),
        widget=forms.CheckboxSelectMultiple,
        label="Clientes a asignar",
    )

    def __init__(self, *args, member, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["clients"].queryset = (
            Client.objects.exclude(assigned_to=member)
            .select_related("assigned_to", "company")
            .order_by("first_name", "last_name", "pk")
        )
