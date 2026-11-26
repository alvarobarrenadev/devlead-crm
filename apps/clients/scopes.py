"""Central authorisation scopes (SEC-01, permissions.md).

Every client-derived query starts here. Sales users only reach clients currently
assigned to them; admins reach every client. Anything else sees nothing.
"""

from django.db.models import Max, Q

from .models import Client


def visible_clients(user):
    if not user.is_authenticated or not user.is_active:
        return Client.objects.none()
    if user.is_admin:
        return Client.objects.all()
    if user.is_sales:
        return Client.objects.filter(assigned_to=user)
    return Client.objects.none()


def with_last_contact(queryset):
    """Annotate ``last_contact`` = latest contact interaction (INT-09/10/11).

    Internal notes never count; nothing is stored on the client.
    """
    from apps.interactions.models import Interaction

    return queryset.annotate(
        last_contact=Max(
            "interactions__occurred_at",
            filter=Q(interactions__type__in=Interaction.CONTACT_TYPES),
        )
    )


def visible_interactions(user):
    from apps.interactions.models import Interaction

    return Interaction.objects.filter(client__in=visible_clients(user))


def visible_followups(user):
    from apps.followups.models import FollowUp

    return FollowUp.objects.filter(client__in=visible_clients(user))
