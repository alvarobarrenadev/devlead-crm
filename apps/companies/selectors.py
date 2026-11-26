"""Authorised company querysets (SEC-01).

Admins see every company. Sales users only see companies linked to at least one
of their own clients (COM-05); that relation is connected in SPEC-005, so until
then a sales user sees none rather than gaining temporary extra access.
"""

from .models import Company


def visible_companies(user):
    if not user.is_authenticated or not user.is_active:
        return Company.objects.none()
    if user.is_admin:
        return Company.objects.all()
    return Company.objects.none()
