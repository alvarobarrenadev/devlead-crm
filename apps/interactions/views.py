from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.clients.scopes import visible_clients, visible_interactions
from apps.followups.forms import ConfirmationFields
from apps.followups.services import (
    FollowUpConflict,
    FollowUpError,
    create_interaction_with_followup,
)

from .forms import InteractionCreateForm, InteractionUpdateForm


def _get_for_write(request, pk):
    """Outside the user's scope -> 404; visible but not theirs to modify -> 403."""
    interaction = get_object_or_404(
        visible_interactions(request.user).select_related("client", "created_by"), pk=pk
    )
    if not interaction.can_be_modified_by(request.user):
        raise PermissionDenied
    return interaction


@require_http_methods(["GET", "POST"])
def interaction_create(request):
    if not (request.user.is_admin or request.user.is_sales):
        raise PermissionDenied
    initial = {}
    client_id = request.GET.get("client", "")
    if client_id.isdigit() and visible_clients(request.user).filter(pk=client_id).exists():
        initial["client"] = int(client_id)
    form = InteractionCreateForm(request.POST or None, user=request.user, initial=initial)
    confirmation = ConfirmationFields(request.POST or None)
    if request.method == "POST" and form.is_valid() and confirmation.is_valid():
        interaction = form.save(commit=False)
        due_date = form.cleaned_data["next_followup"]
        try:
            followup = create_interaction_with_followup(
                actor=request.user,
                interaction=interaction,
                due_date=due_date,
                confirm_followup_id=confirmation.cleaned_data["confirm_followup"],
                expected_version=confirmation.cleaned_data["followup_version"] or None,
            )
        except FollowUpConflict as conflict:
            hidden = {
                name: request.POST.get(name, "")
                for name in ("client", "type", "occurred_at", "description", "next_followup")
            }
            return render(
                request,
                "followups/followup_conflict.html",
                {
                    "pending": conflict.pending,
                    "new_date": due_date,
                    "action": request.path,
                    "hidden": hidden,
                    "cancel_url": f"{request.path}?client={interaction.client_id}",
                    "with_interaction": True,
                },
            )
        except FollowUpError as error:
            form.add_error("next_followup" if due_date else None, str(error))
        else:
            if followup is not None:
                messages.success(
                    request,
                    "Interacción registrada y seguimiento programado para el "
                    f"{followup.due_date:%d/%m/%Y}.",
                )
            else:
                messages.success(request, "Interacción registrada.")
            return redirect("clients:detail", pk=interaction.client_id)
    return render(
        request, "interactions/interaction_form.html", {"form": form, "interaction": None}
    )


@require_http_methods(["GET", "POST"])
def interaction_edit(request, pk):
    interaction = _get_for_write(request, pk)
    form = InteractionUpdateForm(request.POST or None, instance=interaction)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Interacción actualizada.")
        return redirect("clients:detail", pk=interaction.client_id)
    return render(
        request, "interactions/interaction_form.html", {"form": form, "interaction": interaction}
    )


@require_http_methods(["GET", "POST"])
def interaction_delete(request, pk):
    interaction = _get_for_write(request, pk)
    if request.method == "POST":
        client_id = interaction.client_id
        interaction.delete()
        messages.success(request, "Interacción eliminada.")
        return redirect("clients:detail", pk=client_id)
    return render(
        request, "interactions/interaction_confirm_delete.html", {"interaction": interaction}
    )
