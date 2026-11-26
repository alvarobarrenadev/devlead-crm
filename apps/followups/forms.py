from django import forms

from apps.clients.scopes import visible_clients
from apps.interactions.forms import ClientChoiceField


def due_date_field(label="Fecha prevista", required=True):
    return forms.DateField(
        label=label,
        required=required,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )


class FollowUpCreateForm(forms.Form):
    client = ClientChoiceField(queryset=None, label="Cliente", empty_label="Selecciona un cliente")
    due_date = due_date_field()

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["client"].queryset = (
            visible_clients(user).select_related("company").order_by("first_name", "last_name")
        )


class RescheduleForm(forms.Form):
    due_date = due_date_field("Nueva fecha")
    version = forms.CharField(widget=forms.HiddenInput)


class ConfirmationFields(forms.Form):
    """Hidden fields echoed back by the confirmation screen (FOL-05)."""

    confirm_followup = forms.IntegerField(required=False, widget=forms.HiddenInput)
    followup_version = forms.CharField(required=False, widget=forms.HiddenInput)
