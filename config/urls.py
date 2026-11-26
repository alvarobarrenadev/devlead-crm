"""Root URL configuration for DevLead CRM."""

from django.urls import include, path

urlpatterns = [
    path("", include("apps.accounts.urls")),
    path("", include("apps.dashboard.urls")),
    path("clients/", include("apps.clients.urls")),
    path("companies/", include("apps.companies.urls")),
    path("interactions/", include("apps.interactions.urls")),
    path("followups/", include("apps.followups.urls")),
]

handler403 = "apps.core.views.permission_denied"
handler404 = "apps.core.views.page_not_found"
handler500 = "apps.core.views.server_error"
