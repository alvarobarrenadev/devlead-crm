from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    AuthenticationForm,
    BaseUserCreationForm,
    PasswordChangeForm,
    SetPasswordForm,
)

from . import throttle
from .models import normalize_account_email

User = get_user_model()

INVALID_LOGIN = "Usuario o contraseña incorrectos."
THROTTLED_LOGIN = "Demasiados intentos fallidos. Espera unos minutos y vuelve a intentarlo."
STRENGTH_HINT = "Mínimo 8 caracteres. No puede ser solo numérica, habitual ni parecida a tus datos."


class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": INVALID_LOGIN,
        "inactive": INVALID_LOGIN,
    }

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].label = "Usuario"
        self.fields["username"].widget.attrs.update({"autocomplete": "username"})
        self.fields["password"].label = "Contraseña"
        self.fields["password"].widget.attrs.update({"autocomplete": "current-password"})

    def clean_username(self):
        return self.cleaned_data["username"].strip()

    def clean(self):
        username = self.cleaned_data.get("username")
        if not username:
            return super().clean()
        if throttle.is_blocked(username):
            raise forms.ValidationError(THROTTLED_LOGIN, code="throttled")
        try:
            cleaned_data = super().clean()
        except forms.ValidationError:
            throttle.register_failure(username)
            raise
        throttle.reset(username)
        return cleaned_data


class AccountIdentityMixin:
    """Shared normalization and case-insensitive uniqueness for account data."""

    def clean_first_name(self):
        value = self.cleaned_data.get("first_name", "").strip()
        if not value:
            raise forms.ValidationError("Este campo es obligatorio.")
        return value

    def clean_last_name(self):
        value = self.cleaned_data.get("last_name", "").strip()
        if not value:
            raise forms.ValidationError("Este campo es obligatorio.")
        return value

    def clean_email(self):
        email = normalize_account_email(self.cleaned_data.get("email"))
        if not email:
            raise forms.ValidationError("Este campo es obligatorio.")
        duplicates = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("Ya existe un usuario con ese email.")
        return email


class ProfileForm(AccountIdentityMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {"first_name": "Nombre", "last_name": "Apellidos", "email": "Email"}
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }


class StyledPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Contraseña actual"
        self.fields["new_password1"].label = "Nueva contraseña"
        self.fields["new_password2"].label = "Confirmar nueva contraseña"
        self.fields["old_password"].widget.attrs.pop("autofocus", None)
        self.fields["new_password1"].help_text = STRENGTH_HINT
        self.fields["new_password2"].help_text = ""


class UsernameMixin:
    def clean_username(self):
        username = (self.cleaned_data.get("username") or "").strip()
        duplicates = User.objects.filter(username__iexact=username)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise forms.ValidationError("Ya existe un usuario con ese nombre de usuario.")
        return username


TEAM_LABELS = {
    "username": "Usuario",
    "first_name": "Nombre",
    "last_name": "Apellidos",
    "email": "Email",
    "role": "Rol",
}


class TeamCreateForm(UsernameMixin, AccountIdentityMixin, BaseUserCreationForm):
    """Admin creates an account with its initial role and a validated password."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "username", "role"]
        labels = TEAM_LABELS
        help_texts = {"username": "Se usa para iniciar sesión. No distingue mayúsculas."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Contraseña inicial"
        self.fields["password2"].label = "Confirmar contraseña"
        self.fields["password1"].widget.attrs["autocomplete"] = "new-password"
        self.fields["password2"].widget.attrs["autocomplete"] = "new-password"
        self.fields["password1"].help_text = STRENGTH_HINT
        self.fields["password2"].help_text = ""
        self.fields["role"].choices = User.Role.choices
        self.fields["username"].widget.attrs.pop("autofocus", None)


class TeamUpdateForm(UsernameMixin, AccountIdentityMixin, forms.ModelForm):
    """Role, staff flags and active state are intentionally not editable here."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "username"]
        labels = TEAM_LABELS


class TeamSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].label = "Nueva contraseña"
        self.fields["new_password2"].label = "Confirmar nueva contraseña"
        self.fields["new_password1"].help_text = STRENGTH_HINT
        self.fields["new_password2"].help_text = ""
