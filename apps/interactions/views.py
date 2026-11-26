from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.clients.scopes import visible_clients, visible_interactions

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
    if request.method == "POST" and form.is_valid():
        interaction = form.save(commit=False)
        interaction.created_by = request.user
        interaction.save()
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
