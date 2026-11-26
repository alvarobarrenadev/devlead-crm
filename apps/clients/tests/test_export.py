"""SPEC-010: CSV export (CSV-01..03, SEC-07)."""

import csv
import io
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.clients.export import HEADERS, neutralize_formula
from apps.clients.models import Client
from apps.clients.services import reassign_clients
from apps.core.tests.factories import (
    make_admin,
    make_client,
    make_company,
    make_interaction,
    make_sales,
)

MADRID = ZoneInfo("Europe/Madrid")


def parse(response):
    body = response.content.decode("utf-8")
    assert body.startswith("﻿")
    return list(csv.reader(io.StringIO(body[1:]), delimiter=";"))


class ExportTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana", first_name="Ana", last_name="Soler")
        self.bruno = make_sales("bruno")
        self.url = reverse("clients:export")

    def test_csv_01_exports_every_filtered_row_not_just_a_page(self):
        for index in range(9):
            make_client(self.ana, f"C{index}", "X")
        make_client(self.bruno, "Ajeno", "X")
        self.client.force_login(self.ana)
        rows = parse(self.client.get(self.url))
        self.assertEqual(rows[0], HEADERS)
        self.assertEqual(len(rows) - 1, 9)
        self.assertNotIn("Ajeno", [row[0] for row in rows])

    def test_csv_01_reuses_list_filters_and_order(self):
        make_client(self.ana, "Barato", "X", estimated_value=Decimal("10"), status="won")
        make_client(self.ana, "Caro", "X", estimated_value=Decimal("999"), status="won")
        make_client(self.ana, "Nuevo", "X")
        self.client.force_login(self.ana)
        rows = parse(self.client.get(self.url, {"status": "won", "sort": "value"}))
        self.assertEqual([row[0] for row in rows[1:]], ["Barato", "Caro"])
        rows = parse(self.client.get(self.url, {"q": "car"}))
        self.assertEqual([row[0] for row in rows[1:]], ["Caro"])

    def test_csv_01_manipulated_owner_filter_and_reassignment(self):
        target = make_client(self.bruno, "Secreto", "B")
        self.client.force_login(self.ana)
        rows = parse(self.client.get(self.url, {"owner": self.bruno.pk, "q": "secreto"}))
        self.assertEqual(len(rows), 1)
        reassign_clients(actor=self.admin, clients=[target], new_owner=self.ana)
        rows = parse(self.client.get(self.url))
        self.assertEqual([row[0] for row in rows[1:]], ["Secreto"])

    def test_csv_02_format_name_bom_columns_accents_quotes_newlines(self):
        company = make_company('Panadería "La Espiga"')
        client = make_client(
            self.ana,
            "Lucía",
            "Martín; Ruiz",
            email="lucia@correo.es",
            phone="600 000 000",
            position="Directora\nde marketing",
            company=company,
            service="web",
            status="negotiation",
            estimated_value=Decimal("12500.5"),
        )
        Client.objects.filter(pk=client.pk).update(
            created_at=datetime(2026, 3, 1, 0, 30, tzinfo=MADRID)
        )
        make_interaction(client, self.ana, occurred_at=timezone.now() - timedelta(days=1))
        self.client.force_login(self.ana)
        response = self.client.get(self.url)
        self.assertEqual(response["Content-Type"], "text/csv; charset=utf-8")
        self.assertEqual(
            response["Content-Disposition"],
            f'attachment; filename="devlead-clientes-{timezone.localdate():%Y-%m-%d}.csv"',
        )
        row = parse(response)[1]
        self.assertEqual(
            row[:11],
            [
                "Lucía",
                "Martín; Ruiz",
                "lucia@correo.es",
                "600 000 000",
                "Directora\nde marketing",
                'Panadería "La Espiga"',
                "Desarrollo web",
                "En negociación",
                "12500,50",
                "Ana Soler",
                "01/03/2026",
            ],
        )
        self.assertEqual(row[11], f"{timezone.localdate() - timedelta(days=1):%d/%m/%Y}")

    def test_csv_02_optional_fields_and_missing_last_contact_are_empty(self):
        make_client(self.ana, "Solo", "Tel", email="", phone="+34 600")
        self.client.force_login(self.ana)
        row = parse(self.client.get(self.url))[1]
        self.assertEqual((row[2], row[4], row[5], row[11]), ("", "", "", ""))

    def test_csv_03_formulas_neutralized_and_legit_text_kept(self):
        dangerous = ["=1+1", "+cmd", "-2+3", "@SUM(A1)", "\tx", "\rx", "\nx", "   =HYPERLINK()"]
        for value in dangerous:
            with self.subTest(value=value):
                self.assertEqual(neutralize_formula(value), "'" + value)
        for value in ("Lucía", "Café = bueno", "", "100"):
            with self.subTest(value=value):
                self.assertEqual(neutralize_formula(value), value)
        make_client(self.ana, '=HYPERLINK("x")', "X", notes="irrelevante")
        self.client.force_login(self.ana)
        row = parse(self.client.get(self.url))[1]
        self.assertEqual(row[0], '\'=HYPERLINK("x")')

    def test_export_requires_login_and_get(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.ana)
        self.assertEqual(self.client.post(self.url).status_code, 405)
