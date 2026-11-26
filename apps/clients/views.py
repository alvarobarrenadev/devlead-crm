from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.permissions import admin_required
from apps.core.listing import paginate

from .filters import filter_clients
from .forms import ClientForm, ReassignForm
from .models import Client
from .scopes import visible_clients, with_last_contact
from .services import ClientRuleError, reassign_clients, save_client


def client_list(request):
    clients, filters = filter_clients(request)
    return render(
        request,
        "clients/client_list.html",
        {
            "page_obj": paginate(request, clients),
            "filters": filters,
            "statuses": Client.Status.choices,
            "has_any": visible_clients(request.user).exists(),
        },
    )


def client_detail(request, pk):
    client = get_object_or_404(
        with_last_contact(visible_clients(request.user)).select_related("company", "assigned_to"),
        pk=pk,
    )
    # The current owner (and admins) read the full history, whoever wrote it (CLI-09).
    interactions = list(
        client.interactions.select_related("created_by").order_by("-occurred_at", "-pk")
    )
    followups = list(client.followups.order_by("-created_at", "-pk"))
    originated = {}
    for followup in followups:
        if followup.source_interaction_id:
            originated.setdefault(followup.source_interaction_id, []).append(followup)
    for interaction in interactions:
        interaction.client = client
        interaction.editable = interaction.can_be_modified_by(request.user)
        interaction.originated = originated.get(interaction.pk, [])
    pending = next((f for f in followups if f.is_pending), None)
    return render(
        request,
        "clients/client_detail.html",
        {"client": client, "interactions": interactions, "pending_followup": pending},
    )


def _save(request, form, client):
    try:
        save_client(client, actor=request.user, owner=form.cleaned_data.get("assigned_to"))
    except ClientRuleError as error:
        form.add_error(None, str(error))
        return False
    except IntegrityError:
        form.add_error(None, "No se ha podido guardar el cliente. Revisa los datos.")
        return False
    return True


@require_http_methods(["GET", "POST"])
def client_create(request):
    if not (request.user.is_admin or request.user.is_sales):
        raise PermissionDenied
    form = ClientForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        client = form.save(commit=False)
        if _save(request, form, client):
            messages.success(request, f"Cliente {client.full_name} creado.")
            return redirect("clients:detail", pk=client.pk)
    return render(request, "clients/client_form.html", {"form": form, "client": None})


@require_http_methods(["GET", "POST"])
def client_edit(request, pk):
    client = get_object_or_404(visible_clients(request.user), pk=pk)
    form = ClientForm(request.POST or None, instance=client, user=request.user)
    if request.method == "POST" and form.is_valid():
        client = form.save(commit=False)
        if _save(request, form, client):
            messages.success(request, "Cliente actualizado.")
            return redirect("clients:detail", pk=client.pk)
    return render(request, "clients/client_form.html", {"form": form, "client": client})


@require_http_methods(["GET", "POST"])
def client_delete(request, pk):
    client = get_object_or_404(visible_clients(request.user), pk=pk)
    if request.method == "POST":
        name = client.full_name
        client.delete()
        messages.success(request, f"Cliente {name} eliminado.")
        return redirect("clients:list")
    return render(request, "clients/client_confirm_delete.html", {"client": client})


@admin_required
@require_http_methods(["GET", "POST"])
def client_assign(request, pk):
    client = get_object_or_404(Client.objects.select_related("assigned_to"), pk=pk)
    form = ReassignForm(request.POST or None, initial={"assigned_to": client.assigned_to_id})
    if request.method == "POST" and form.is_valid():
        owner = form.cleaned_data["assigned_to"]
        try:
            reassign_clients(actor=request.user, clients=[client], new_owner=owner)
        except ClientRuleError as error:
            form.add_error(None, str(error))
        else:
            messages.success(request, f"{client.full_name} reasignado a {owner.get_full_name()}.")
            return redirect("clients:detail", pk=client.pk)
    return render(request, "clients/client_assign.html", {"form": form, "client": client})
