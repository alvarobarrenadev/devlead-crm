"""Natural local periods for analytics (MET-03/05).

A period is the half-open interval [start, next_start) of aware datetimes in the
current time zone (Europe/Madrid), so the last instant of the previous period is
excluded and DST changes never move a boundary.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta

from django.utils import timezone

from .metrics import MONTH_ABBR, MONTH_NAMES

PERIODS = {"month": "Este mes", "quarter": "Trimestre", "year": "Año"}
DEFAULT_PERIOD = "month"


@dataclass(frozen=True)
class Period:
    key: str
    first_day: date
    next_first_day: date
    label: str
    granularity: str  # "day" or "month"

    @property
    def last_day(self):
        return self.next_first_day - timedelta(days=1)

    @property
    def start(self):
        return _aware(self.first_day)

    @property
    def end(self):
        """Exclusive upper bound."""
        return _aware(self.next_first_day)

    def buckets(self):
        """Every day (month period) or month (quarter/year) in the period, in order."""
        current, result = self.first_day, []
        while current < self.next_first_day:
            result.append(current)
            current = (
                current + timedelta(days=1)
                if self.granularity == "day"
                else _add_months(current, 1)
            )
        return result

    def bucket_label(self, bucket):
        if self.granularity == "day":
            return f"{bucket.day:02d}"
        return MONTH_ABBR[bucket.month - 1]

    def bucket_long_label(self, bucket):
        if self.granularity == "day":
            return f"{bucket:%d/%m/%Y}"
        return f"{MONTH_NAMES[bucket.month - 1]} {bucket.year}".capitalize()


def _aware(day):
    return datetime(day.year, day.month, day.day, tzinfo=timezone.get_current_timezone())


def _add_months(day, months):
    index = day.year * 12 + day.month - 1 + months
    return date(index // 12, index % 12 + 1, 1)


def resolve_period(key, today=None):
    """Unknown keys fall back to the current month (never an error)."""
    today = today or timezone.localdate()
    if key not in PERIODS:
        key = DEFAULT_PERIOD
    if key == "month":
        first = date(today.year, today.month, 1)
        return Period(
            key,
            first,
            _add_months(first, 1),
            f"{MONTH_NAMES[today.month - 1]} de {today.year}".capitalize(),
            "day",
        )
    if key == "quarter":
        quarter = (today.month - 1) // 3
        first = date(today.year, quarter * 3 + 1, 1)
        return Period(
            key, first, _add_months(first, 3), f"{quarter + 1}.º trimestre de {today.year}", "month"
        )
    first = date(today.year, 1, 1)
    return Period(key, first, date(today.year + 1, 1, 1), f"Año {today.year}", "month")
