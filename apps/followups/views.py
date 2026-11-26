from datetime import date

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from apps.clients.scopes import visible_clients, visible_followups
from apps.core.listing import paginate

from .forms import ConfirmationFields, FollowUpCreateForm, RescheduleForm
from .models import FollowUp
from .services import (
    FollowUpConflict,
    FollowUpError,
    FollowUpStale,
    cancel,
    complete,
    reschedule,
    schedule,
)

CATEGORIES = {
    "pending": "Pendientes",
    "overdue": "Vencidos",
    "today": "Para hoy",
    "upcoming": "Próximos",
    "completed": "Completados",
    "cancelled": "Cancelados",
}


def _parse_date(value):
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


def _redirect_back(request, followup):
    target = request.POST.get("next") or request.GET.get("next")
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(target)
    return redirect("clients:detail", pk=followup.client_id)


def _categorised(queryset, category, today):
    pending = queryset.filter(status=FollowUp.Status.PENDING)
    if category == "overdue":
        return pending.filter(due_date__lt=today).order_by("due_date", "pk")
    if category == "today":
        return pending.filter(due_date=today).order_by("due_date", "pk")
    if category == "upcoming":
        return pending.filter(due_date__gt=today).order_by("due_date", "pk")
    if category == "completed":
        return queryset.filter(status=FollowUp.Status.COMPLETED).order_by("-completed_at", "-pk")
    if category == "cancelled":
        return queryset.filter(status=FollowUp.Status.CANCELLED).order_by("-updated_at", "-pk")
    return pending.order_by("due_date", "pk")


def followup_list(request):
    today = timezone.localdate()
    category = request.GET.get("category", "pending")
    if category not in CATEGORIES:
        category = "pending"
    scope = visible_followups(request.user).select_related(
        "client", "client__company", "client__assigned_to", "source_interaction"
    )

    date_from = _parse_date(request.GET.get("from", ""))
    date_to = _parse_date(request.GET.get("to", ""))
    range_error = ""
    if date_from and date_to and date_from > date_to:
        range_error = "La fecha inicial no puede ser posterior a la final."
        date_from = date_to = None
    filtered = scope
    if date_from:
        filtered = filtered.filter(due_date__gte=date_from)
    if date_to:
        filtered = filtered.filter(due_date__lte=date_to)

    counts = {key: _categorised(filtered, key, today).count() for key in CATEGORIES}
    return render(
        request,
        "followups/followup_list.html",
        {
            "page_obj": paginate(request, _categorised(filtered, category, today)),
            "category": category,
            "categories": [(key, label, counts[key]) for key, label in CATEGORIES.items()],
            "date_from": date_from,
            "date_to": date_to,
            "range_error": range_error,
        },
    )


@require_http_methods(["GET", "POST"])
def followup_create(request):
    initial = {}
    client_id = request.GET.get("client", "")
    if client_id.isdigit() and visible_clients(request.user).filter(pk=client_id).exists():
        initial["client"] = int(client_id)
    form = FollowUpCreateForm(request.POST or None, user=request.user, initial=initial)
    confirmation = ConfirmationFields(request.POST or None)
    if request.method == "POST" and form.is_valid() and confirmation.is_valid():
        client = form.cleaned_data["client"]
        due_date = form.cleaned_data["due_date"]
        confirm_id = confirmation.cleaned_data["confirm_followup"]
        try:
            if confirm_id:
                pending = get_object_or_404(
                    visible_followups(request.user), pk=confirm_id, client=client
                )
                # Direct rescheduling keeps the original source (FOL-06).
                reschedule(
                    actor=request.user,
                    followup=pending,
                    due_date=due_date,
                    expected_version=confirmation.cleaned_data["followup_version"],
                )
                messages.success(request, "Seguimiento reprogramado.")
            else:
                schedule(actor=request.user, client=client, due_date=due_date)
                messages.success(request, "Seguimiento programado.")
            return redirect("clients:detail", pk=client.pk)
        except FollowUpConflict as conflict:
            return render(
                request,
                "followups/followup_conflict.html",
                {
                    "pending": conflict.pending,
                    "new_date": due_date,
                    "action": request.path,
                    "hidden": {"client": client.pk, "due_date": due_date.isoformat()},
                    "cancel_url": f"{request.path}?client={client.pk}",
                },
            )
        except FollowUpError as error:
            form.add_error(None, str(error))
    return render(request, "followups/followup_form.html", {"form": form})


@require_http_methods(["GET", "POST"])
def followup_reschedule(request, pk):
    followup = get_object_or_404(visible_followups(request.user).select_related("client"), pk=pk)
    form = RescheduleForm(
        request.POST or None,
        initial={"due_date": followup.due_date, "version": followup.version},
    )
    if request.method == "POST" and form.is_valid():
        try:
            reschedule(
                actor=request.user,
                followup=followup,
                due_date=form.cleaned_data["due_date"],
                expected_version=form.cleaned_data["version"],
            )
        except FollowUpStale as error:
            # Show the current state and a fresh token; the user decides again.
            followup.refresh_from_db()
            data = request.POST.copy()
            data["version"] = followup.version
            form = RescheduleForm(data)
            form.is_valid()
            form.add_error(None, str(error))
        except FollowUpError as error:
            form.add_error(None, str(error))
        else:
            messages.success(request, "Seguimiento reprogramado.")
            return _redirect_back(request, followup)
    return render(
        request, "followups/followup_reschedule.html", {"form": form, "followup": followup}
    )


@require_POST
def followup_complete(request, pk):
    followup = get_object_or_404(visible_followups(request.user), pk=pk)
    try:
        complete(actor=request.user, followup=followup)
    except FollowUpError as error:
        messages.error(request, str(error))
    else:
        messages.success(request, "Seguimiento completado.")
    return _redirect_back(request, followup)


@require_http_methods(["GET", "POST"])
def followup_cancel(request, pk):
    followup = get_object_or_404(visible_followups(request.user).select_related("client"), pk=pk)
    if request.method == "POST":
        try:
            cancel(actor=request.user, followup=followup)
        except FollowUpError as error:
            messages.error(request, str(error))
        else:
            messages.success(request, "Seguimiento cancelado.")
        return _redirect_back(request, followup)
    return render(request, "followups/followup_cancel.html", {"followup": followup})
