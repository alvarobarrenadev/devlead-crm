"""Search, filters and sorting for the client list (CLI-13/14).

Shared by the list, the pipeline (SPEC-008) and the CSV export (SPEC-010) so all
three apply exactly the same authorised scope and allowlisted parameters.
"""

from dataclasses import dataclass, field

from django.contrib.auth import get_user_model
from django.db.models import CharField, Value
from django.db.models.functions import Coalesce, Concat

from apps.core.db import CaseFold
from apps.core.listing import resolve_sort

from .models import Client
from .scopes import visible_clients, with_last_contact

User = get_user_model()

SORTS = {
    "name": ("first_name", "last_name"),
    "value": "estimated_value",
    "created": "created_at",
    "last_contact": "last_contact",
}
DEFAULT_SORT = "-created"


@dataclass
class ClientFilters:
    query: str = ""
    status: str = ""
    owner: User | None = None
    sort: str = DEFAULT_SORT
    owners: list = field(default_factory=list)

    @property
    def is_filtered(self):
        return bool(self.query or self.status or self.owner)


def owner_options(user):
    """Owners an admin may filter by (any sales user, active or not). Sales: none."""
    if not user.is_admin:
        return User.objects.none()
    return User.objects.filter(role=User.Role.SALES).order_by("first_name", "last_name", "pk")


def filter_clients(request, *, allow_status=True, sorts=None, default_sort=DEFAULT_SORT):
    user = request.user
    clients = with_last_contact(visible_clients(user)).select_related("company", "assigned_to")
    filters = ClientFilters(owners=list(owner_options(user)))

    filters.query = request.GET.get("q", "").strip()
    if filters.query:
        # One case-folded haystack: "nombre apellidos | email | empresa".
        clients = clients.annotate(
            search_text=CaseFold(
                Concat(
                    "first_name",
                    Value(" "),
                    "last_name",
                    Value(" | "),
                    "email",
                    Value(" | "),
                    Coalesce("company__name", Value("")),
                    output_field=CharField(),
                )
            )
        ).filter(search_text__contains=filters.query.lower())

    if allow_status:
        status = request.GET.get("status", "")
        if status in Client.Status.values:
            filters.status = status
            clients = clients.filter(status=status)

    owner_id = request.GET.get("owner", "")
    if user.is_admin and owner_id.isdigit():
        filters.owner = next((o for o in filters.owners if o.pk == int(owner_id)), None)
        if filters.owner is not None:
            clients = clients.filter(assigned_to=filters.owner)

    filters.sort, ordering = resolve_sort(request, sorts or SORTS, default_sort)
    return clients.order_by(*ordering), filters
