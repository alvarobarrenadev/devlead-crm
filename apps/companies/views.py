from django.contrib import messages
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.permissions import admin_required
from apps.core.listing import paginate, resolve_sort

from .forms import CompanyForm
from .models import Company
from .selectors import visible_companies

SORTS = {"name": "name"}
DEFAULT_SORT = "name"


def company_list(request):
    scope = visible_companies(request.user)
    companies = scope
    query = request.GET.get("q", "").strip()
    sector = request.GET.get("sector", "").strip()
    if query:
        companies = companies.filter(Q(name__icontains=query) | Q(sector__icontains=query))
    if sector:
        companies = companies.filter(sector=sector)
    sort, ordering = resolve_sort(request, SORTS, DEFAULT_SORT)
    page_obj = paginate(request, companies.order_by(*ordering))
    sectors = (
        scope.exclude(sector="").order_by("sector").values_list("sector", flat=True).distinct()
    )
    return render(
        request,
        "companies/company_list.html",
        {
            "page_obj": page_obj,
            "query": query,
            "sector": sector,
            "sectors": sectors,
            "sort": sort,
            "has_any": scope.exists(),
            "is_filtered": bool(query or sector),
        },
    )


def company_detail(request, pk):
    company = get_object_or_404(visible_companies(request.user), pk=pk)
    return render(request, "companies/company_detail.html", {"company": company})


@admin_required
@require_http_methods(["GET", "POST"])
def company_create(request):
    form = CompanyForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        company = form.save()
        messages.success(request, f"Empresa «{company.name}» creada.")
        return redirect("companies:detail", pk=company.pk)
    return render(request, "companies/company_form.html", {"form": form, "company": None})


@admin_required
@require_http_methods(["GET", "POST"])
def company_edit(request, pk):
    company = get_object_or_404(Company, pk=pk)
    form = CompanyForm(request.POST or None, instance=company)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Empresa actualizada.")
        return redirect("companies:detail", pk=company.pk)
    return render(request, "companies/company_form.html", {"form": form, "company": company})


@admin_required
@require_http_methods(["GET", "POST"])
def company_delete(request, pk):
    company = get_object_or_404(Company, pk=pk)
    if request.method == "POST":
        name = company.name
        try:
            company.delete()
        except ProtectedError:
            messages.error(
                request,
                "No se puede eliminar la empresa porque tiene clientes asociados. "
                "Desvincúlalos antes de eliminarla.",
            )
            return redirect("companies:detail", pk=company.pk)
        messages.success(request, f"Empresa «{name}» eliminada.")
        return redirect("companies:list")
    return render(request, "companies/company_confirm_delete.html", {"company": company})
