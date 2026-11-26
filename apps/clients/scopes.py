"""Central authorisation scopes (SEC-01, permissions.md).

Every client-derived query starts here. Sales users only reach clients currently
assigned to them; admins reach every client. Anything else sees nothing.
"""

from .models import Client


def visible_clients(user):
    if not user.is_authenticated or not user.is_active:
        return Client.objects.none()
    if user.is_admin:
        return Client.objects.all()
    if user.is_sales:
        return Client.objects.filter(assigned_to=user)
    return Client.objects.none()
