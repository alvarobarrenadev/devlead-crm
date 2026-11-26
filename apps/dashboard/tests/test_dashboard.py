"""SPEC-009: dashboard metrics and view (MET-01, 02, 05, 06, 07, 08)."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest import mock
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse

from apps.clients.models import Client
from apps.clients.scopes import visible_clients
from apps.core.tests.factories import (
    make_admin,
    make_client,
    make_followup,
    make_interaction,
    make_sales,
)
from apps.dashboard.metrics import (
    close_rate,
    last_months,
    monthly_acquisition,
    portfolio_snapshot,
    status_distribution,
)

MADRID = ZoneInfo("Europe/Madrid")
FROZEN_NOW = datetime(2026, 11, 26, 12, 0, tzinfo=MADRID)
TODAY = date(2026, 11, 26)


def frozen(now=FROZEN_NOW):
    return mock.patch("django.utils.timezone.now", return_value=now)


def set_created(client, when):
    Client.objects.filter(pk=client.pk).update(created_at=when)


class MetricFormulaTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")

    def build_reference_fixture(self, owner):
        for index in range(12):
            make_client(owner, f"Activo{index}", "X", estimated_value=Decimal("100.25"))
        make_client(owner, "Ganado1", "X", status="won", estimated_value=Decimal("1000.10"))
        make_client(owner, "Ganado2", "X", status="won", estimated_value=Decimal("0.05"))
        make_client(owner, "Perdido1", "X", status="lost")
        make_client(owner, "Perdido2", "X", status="lost")

    def test_met_01_met_02_reference_fixture_16_12_2_50(self):
        self.build_reference_fixture(self.ana)
        data = portfolio_snapshot(visible_clients(self.ana))
        self.assertEqual(data["total"], 16)
        self.assertEqual(data["active"], 12)
        self.assertEqual(data["won"], 2)
        self.assertEqual(data["close_rate"], Decimal("50.0"))
        self.assertEqual(data["active_value"], Decimal("1203.00"))

    def test_met_08_won_value_keeps_cents_as_decimal(self):
        self.build_reference_fixture(self.ana)
        won_value = portfolio_snapshot(visible_clients(self.ana))["won_value"]
        self.assertIsInstance(won_value, Decimal)
        self.assertEqual(won_value, Decimal("1000.15"))

    def test_met_02_zero_denominator_and_actives_excluded(self):
        make_client(self.ana, "Solo", "Activo")
        data = portfolio_snapshot(visible_clients(self.ana))
        self.assertEqual(data["close_rate"], Decimal("0"))
        self.assertFalse(data["has_closed"])
        self.assertEqual(close_rate(1, 2), Decimal("33.3"))
        self.assertEqual(close_rate(2, 1), Decimal("66.7"))

    def test_met_02_empty_scope_returns_zeros(self):
        data = portfolio_snapshot(visible_clients(self.ana))
        self.assertEqual((data["total"], data["active_value"]), (0, Decimal("0")))

    def test_status_distribution_has_six_rows(self):
        make_client(self.ana, "A", "X", status="won")
        rows = status_distribution(visible_clients(self.ana))
        self.assertEqual([row["key"] for row in rows], list(Client.Status.values))
        self.assertEqual({row["key"]: row["pct"] for row in rows}["won"], 100)


class MonthlyAcquisitionTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")

    def test_met_05_six_natural_months_with_zeros(self):
        with frozen():
            rows = monthly_acquisition(visible_clients(self.ana))
        self.assertEqual([row["month"] for row in rows], last_months(6, TODAY))
        self.assertEqual(rows[0]["month"], date(2026, 6, 1))
        self.assertEqual(rows[-1]["month"], date(2026, 11, 1))
        self.assertTrue(all(row["count"] == 0 for row in rows))

    def test_met_05_year_change_and_local_month_boundaries(self):
        jan = datetime(2027, 1, 15, 12, 0, tzinfo=MADRID)
        # 31/12/2026 23:30 in Madrid is still December locally (22:30 UTC).
        december_late = make_client(self.ana, "Dic", "X")
        set_created(december_late, datetime(2026, 12, 31, 23, 30, tzinfo=MADRID))
        # 01/11/2026 00:30 Madrid is 31/10 in UTC but belongs to November.
        november_early = make_client(self.ana, "Nov", "X")
        set_created(november_early, datetime(2026, 11, 1, 0, 30, tzinfo=MADRID))
        # Older than the six-month window: ignored.
        old = make_client(self.ana, "Old", "X")
        set_created(old, datetime(2026, 7, 31, 23, 0, tzinfo=MADRID))
        current = make_client(self.ana, "Ene", "X")
        set_created(current, jan)
        with frozen(jan):
            rows = monthly_acquisition(visible_clients(self.ana))
        counts = {row["month"]: row["count"] for row in rows}
        self.assertEqual(list(counts)[0], date(2026, 8, 1))
        self.assertEqual(counts[date(2026, 11, 1)], 1)
        self.assertEqual(counts[date(2026, 12, 1)], 1)
        self.assertEqual(counts[date(2027, 1, 1)], 1)
        self.assertEqual(sum(counts.values()), 3)
        self.assertEqual(rows[-1]["label"], "ene 27")


class DashboardViewTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.url = reverse("dashboard:index")

    def test_met_06_sales_sees_only_own_metrics_activity_and_followups(self):
        mine = make_client(self.ana, "Propia", "X", estimated_value=Decimal("10"))
        foreign = make_client(self.bruno, "Ajena", "X", estimated_value=Decimal("999"))
        make_interaction(foreign, self.bruno, description="Secreto de Bruno")
        make_followup(foreign, due_date=TODAY)
        make_followup(mine, due_date=TODAY)
        self.client.force_login(self.ana)
        with frozen():
            response = self.client.get(self.url)
        self.assertEqual(response.context["snapshot"]["total"], 1)
        self.assertEqual(response.context["snapshot"]["active_value"], Decimal("10"))
        self.assertNotContains(response, "Secreto de Bruno")
        self.assertNotContains(response, "Ajena")
        self.assertEqual(response.context["followups"]["today"]["count"], 1)

    def test_met_06_admin_sees_global_metrics(self):
        make_client(self.ana, "A", "X")
        make_client(self.bruno, "B", "X")
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(self.url).context["snapshot"]["total"], 2)

    def test_met_06_reopening_removes_close_from_counts(self):
        won = make_client(self.ana, "G", "X", status="won")
        make_client(self.ana, "P", "X", status="lost")
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(self.url).context["snapshot"]["close_rate"], 50)
        won.status = "negotiation"
        won.closed_at = None
        won.save()
        snapshot = self.client.get(self.url).context["snapshot"]
        self.assertEqual(snapshot["won"], 0)
        self.assertEqual(snapshot["close_rate"], 0)

    def test_met_07_activity_max_five_newest_first(self):
        target = make_client(self.ana, "Elena", "Ruiz")
        base = FROZEN_NOW - timedelta(days=10)
        for index in range(7):
            make_interaction(
                target,
                self.ana,
                description=f"Contacto {index}",
                occurred_at=base + timedelta(days=index),
            )
        self.client.force_login(self.ana)
        with frozen():
            activity = self.client.get(self.url).context["activity"]
        self.assertEqual(
            [i.description for i in activity], [f"Contacto {i}" for i in (6, 5, 4, 3, 2)]
        )

    def test_met_07_five_per_category_with_counts_and_links(self):
        for index in range(7):
            client = make_client(self.ana, f"Hoy{index}", "X")
            make_followup(client, due_date=TODAY)
        overdue = make_client(self.ana, "Vencido", "X")
        make_followup(overdue, due_date=TODAY - timedelta(days=1))
        upcoming = make_client(self.ana, "Futuro", "X")
        make_followup(upcoming, due_date=TODAY + timedelta(days=3))
        self.client.force_login(self.ana)
        with frozen():
            response = self.client.get(self.url)
        groups = response.context["followups"]
        self.assertEqual(len(groups["today"]["items"]), 5)
        self.assertEqual(groups["today"]["count"], 7)
        self.assertEqual(groups["overdue"]["count"], 1)
        self.assertEqual(groups["upcoming"]["count"], 1)
        for category in ("overdue", "today", "upcoming"):
            self.assertContains(response, f"{reverse('followups:list')}?category={category}")

    def test_met_08_won_value_labelled_as_estimate_and_zero_rate_explained(self):
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        self.assertContains(response, "estimado")
        self.assertContains(response, "Sin oportunidades cerradas")

    def test_chart_data_is_json_script_and_escaped(self):
        make_client(self.ana, "</script><script>alert(1)</script>", "X")
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        self.assertContains(response, 'id="acquisition-data"')
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_anonymous_redirects_to_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)
