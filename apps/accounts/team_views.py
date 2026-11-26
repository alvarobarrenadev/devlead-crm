"""Team management (admin only): AUTH-03, AUTH-04, AUTH-05, AUTH-10..13."""

from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import TeamCreateForm, TeamSetPasswordForm, TeamUpdateForm
from .permissions import admin_required
from .services import TeamRuleError, activate_user, deactivate_user

User = get_user_model()


@admin_required
def team_list(request):
    active = ("new", "contacted", "negotiation", "proposal_sent")
    members = User.objects.annotate(
        client_count=Count("assigned_clients"),
        active_count=Count("assigned_clients", filter=Q(assigned_clients__status__in=active)),
        won_count=Count("assigned_clients", filter=Q(assigned_clients__status="won")),
    ).order_by("-is_active", "role", "first_name", "last_name", "pk")
    return render(request, "accounts/team_list.html", {"members": members})


@admin_required
@require_http_methods(["GET", "POST"])
def team_assign(request, pk):
    from apps.clients.forms import AssignClientsForm
    from apps.clients.services import ClientRuleError, reassign_clients

    member = get_object_or_404(User, pk=pk, role=User.Role.SALES, is_active=True)
    form = AssignClientsForm(request.POST or None, member=member)
    if request.method == "POST" and form.is_valid():
        try:
            moved = reassign_clients(
                actor=request.user, clients=form.cleaned_data["clients"], new_owner=member
            )
        except ClientRuleError as error:
            form.add_error(None, str(error))
        else:
            messages.success(request, f"{moved} cliente(s) asignado(s) a {member.get_full_name()}.")
            return redirect("accounts:team_list")
    own_clients = member.assigned_clients.select_related("company").order_by("first_name", "pk")
    return render(
        request,
        "accounts/team_assign.html",
        {"form": form, "member": member, "own_clients": own_clients},
    )


@admin_required
@require_http_methods(["GET", "POST"])
def team_create(request):
    form = TeamCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        member = form.save()
        messages.success(request, f"Cuenta de {member.get_full_name()} creada.")
        return redirect("accounts:team_list")
    return render(request, "accounts/team_form.html", {"form": form, "member": None})


@admin_required
@require_http_methods(["GET", "POST"])
def team_edit(request, pk):
    member = get_object_or_404(User, pk=pk)
    form = TeamUpdateForm(request.POST or None, instance=member)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Datos de {member.get_full_name()} actualizados.")
        return redirect("accounts:team_list")
    return render(request, "accounts/team_form.html", {"form": form, "member": member})


@admin_required
@require_http_methods(["GET", "POST"])
def team_reset_password(request, pk):
    member = get_object_or_404(User, pk=pk)
    form = TeamSetPasswordForm(member, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()  # Changing the hash invalidates every existing session of the account.
        if member.pk == request.user.pk:
            update_session_auth_hash(request, member)
        messages.success(request, f"Contraseña de {member.get_full_name()} restablecida.")
        return redirect("accounts:team_list")
    return render(request, "accounts/team_password.html", {"form": form, "member": member})


@admin_required
@require_http_methods(["GET", "POST"])
def team_deactivate(request, pk):
    member = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        try:
            deactivate_user(actor=request.user, target=member)
        except TeamRuleError as error:
            messages.error(request, str(error))
        else:
            messages.success(request, f"Cuenta de {member.get_full_name()} desactivada.")
        return redirect("accounts:team_list")
    return render(request, "accounts/team_confirm.html", {"member": member, "action": "deactivate"})


@admin_required
@require_http_methods(["GET", "POST"])
def team_activate(request, pk):
    member = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        activate_user(target=member)
        messages.success(request, f"Cuenta de {member.get_full_name()} reactivada.")
        return redirect("accounts:team_list")
    return render(request, "accounts/team_confirm.html", {"member": member, "action": "activate"})
