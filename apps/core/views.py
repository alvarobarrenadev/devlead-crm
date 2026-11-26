from django.contrib.auth.decorators import login_required
from django.http import HttpResponseServerError
from django.shortcuts import redirect, render
from django.template import loader


def permission_denied(request, exception=None):
    return render(request, "errors/403.html", status=403)


def page_not_found(request, exception=None):
    return render(request, "errors/404.html", status=404)


def server_error(request):
    # Rendered without a request context so nothing can touch the database.
    return HttpResponseServerError(loader.get_template("errors/500.html").render())


@login_required
def home(request):
    """Entry point after login.

    Redirects to the first screen that really exists in the current phase.
    It is replaced by the dashboard in SPEC-009 (no fake dashboard before then).
    """
    return redirect("accounts:profile")
