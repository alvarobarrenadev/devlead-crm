from django.shortcuts import render

from apps.clients.scopes import visible_clients, visible_followups, visible_interactions

from .metrics import (
    monthly_acquisition,
    pending_by_category,
    portfolio_snapshot,
    recent_activity,
    status_distribution,
)


def index(request):
    """Current snapshot of the user's portfolio and today's work (SPEC-009)."""
    clients = visible_clients(request.user)
    acquisition = monthly_acquisition(clients)
    return render(
        request,
        "dashboard/index.html",
        {
            "snapshot": portfolio_snapshot(clients),
            "statuses": status_distribution(clients),
            "acquisition": acquisition,
            "acquisition_chart": {
                "labels": [row["label"] for row in acquisition],
                "values": [row["count"] for row in acquisition],
            },
            "activity": recent_activity(visible_interactions(request.user)),
            "followups": pending_by_category(visible_followups(request.user)),
        },
    )
