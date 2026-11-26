from django import forms

from .models import Company

TEXT_FIELDS = ("name", "sector", "phone", "address", "description")


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "sector", "website", "email", "phone", "address", "description"]
        labels = {
            "name": "Nombre",
            "sector": "Sector",
            "website": "Sitio web",
            "email": "Email corporativo",
            "phone": "Teléfono",
            "address": "Dirección",
            "description": "Descripción",
        }
        widgets = {
            "website": forms.URLInput(attrs={"placeholder": "https://"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {"website": "Solo direcciones http:// o https://."}

    def clean(self):
        cleaned = super().clean()
        for field in TEXT_FIELDS:
            if isinstance(cleaned.get(field), str):
                cleaned[field] = cleaned[field].strip()
        if "name" in cleaned and not cleaned["name"]:
            self.add_error("name", "Este campo es obligatorio.")
        if cleaned.get("email"):
            cleaned["email"] = cleaned["email"].strip().lower()
        return cleaned
