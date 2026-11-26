from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import LoginForm, ProfileForm, StyledPasswordChangeForm


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class LogoutView(auth_views.LogoutView):
    """Django's LogoutView only accepts POST (CSRF protected); GET returns 405."""


def _render_profile(request, profile_form=None, password_form=None, status=200):
    return render(
        request,
        "accounts/profile.html",
        {
            "profile_form": profile_form or ProfileForm(instance=request.user),
            "password_form": password_form or StyledPasswordChangeForm(user=request.user),
        },
        status=status,
    )


@login_required
@require_http_methods(["GET", "POST"])
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Datos personales actualizados.")
            return redirect("accounts:profile")
        return _render_profile(request, profile_form=form)
    return _render_profile(request)


@login_required
@require_http_methods(["GET", "POST"])
def password_change(request):
    if request.method != "POST":
        return redirect("accounts:profile")
    form = StyledPasswordChangeForm(user=request.user, data=request.POST)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Contraseña actualizada.")
        return redirect("accounts:profile")
    return _render_profile(request, password_form=form)
