"""Load the local demo dataset (VAL-01, deployment.md "Seed demo").

Local only: refuses to run with DEBUG off unless ``--allow-non-debug`` is given.
Idempotent: every record has a stable natural key; existing demo records are kept
as they are (never overwritten) and nothing outside the demo set is touched. If a
key is already used by non-demo data the whole run aborts and rolls back.
"""

import os
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.clients.models import Client
from apps.companies.models import Company
from apps.core import demo_data as data
from apps.followups.models import FollowUp
from apps.interactions.models import Interaction

PASSWORD_ENV = "DEVLEAD_DEMO_PASSWORD"  # noqa: S105 - variable name, not a secret


class Command(BaseCommand):
    help = "Carga los datos de demostración locales (idempotente; nunca en producción)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            help=f"Contraseña de las cuentas demo (o variable de entorno {PASSWORD_ENV}).",
        )
        parser.add_argument(
            "--allow-non-debug",
            action="store_true",
            help="Permite ejecutar con DEBUG desactivado en un entorno local controlado.",
        )

    def handle(self, *args, **options):
        if not settings.DEBUG and not options["allow_non_debug"]:
            raise CommandError(
                "seed_demo solo se ejecuta en local con DEBUG activo. "
                "Usa --allow-non-debug únicamente en un entorno local controlado."
            )
        password = options["password"] or os.environ.get(PASSWORD_ENV, "")
        if not password:
            raise CommandError(f"Indica la contraseña demo con --password o {PASSWORD_ENV}.")
        try:
            validate_password(password)
        except ValidationError as error:
            raise CommandError(" ".join(error.messages)) from error

        self.shift = timezone.localdate() - data.REFERENCE_DAY
        self.created = {
            "usuarios": 0,
            "empresas": 0,
            "clientes": 0,
            "interacciones": 0,
            "seguimientos": 0,
        }
        with transaction.atomic():
            users = self.seed_users(password)
            companies = self.seed_companies()
            clients = self.seed_clients(users, companies)
            sources = self.seed_interactions(users, clients)
            self.seed_followups(clients, sources)
        summary = ", ".join(f"{count} {name}" for name, count in self.created.items())
        self.stdout.write(self.style.SUCCESS(f"Datos demo listos. Creados: {summary}."))

    # -- helpers ---------------------------------------------------------------
    def day(self, value):
        return date.fromisoformat(value) + self.shift

    def moment(self, value):
        """Shift a local 'YYYY-MM-DD[THH:MM]' to an aware datetime, never in the future."""
        if "T" in value:
            day_part, time_part = value.split("T")
            clock = time.fromisoformat(time_part)
        else:
            day_part, clock = value, time(9, 0)
        local = datetime.combine(self.day(day_part), clock)
        aware = timezone.make_aware(local, timezone.get_current_timezone())
        return min(aware, timezone.now())

    def collision(self, what, key):
        raise CommandError(
            f"Ya existe {what} «{key}» que no pertenece a los datos demo. No se ha modificado nada."
        )

    # -- seeders -----------------------------------------------------------------
    def seed_users(self, password):
        user_model = get_user_model()
        users = {}
        for username, first, last, role, active in data.USERS:
            email = f"{first.lower()}.{_ascii(last).lower()}@{data.EMAIL_DOMAIN}"
            user = user_model.objects.filter(username__iexact=username).first()
            if user is None:
                user = user_model(
                    username=username,
                    first_name=first,
                    last_name=last,
                    email=email,
                    role=role,
                    is_active=active,
                )
                user.set_password(password)
                user.save()
                self.created["usuarios"] += 1
            elif user.email.lower() != email:
                self.collision("el usuario", username)
            users[username] = user
        return users

    def seed_companies(self):
        companies = []
        for name, sector, slug, phone, address, description in data.COMPANIES:
            website = f"https://{slug}.example"
            company = Company.objects.filter(name=name).first()
            if company is None:
                company = Company.objects.create(
                    name=name,
                    sector=sector,
                    website=website,
                    email=f"info@{slug}.example",
                    phone=phone,
                    address=address,
                    description=description,
                )
                self.created["empresas"] += 1
            elif company.website != website:
                self.collision("la empresa", name)
            companies.append(company)
        return companies

    def seed_clients(self, users, companies):
        clients = {}
        for (key, first, last, local, domain, phone, position, company_index, service, value,
             status, owner, created, notes) in data.CLIENTS:  # fmt: skip
            email = f"{local}@{domain}.example"
            client = Client.objects.filter(email=email).first()
            if client is None:
                closed_at = self.moment(data.CLOSED_ON[key]) if key in data.CLOSED_ON else None
                client = Client.objects.create(
                    first_name=first,
                    last_name=last,
                    email=email,
                    phone=phone,
                    position=position,
                    company=companies[company_index] if company_index is not None else None,
                    service=service,
                    estimated_value=Decimal(value),
                    status=status,
                    closed_at=closed_at,
                    assigned_to=users[owner],
                    notes=notes,
                )
                Client.objects.filter(pk=client.pk).update(created_at=self.moment(created))
                self.created["clientes"] += 1
            elif (client.first_name, client.last_name) != (first, last):
                self.collision("el cliente con email", email)
            clients[key] = client
        return clients

    def seed_interactions(self, users, clients):
        """Returns {(client key, scheduled date): interaction} for follow-up sources."""
        sources = {}
        for key, kind, when, author, description, next_date in data.INTERACTIONS:
            occurred_at = self.moment(when)
            interaction, created = Interaction.objects.get_or_create(
                client=clients[key],
                type=kind,
                occurred_at=occurred_at,
                defaults={"created_by": users[author], "description": description},
            )
            self.created["interacciones"] += int(created)
            if next_date:
                sources[(key, self.day(next_date))] = interaction
        return sources

    def seed_followups(self, clients, sources):
        for key, due, status in data.FOLLOWUPS:
            client = clients[key]
            due_date = self.day(due)
            if FollowUp.objects.filter(client=client, due_date=due_date, status=status).exists():
                continue
            if status == "pending" and client.followups.filter(status="pending").exists():
                continue  # Someone already scheduled a different pending one: keep theirs.
            FollowUp.objects.create(
                client=client,
                due_date=due_date,
                status=status,
                source_interaction=sources.get((key, due_date)),
                completed_at=self.moment(due) + timedelta(hours=1)
                if status == "completed"
                else None,
            )
            self.created["seguimientos"] += 1


def _ascii(value):
    import unicodedata

    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
