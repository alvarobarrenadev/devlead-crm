"""SPEC-010: period statistics (MET-02..06, MET-08)."""

from datetime import date, datetime
from decimal import Decimal
from unittest import mock
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse

from apps.clients.models import Client
from apps.clients.scopes import visible_clients
from apps.clients.services import apply_status, reassign_clients
from apps.core.tests.factories import make_admin, make_client, make_sales
from apps.dashboard.metrics import acquisition_in_period, period_metrics
from apps.dashboard.periods import resolve_period

MADRID = ZoneInfo("Europe/Madrid")
NOW = datetime(2026, 11, 26, 12, 0, tzinfo=MADRID)
TODAY = date(2026, 11, 26)


def frozen(now=NOW):
    return mock.patch("django.utils.timezone.now", return_value=now)


def created(client, when):
    Client.objects.filter(pk=client.pk).update(created_at=when)


def closed(client, when):
    Client.objects.filter(pk=client.pk).update(closed_at=when)


class PeriodTests(TestCase):
    def test_met_03_natural_periods_and_fallback(self):
        month = resolve_period("month", TODAY)
        self.assertEqual(
            (month.first_day, month.next_first_day), (date(2026, 11, 1), date(2026, 12, 1))
        )
        quarter = resolve_period("quarter", TODAY)
        self.assertEqual(
            (quarter.first_day, quarter.next_first_day), (date(2026, 10, 1), date(2027, 1, 1))
        )
        year = resolve_period("year", TODAY)
        self.assertEqual(
            (year.first_day, year.next_first_day), (date(2026, 1, 1), date(2027, 1, 1))
        )
        self.assertEqual(resolve_period("decade", TODAY).key, "month")
        self.assertEqual(month.start, datetime(2026, 11, 1, tzinfo=MADRID))

    def test_met_05_buckets_day_for_month_and_month_for_quarter_year(self):
        self.assertEqual(len(resolve_period("month", TODAY).buckets()), 30)
        self.assertEqual(len(resolve_period("quarter", TODAY).buckets()), 3)
        self.assertEqual(len(resolve_period("year", TODAY).buckets()), 12)
        first_quarter = resolve_period("quarter", date(2027, 2, 10))
        self.assertEqual(first_quarter.buckets()[0], date(2027, 1, 1))


class PeriodMetricTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.month = resolve_period("month", TODAY)

    def test_met_03_boundaries_start_inclusive_next_start_exclusive(self):
        inside = make_client(self.ana, "Dentro", "X")
        created(inside, datetime(2026, 11, 1, 0, 0, tzinfo=MADRID))
        before = make_client(self.ana, "Antes", "X")
        created(before, datetime(2026, 10, 31, 23, 59, 59, tzinfo=MADRID))
        after = make_client(self.ana, "Despues", "X")
        created(after, datetime(2026, 12, 1, 0, 0, tzinfo=MADRID))
        won_inside = make_client(self.ana, "G", "X", status="won", estimated_value=Decimal("10.55"))
        closed(won_inside, datetime(2026, 11, 30, 23, 59, tzinfo=MADRID))
        created(won_inside, datetime(2026, 1, 5, tzinfo=MADRID))
        won_before = make_client(self.ana, "G2", "X", status="won", estimated_value=Decimal("99"))
        closed(won_before, datetime(2026, 10, 31, 23, 59, 59, tzinfo=MADRID))
        created(won_before, datetime(2026, 1, 5, tzinfo=MADRID))
        data = period_metrics(visible_clients(self.ana), self.month)
        self.assertEqual(data["new"], 1)
        self.assertEqual(data["won"], 1)
        self.assertEqual(data["won_value"], Decimal("10.55"))
        self.assertEqual(data["close_rate"], Decimal("100.0"))

    def test_met_03_changing_period_changes_results(self):
        old = make_client(self.ana, "Marzo", "X")
        created(old, datetime(2026, 3, 10, tzinfo=MADRID))
        clients = visible_clients(self.ana)
        self.assertEqual(period_metrics(clients, self.month)["new"], 0)
        self.assertEqual(period_metrics(clients, resolve_period("year", TODAY))["new"], 1)

    def test_met_06_reopen_and_won_lost_switch_follow_current_status(self):
        deal = make_client(self.ana, "D", "X")
        with frozen():
            apply_status(deal, "won")
        clients = visible_clients(self.ana)
        self.assertEqual(period_metrics(clients, self.month)["won"], 1)
        with frozen():
            apply_status(deal, "lost")
        data = period_metrics(clients, self.month)
        self.assertEqual((data["won"], data["lost"]), (0, 1))
        with frozen():
            apply_status(deal, "negotiation")
        data = period_metrics(clients, self.month)
        self.assertEqual((data["won"], data["lost"], data["has_closed"]), (0, 0, False))

    def test_met_05_daily_acquisition_with_zeros(self):
        first = make_client(self.ana, "Uno", "X")
        created(first, datetime(2026, 11, 3, 0, 15, tzinfo=MADRID))
        rows = acquisition_in_period(visible_clients(self.ana), self.month)
        self.assertEqual(len(rows), 30)
        self.assertEqual({row["bucket"]: row["count"] for row in rows}[date(2026, 11, 3)], 1)
        self.assertEqual(sum(row["count"] for row in rows), 1)


class AnalyticsViewTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.url = reverse("dashboard:analytics")

    def test_met_06_sales_scope_and_no_performance_table(self):
        make_client(self.ana, "Mia", "X", estimated_value=Decimal("10"))
        make_client(self.bruno, "Ajena", "X", estimated_value=Decimal("500"))
        self.client.force_login(self.ana)
        with frozen():
            response = self.client.get(self.url, {"period": "year", "owner": self.bruno.pk})
        self.assertEqual(response.context["metrics"]["new"], 1)
        self.assertEqual(response.context["snapshot"]["active_value"], Decimal("10"))
        self.assertIsNone(response.context["performance"])
        self.assertNotContains(response, "Rendimiento por comercial")

    def test_met_06_admin_performance_follows_current_assignment(self):
        deal = make_client(self.ana, "Deal", "X", estimated_value=Decimal("1200.40"))
        with frozen():
            apply_status(deal, "won")
        reassign_clients(actor=self.admin, clients=[deal], new_owner=self.bruno)
        self.client.force_login(self.admin)
        with frozen():
            response = self.client.get(self.url)
        rows = {row.username: row for row in response.context["performance"]}
        self.assertEqual(rows["bruno"].won, 1)
        self.assertEqual(rows["bruno"].won_value, Decimal("1200.40"))
        self.assertEqual(rows["ana"].won, 0)
        self.assertContains(response, "Rendimiento por comercial")

    def test_met_04_snapshot_independent_of_period(self):
        old = make_client(self.ana, "Viejo", "X", service="seo", estimated_value=Decimal("70"))
        created(old, datetime(2025, 5, 1, tzinfo=MADRID))
        self.client.force_login(self.ana)
        with frozen():
            month = self.client.get(self.url, {"period": "month"}).context
            year = self.client.get(self.url, {"period": "year"}).context
        self.assertEqual(month["snapshot"], year["snapshot"])
        self.assertEqual(month["services"], year["services"])
        self.assertEqual(month["metrics"]["new"], 0)

    def test_met_02_met_08_labels_and_invalid_period(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.url, {"period": "<script>"})
        self.assertEqual(response.context["period"].key, "month")
        self.assertContains(response, "Sin oportunidades cerradas en el periodo")
        self.assertContains(response, "Presupuesto estimado, no ingresos")
        self.assertContains(response, "Datos actuales")
