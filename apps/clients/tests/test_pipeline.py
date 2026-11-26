"""SPEC-008: pipeline board and status endpoint (PIP-01..09)."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest import mock
from zoneinfo import ZoneInfo

from django.test import Client as HttpClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.clients.models import Client
from apps.core.tests.factories import make_admin, make_client, make_followup, make_sales

FROZEN_NOW = datetime(2026, 11, 26, 10, 0, tzinfo=ZoneInfo("Europe/Madrid"))
TODAY = date(2026, 11, 26)


def frozen(now=FROZEN_NOW):
    return mock.patch("django.utils.timezone.now", return_value=now)


class StatusEndpointTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.client.force_login(self.ana)
        self.url = reverse("clients:status", args=[self.target.pk])

    def change(self, status, **extra):
        return self.client.post(self.url, {"status": status, **extra})

    def test_pip_03_active_to_won_sets_closed_at(self):
        with frozen():
            self.change("won")
        self.target.refresh_from_db()
        self.assertEqual(self.target.status, "won")
        self.assertEqual(self.target.closed_at, FROZEN_NOW)

    def test_pip_02_pip_04_reopen_clears_closed_at_and_any_jump_is_allowed(self):
        self.change("lost")
        self.change("new")
        self.target.refresh_from_db()
        self.assertEqual(self.target.status, "new")
        self.assertIsNone(self.target.closed_at)

    def test_pip_05_won_to_lost_updates_closed_at(self):
        with frozen():
            self.change("won")
        later = FROZEN_NOW + timedelta(days=2)
        with frozen(later):
            self.change("lost")
        self.target.refresh_from_db()
        self.assertEqual(self.target.closed_at, later)

    def test_pip_06_repeated_post_keeps_closed_at(self):
        with frozen():
            self.change("won")
        with frozen(FROZEN_NOW + timedelta(days=5)):
            self.change("won")
        self.target.refresh_from_db()
        self.assertEqual(self.target.closed_at, FROZEN_NOW)

    def test_pip_01_invalid_status_is_rejected_without_change(self):
        response = self.change("archived")
        self.assertEqual(response.status_code, 302)
        self.target.refresh_from_db()
        self.assertEqual(self.target.status, "new")
        messages = [str(m) for m in response.wsgi_request._messages]
        self.assertIn("Estado comercial no válido.", messages)

    def test_pip_08_foreign_client_is_404_and_unchanged(self):
        foreign = make_client(self.bruno, "Ajeno", "X")
        response = self.client.post(reverse("clients:status", args=[foreign.pk]), {"status": "won"})
        self.assertEqual(response.status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.status, "new")

    def test_pip_08_get_not_allowed_and_csrf_required(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        csrf_client = HttpClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.ana)
        self.assertEqual(csrf_client.post(self.url, {"status": "won"}).status_code, 403)
        self.target.refresh_from_db()
        self.assertEqual(self.target.status, "new")

    def test_redirect_keeps_safe_next_and_ignores_external(self):
        next_url = reverse("clients:pipeline") + "?q=elena"
        response = self.change("contacted", next=next_url)
        self.assertRedirects(response, next_url, fetch_redirect_response=False)
        response = self.change("contacted", next="https://evil.example/")
        self.assertRedirects(response, reverse("clients:pipeline"), fetch_redirect_response=False)

    def test_status_change_does_not_touch_other_fields_or_followups(self):
        followup = make_followup(self.target, due_date=timezone.localdate() + timedelta(days=1))
        self.change("won")
        followup.refresh_from_db()
        self.target.refresh_from_db()
        self.assertEqual(followup.status, "pending")
        self.assertEqual(self.target.assigned_to, self.ana)


class PipelineBoardTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.url = reverse("clients:pipeline")

    def columns(self, response):
        return {column["key"]: column for column in response.context["columns"]}

    def test_pip_07_six_columns_always_with_scoped_counts_and_decimal_sums(self):
        make_client(self.ana, "A1", "X", status="new", estimated_value=Decimal("100.10"))
        make_client(self.ana, "A2", "X", status="new", estimated_value=Decimal("0.20"))
        make_client(self.ana, "A3", "X", status="won", estimated_value=Decimal("50"))
        make_client(self.bruno, "B1", "X", status="new", estimated_value=Decimal("999"))
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        columns = self.columns(response)
        self.assertEqual(list(columns), list(Client.Status.values))
        self.assertEqual(columns["new"]["count"], 2)
        self.assertEqual(columns["new"]["total"], Decimal("100.30"))
        self.assertEqual(columns["won"]["total"], Decimal("50"))
        self.assertEqual(columns["lost"]["count"], 0)
        self.assertNotContains(response, "B1 X")

    def test_pip_07_filters_apply_to_cards_and_totals(self):
        make_client(self.ana, "Lucía", "X", estimated_value=Decimal("10"))
        make_client(self.bruno, "Lucas", "X", estimated_value=Decimal("20"))
        make_client(self.bruno, "Pablo", "X", estimated_value=Decimal("40"))
        self.client.force_login(self.admin)
        columns = self.columns(self.client.get(self.url, {"owner": self.bruno.pk}))
        self.assertEqual(columns["new"]["total"], Decimal("60"))
        columns = self.columns(self.client.get(self.url, {"owner": self.bruno.pk, "q": "luc"}))
        self.assertEqual(columns["new"]["count"], 1)
        self.assertEqual(columns["new"]["total"], Decimal("20"))
        # A status filter cannot hide structural columns.
        columns = self.columns(self.client.get(self.url, {"status": "won"}))
        self.assertEqual(columns["new"]["count"], 3)

    def test_pip_07_sales_cannot_use_owner_filter(self):
        make_client(self.bruno, "Ajeno", "X")
        self.client.force_login(self.ana)
        response = self.client.get(self.url, {"owner": self.bruno.pk})
        self.assertNotContains(response, "Ajeno")

    def test_pip_09_card_shows_pending_followup_only(self):
        with_pending = make_client(self.ana, "Con", "Pendiente")
        with_completed = make_client(self.ana, "Sin", "Pendiente")
        make_followup(with_pending, due_date=TODAY)
        make_followup(with_completed, due_date=TODAY + timedelta(days=1), status="completed")
        self.client.force_login(self.ana)
        with frozen():
            response = self.client.get(self.url)
        cards = {card.first_name: card for card in self.columns(response)["new"]["cards"]}
        self.assertEqual(cards["Con"].pending_followup.due_date, TODAY)
        self.assertIsNone(cards["Sin"].pending_followup)
        self.assertContains(response, "Próx.: 26/11/2026")
        self.assertNotContains(response, "Próx.: 27/11/2026")

    def test_board_escapes_client_data(self):
        make_client(self.ana, "<script>x</script>", "X")
        self.client.force_login(self.ana)
        self.assertNotContains(self.client.get(self.url), "<script>x</script>")
