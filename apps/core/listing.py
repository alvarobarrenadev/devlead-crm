"""Shared helpers for list pages: allowlisted sorting and stable pagination."""

from django.core.paginator import Paginator
from django.db.models import F

PAGE_SIZE = 8


def resolve_sort(request, allowed, default):
    """Return ``(key, ordering)`` for the ``sort`` query parameter.

    ``allowed`` maps public sort keys (e.g. ``"name"``) to model expressions.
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
    expression = F(allowed[key])
    ordered = expression.desc(nulls_last=True) if descending else expression.asc(nulls_last=True)
    tiebreak = "-pk" if descending else "pk"
    return raw, [ordered, tiebreak]


def paginate(request, queryset, per_page=PAGE_SIZE):
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))
