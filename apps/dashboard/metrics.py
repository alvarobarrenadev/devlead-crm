"""Scoped commercial metrics (MET-01..08). Shared by the dashboard and analytics.

Every function receives an already authorised queryset (``visible_clients(user)``
or something derived from it), so no metric can leak data outside the user's scope.
Money stays ``Decimal`` end to end; nothing is computed in the browser.
"""

from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Count, DecimalField, Q, Sum, Value
from django.db.models.functions import Coalesce, TruncMonth
from django.utils import timezone

from apps.clients.models import Client

ZERO = Decimal("0.00")
MONTH_ABBR = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MONTH_NAMES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def _money_sum(condition=None):
    return Coalesce(
        Sum("estimated_value", filter=condition),
        Value(ZERO),
        output_field=DecimalField(max_digits=12, decimal_places=2),
    )


def close_rate(won, lost):
    """MET-02: won / (won + lost) * 100, one decimal. No closed deals -> 0 (flagged)."""
    closed = won + lost
    if not closed:
        return Decimal("0")
    return (Decimal(won) * 100 / closed).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)


def portfolio_snapshot(clients):
    """MET-01/04/08: current portfolio, never filtered by period."""
    active = Q(status__in=Client.ACTIVE_STATUSES)
    won = Q(status=Client.Status.WON)
    data = clients.aggregate(
        total=Count("pk"),
        active=Count("pk", filter=active),
        active_value=_money_sum(active),
        won=Count("pk", filter=won),
        won_value=_money_sum(won),
        lost=Count("pk", filter=Q(status=Client.Status.LOST)),
    )
    data["close_rate"] = close_rate(data["won"], data["lost"])
    data["has_closed"] = bool(data["won"] or data["lost"])
    return data


def status_distribution(clients):
    counts = dict(clients.order_by().values_list("status").annotate(n=Count("pk")))
    total = sum(counts.values())
    return [
        {
            "key": value,
            "label": label,
            "count": counts.get(value, 0),
            "pct": round(counts.get(value, 0) * 100 / total) if total else 0,
        }
        for value, label in Client.Status.choices
    ]


def last_months(count, today=None):
    """First day of the last ``count`` natural months, the current one included."""
    today = today or timezone.localdate()
    year, month = today.year, today.month
    months = []
    for _ in range(count):
        months.append(date(year, month, 1))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    return list(reversed(months))


def monthly_acquisition(clients, months=6, today=None):
    """MET-05: new clients per local month by ``created_at``, empty months as zero."""
    buckets = last_months(months, today)
    local_tz = timezone.get_current_timezone()
    start = datetime(buckets[0].year, buckets[0].month, 1, tzinfo=local_tz)
    rows = (
        clients.filter(created_at__gte=start)
        .annotate(month=TruncMonth("created_at", tzinfo=local_tz))
        .order_by()
        .values_list("month")
        .annotate(n=Count("pk"))
    )
    counts = {timezone.localtime(month, local_tz).date(): n for month, n in rows}
    return [
        {
            "month": bucket,
            "label": f"{MONTH_ABBR[bucket.month - 1]} {bucket:%y}",
            "long_label": f"{MONTH_NAMES[bucket.month - 1]} {bucket.year}",
            "count": counts.get(bucket, 0),
        }
        for bucket in buckets
    ]


def recent_activity(interactions, limit=5):
    """MET-07: latest interactions by occurred_at."""
    return list(
        interactions.select_related("client", "created_by").order_by("-occurred_at", "-pk")[:limit]
    )


def pending_by_category(followups, limit=5, today=None):
    """MET-07: up to ``limit`` pending follow-ups per category, with full counts."""
    today = today or timezone.localdate()
    pending = followups.filter(status="pending").select_related("client", "client__company")
    groups = {
        "overdue": pending.filter(due_date__lt=today),
        "today": pending.filter(due_date=today),
        "upcoming": pending.filter(due_date__gt=today),
    }
    return {
        key: {"items": list(qs.order_by("due_date", "pk")[:limit]), "count": qs.count()}
        for key, qs in groups.items()
    }


def period_metrics(clients, period):
    """MET-03: new clients by created_at; won/lost/won value/rate by closed_at.

    Closures count by the *current* status, so reopening a deal removes it (MET-06).
    """
    in_period = Q(created_at__gte=period.start, created_at__lt=period.end)
    closed_in = Q(closed_at__gte=period.start, closed_at__lt=period.end)
    won = closed_in & Q(status=Client.Status.WON)
    lost = closed_in & Q(status=Client.Status.LOST)
    data = clients.aggregate(
        new=Count("pk", filter=in_period),
        won=Count("pk", filter=won),
        lost=Count("pk", filter=lost),
        won_value=_money_sum(won),
    )
    data["close_rate"] = close_rate(data["won"], data["lost"])
    data["has_closed"] = bool(data["won"] or data["lost"])
    return data


def acquisition_in_period(clients, period):
    """MET-05: new clients per day (month) or per month (quarter/year), zeros included."""
    from django.db.models.functions import TruncDay

    local_tz = timezone.get_current_timezone()
    trunc = TruncDay if period.granularity == "day" else TruncMonth
    rows = (
        clients.filter(created_at__gte=period.start, created_at__lt=period.end)
        .annotate(bucket=trunc("created_at", tzinfo=local_tz))
        .order_by()
        .values_list("bucket")
        .annotate(n=Count("pk"))
    )
    counts = {timezone.localtime(bucket, local_tz).date(): n for bucket, n in rows}
    return [
        {
            "bucket": bucket,
            "label": period.bucket_label(bucket),
            "long_label": period.bucket_long_label(bucket),
            "count": counts.get(bucket, 0),
        }
        for bucket in period.buckets()
    ]


def service_distribution(clients):
    """MET-04: current snapshot by service (services with no clients are omitted)."""
    counts = dict(clients.order_by().values_list("service").annotate(n=Count("pk")))
    total = sum(counts.values())
    return [
        {
            "key": value,
            "label": label,
            "count": counts[value],
            "pct": round(counts[value] * 100 / total),
        }
        for value, label in Client.Service.choices
        if counts.get(value)
    ]


def status_values(clients):
    """Current count and estimated value per status (MET-04), six rows always."""
    rows = {
        status: (n, value)
        for status, n, value in clients.order_by()
        .values_list("status")
        .annotate(n=Count("pk"), value=_money_sum())
    }
    total = sum(n for n, _ in rows.values())
    return [
        {
            "key": key,
            "label": label,
            "count": rows.get(key, (0, ZERO))[0],
            "value": rows.get(key, (0, ZERO))[1],
            "pct": round(rows.get(key, (0, ZERO))[0] * 100 / total) if total else 0,
        }
        for key, label in Client.Status.choices
    ]


def performance_by_sales(period):
    """MET-06 (admin only): attribution by *current* assignment, period closures.

    Lists active sales users and inactive ones that still hold clients.
    """
    from django.contrib.auth import get_user_model

    user_model = get_user_model()
    rel = "assigned_clients"
    closed_in = Q(**{f"{rel}__closed_at__gte": period.start, f"{rel}__closed_at__lt": period.end})
    won = closed_in & Q(**{f"{rel}__status": Client.Status.WON})
    lost = closed_in & Q(**{f"{rel}__status": Client.Status.LOST})
    rows = (
        user_model.objects.filter(role=user_model.Role.SALES)
        .annotate(
            portfolio=Count(rel),
            active=Count(rel, filter=Q(**{f"{rel}__status__in": Client.ACTIVE_STATUSES})),
            won=Count(rel, filter=won),
            lost=Count(rel, filter=lost),
            won_value=Coalesce(
                Sum(f"{rel}__estimated_value", filter=won),
                Value(ZERO),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            ),
        )
        .order_by("-won_value", "first_name", "last_name", "pk")
    )
    result = [row for row in rows if row.is_active or row.portfolio]
    for row in result:
        row.close_rate = close_rate(row.won, row.lost)
    return result
