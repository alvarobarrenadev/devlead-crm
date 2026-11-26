from django.shortcuts import render

from apps.clients.scopes import visible_clients, visible_followups, visible_interactions

from .metrics import (
    acquisition_in_period,
    monthly_acquisition,
    pending_by_category,
    performance_by_sales,
    period_metrics,
    portfolio_snapshot,
    recent_activity,
    service_distribution,
    status_distribution,
    status_values,
)
from .periods import PERIODS, resolve_period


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


def analytics(request):
    """Period statistics (SPEC-010). Snapshots are labelled as current data."""
    period = resolve_period(request.GET.get("period", ""))
    clients = visible_clients(request.user)
    acquisition = acquisition_in_period(clients, period)
    return render(
        request,
        "dashboard/analytics.html",
        {
            "period": period,
            "periods": PERIODS.items(),
            "metrics": period_metrics(clients, period),
            "snapshot": portfolio_snapshot(clients),
            "services": service_distribution(clients),
            "statuses": status_values(clients),
            "acquisition": acquisition,
            "acquisition_chart": {
                "labels": [row["label"] for row in acquisition],
                "values": [row["count"] for row in acquisition],
            },
            "performance": performance_by_sales(period) if request.user.is_admin else None,
        },
    )
