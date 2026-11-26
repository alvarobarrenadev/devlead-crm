"""Team management (admin only): AUTH-03, AUTH-04, AUTH-05, AUTH-10..13."""

from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import TeamCreateForm, TeamSetPasswordForm, TeamUpdateForm
from .permissions import admin_required
from .services import TeamRuleError, activate_user, deactivate_user

User = get_user_model()


@admin_required
def team_list(request):
    members = User.objects.order_by("-is_active", "role", "first_name", "last_name", "pk")
    return render(request, "accounts/team_list.html", {"members": members})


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
