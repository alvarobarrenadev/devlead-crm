"""CSV export of the authorised client list (CSV-01..03, SEC-07)."""

import csv

from django.http import HttpResponse
from django.utils import timezone

HEADERS = [
    "Nombre",
    "Apellidos",
    "Email",
    "Teléfono",
    "Cargo",
    "Empresa",
    "Servicio",
    "Estado comercial",
    "Valor estimado",
    "Comercial responsable",
    "Fecha de creación",
    "Último contacto",
]
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")


def neutralize_formula(value):
    """Prefix an apostrophe when a spreadsheet could read the cell as a formula.

    Covers leading =, +, -, @, tab, CR and LF, and the same characters hidden
    behind leading spaces. The original text is kept after the apostrophe.
    """
    text = "" if value is None else str(value)
    if text.startswith(FORMULA_PREFIXES) or text.lstrip(" ").startswith(FORMULA_PREFIXES):
        return "'" + text
    return text


def format_decimal(value):
    """Spanish decimal with two decimals and no currency symbol: 12500,50."""
    return f"{value:.2f}".replace(".", ",")


def format_date(value):
    return timezone.localtime(value).strftime("%d/%m/%Y") if value else ""


def client_row(client):
    text = [
        client.first_name,
        client.last_name,
        client.email,
        client.phone,
        client.position,
        client.company.name if client.company_id else "",
        client.get_service_display(),
        client.get_status_display(),
    ]
    return [
        *(neutralize_formula(value) for value in text),
        format_decimal(client.estimated_value),
        neutralize_formula(client.assigned_to.get_full_name()),
        format_date(client.created_at),
        format_date(client.last_contact),
    ]


def export_response(clients):
    filename = f"devlead-clientes-{timezone.localdate():%Y-%m-%d}.csv"
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.write("﻿")
    writer = csv.writer(response, delimiter=";", quoting=csv.QUOTE_MINIMAL, lineterminator="\r\n")
    writer.writerow(HEADERS)
    for client in clients.iterator(chunk_size=500):
        writer.writerow(client_row(client))
    return response
