"""Shared helpers for list pages: allowlisted sorting and stable pagination."""

from django.core.paginator import Paginator
from django.db.models import F

PAGE_SIZE = 8


def resolve_sort(request, allowed, default):
    """Return ``(key, ordering)`` for the ``sort`` query parameter.

    ``allowed`` maps public sort keys (e.g. ``"name"``) to a field name or a tuple
    of field names.
    Prefix ``-`` means descending. Unknown keys fall back to ``default``;
    nothing from the query string reaches ``order_by`` directly. Nulls go
    last in both directions and the primary key always breaks ties.
    """
    raw = request.GET.get("sort", "")
    key = raw.removeprefix("-")
    if key not in allowed:
        raw = default
        key = raw.removeprefix("-")
    descending = raw.startswith("-")
    fields = allowed[key] if isinstance(allowed[key], tuple) else (allowed[key],)
    ordering = [
        F(field).desc(nulls_last=True) if descending else F(field).asc(nulls_last=True)
        for field in fields
    ]
    ordering.append("-pk" if descending else "pk")
    return raw, ordering


def paginate(request, queryset, per_page=PAGE_SIZE):
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))
