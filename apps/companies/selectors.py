"""Authorised company querysets and aggregates (SEC-01, COM-05, COM-06, COM-08).

Admins see every company. Sales users only see companies linked to at least one of
their own clients. Counts and sums are always computed over authorised clients only,
never over the unfiltered reverse relation.
"""

from django.db.models import Count, DecimalField, Q, Sum, Value
from django.db.models.functions import Coalesce

from .models import Company


def visible_companies(user):
    from apps.clients.scopes import visible_clients

    if not user.is_authenticated or not user.is_active:
        return Company.objects.none()
    if user.is_admin:
        return Company.objects.all()
    return Company.objects.filter(pk__in=visible_clients(user).values("company_id"))


def client_filter(user, prefix="clients__"):
    """Q restricting a company->clients join to the user's authorised clients."""
    if user.is_admin:
        return Q()
    return Q(**{f"{prefix}assigned_to": user})


def with_client_stats(queryset, user):
    condition = client_filter(user)
    return queryset.annotate(
        client_count=Count("clients", filter=condition),
        total_value=Coalesce(
            Sum("clients__estimated_value", filter=condition),
            Value(0),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        ),
    )
