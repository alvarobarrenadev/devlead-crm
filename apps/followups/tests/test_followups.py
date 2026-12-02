from datetime import date, datetime, timedelta
from unittest import mock
from zoneinfo import ZoneInfo

from django.db import IntegrityError, transaction
from django.test import Client as HttpClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.clients.services import apply_status, reassign_clients
from apps.core.tests.factories import (
    make_admin,
    make_client,
    make_followup,
    make_interaction,
    make_sales,
)
from apps.followups.models import FollowUp
from apps.followups.services import (
    FollowUpConflict,
    FollowUpError,
    FollowUpStale,
    cancel,
    complete,
    create_interaction_with_followup,
    reschedule,
    schedule,
)
from apps.interactions.models import Interaction

MADRID = ZoneInfo("Europe/Madrid")
# 26/11/2026 at 00:30 in Madrid is still 25/11 in UTC: a good local-date boundary.
FROZEN_NOW = datetime(2026, 11, 26, 0, 30, tzinfo=MADRID)
TODAY = date(2026, 11, 26)


def frozen():
    return mock.patch("django.utils.timezone.now", return_value=FROZEN_NOW)


class FollowUpModelTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.target = make_client(self.ana)

    def test_fol_01_second_pending_violates_constraint(self):
        make_followup(self.target)
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_followup(self.target)

    def test_fol_02_closed_followups_accumulate(self):
        make_followup(self.target, status="completed")
        make_followup(self.target, status="cancelled")
        make_followup(self.target, status="completed")
        make_followup(self.target)
        self.assertEqual(FollowUp.objects.filter(client=self.target).count(), 4)

    def test_completed_at_only_and_always_for_completed(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            FollowUp.objects.create(client=self.target, due_date=TODAY, status="completed")
        with self.assertRaises(IntegrityError), transaction.atomic():
            FollowUp.objects.create(
                client=self.target, due_date=TODAY, status="pending", completed_at=timezone.now()
            )
        with self.assertRaises(IntegrityError), transaction.atomic():
            FollowUp.objects.create(client=self.target, due_date=TODAY, status="archived")

    def test_fol_13_cli_10_client_delete_cascades(self):
        interaction = make_interaction(self.target, self.ana)
        make_followup(self.target, source_interaction=interaction)
        self.target.delete()
        self.assertFalse(FollowUp.objects.exists())
        self.assertFalse(Interaction.objects.exists())

    def test_int_12_deleting_source_interaction_keeps_followup(self):
        interaction = make_interaction(self.target, self.ana)
        followup = make_followup(self.target, due_date=TODAY, source_interaction=interaction)
        interaction.delete()
        followup.refresh_from_db()
        self.assertIsNone(followup.source_interaction)
        self.assertEqual(followup.status, "pending")
        self.assertEqual(followup.due_date, TODAY)

    def test_fol_15_categories_with_local_date(self):
        with frozen():
            cases = {
                TODAY - timedelta(days=1): "overdue",
                TODAY: "today",
                TODAY + timedelta(days=1): "upcoming",
            }
            for due, expected in cases.items():
                with self.subTest(due=due):
                    self.assertEqual(FollowUp(due_date=due, status="pending").category, expected)
            self.assertEqual(FollowUp(due_date=TODAY, status="completed").category, "completed")
            self.assertEqual(FollowUp(due_date=TODAY, status="cancelled").category, "cancelled")


class FollowUpServiceTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.target = make_client(self.ana)

    def test_fol_03_schedule_with_and_without_source(self):
        with frozen():
            followup = schedule(actor=self.ana, client=self.target, due_date=TODAY)
            self.assertIsNone(followup.source_interaction)
            complete(actor=self.ana, followup=followup)
            interaction = make_interaction(self.target, self.ana)
            second = schedule(
                actor=self.ana, client=self.target, due_date=TODAY, source_interaction=interaction
            )
        self.assertEqual(second.source_interaction, interaction)

    def test_fol_03_source_from_another_client_rejected(self):
        other = make_client(self.ana, "Otro", "Cliente")
        foreign_source = make_interaction(other, self.ana)
        with frozen(), self.assertRaises(FollowUpError):
            schedule(
                actor=self.ana,
                client=self.target,
                due_date=TODAY,
                source_interaction=foreign_source,
            )
        self.assertFalse(FollowUp.objects.exists())

    def test_fol_04_yesterday_rejected_today_accepted(self):
        with frozen():
            with self.assertRaises(FollowUpError):
                schedule(actor=self.ana, client=self.target, due_date=TODAY - timedelta(days=1))
            schedule(actor=self.ana, client=self.target, due_date=TODAY)
        self.assertEqual(FollowUp.objects.count(), 1)

    def test_fol_01_schedule_when_pending_exists_raises_conflict_without_duplicate(self):
        existing = make_followup(self.target, due_date=TODAY + timedelta(days=3))
        with frozen(), self.assertRaises(FollowUpConflict) as ctx:
            schedule(actor=self.ana, client=self.target, due_date=TODAY + timedelta(days=5))
        self.assertEqual(ctx.exception.pending, existing)
        self.assertEqual(FollowUp.objects.count(), 1)

    def test_scope_is_rechecked_in_service(self):
        with frozen(), self.assertRaises(FollowUpError):
            schedule(actor=self.bruno, client=self.target, due_date=TODAY)

    def test_fol_05_fol_06_reschedule_keeps_pk_and_source_and_rejects_stale_version(self):
        source = make_interaction(self.target, self.ana)
        followup = make_followup(self.target, due_date=TODAY, source_interaction=source)
        version = followup.version
        with frozen():
            updated = reschedule(
                actor=self.ana,
                followup=followup,
                due_date=TODAY + timedelta(days=7),
                expected_version=version,
            )
            self.assertEqual(updated.pk, followup.pk)
            self.assertEqual(updated.source_interaction, source)
            self.assertEqual(updated.due_date, TODAY + timedelta(days=7))
            with self.assertRaises(FollowUpStale):
                reschedule(
                    actor=self.ana,
                    followup=updated,
                    due_date=TODAY + timedelta(days=9),
                    expected_version=version,
                )
        updated.refresh_from_db()
        self.assertEqual(updated.due_date, TODAY + timedelta(days=7))

    def test_fol_07_complete_sets_timestamp_and_repeat_is_idempotent(self):
        followup = make_followup(self.target)
        complete(actor=self.ana, followup=followup)
        followup.refresh_from_db()
        first = followup.completed_at
        self.assertEqual(followup.status, "completed")
        with mock.patch(
            "django.utils.timezone.now", return_value=timezone.now() + timedelta(hours=3)
        ):
            complete(actor=self.ana, followup=followup)
        followup.refresh_from_db()
        self.assertEqual(followup.completed_at, first)

    def test_fol_08_cancel_keeps_record_without_completed_at(self):
        followup = make_followup(self.target)
        cancel(actor=self.ana, followup=followup)
        followup.refresh_from_db()
        self.assertEqual(followup.status, "cancelled")
        self.assertIsNone(followup.completed_at)

    def test_fol_09_final_followups_cannot_be_reopened_or_rescheduled(self):
        done = make_followup(self.target, status="completed")
        cancelled = make_followup(self.target, status="cancelled")
        with frozen():
            for followup in (done, cancelled):
                with self.subTest(status=followup.status), self.assertRaises(FollowUpError):
                    reschedule(
                        actor=self.ana,
                        followup=followup,
                        due_date=TODAY + timedelta(days=1),
                        expected_version=followup.version,
                    )
        with self.assertRaises(FollowUpError):
            cancel(actor=self.ana, followup=done)
        with self.assertRaises(FollowUpError):
            complete(actor=self.ana, followup=cancelled)
        done.refresh_from_db()
        cancelled.refresh_from_db()
        self.assertEqual((done.status, cancelled.status), ("completed", "cancelled"))

    def test_fol_11_completing_does_not_create_interaction(self):
        followup = make_followup(self.target)
        complete(actor=self.ana, followup=followup)
        self.assertEqual(Interaction.objects.count(), 0)

    def test_fol_12_status_change_does_not_cancel_followup(self):
        followup = make_followup(self.target)
        apply_status(self.target, "won")
        apply_status(self.target, "lost")
        followup.refresh_from_db()
        self.assertEqual(followup.status, "pending")

    def test_fol_14_interaction_with_followup_is_atomic(self):
        interaction = Interaction(
            client=self.target, type="call", description="Llamada", occurred_at=timezone.now()
        )
        with frozen(), self.assertRaises(FollowUpError):
            create_interaction_with_followup(
                actor=self.ana, interaction=interaction, due_date=TODAY - timedelta(days=1)
            )
        self.assertEqual(Interaction.objects.count(), 0)
        self.assertEqual(FollowUp.objects.count(), 0)

    def test_fol_05_unconfirmed_conflict_creates_nothing(self):
        existing = make_followup(self.target, due_date=TODAY + timedelta(days=2))
        interaction = Interaction(
            client=self.target, type="call", description="Llamada", occurred_at=FROZEN_NOW
        )
        with frozen(), self.assertRaises(FollowUpConflict):
            create_interaction_with_followup(
                actor=self.ana, interaction=interaction, due_date=TODAY + timedelta(days=9)
            )
        self.assertEqual(Interaction.objects.count(), 0)
        existing.refresh_from_db()
        self.assertEqual(existing.due_date, TODAY + timedelta(days=2))

    def test_fol_06_confirmed_new_interaction_replaces_source_on_same_pending(self):
        old_source = make_interaction(self.target, self.ana)
        existing = make_followup(
            self.target, due_date=TODAY + timedelta(days=2), source_interaction=old_source
        )
        interaction = Interaction(
            client=self.target, type="meeting", description="Reunión", occurred_at=FROZEN_NOW
        )
        with frozen():
            result = create_interaction_with_followup(
                actor=self.ana,
                interaction=interaction,
                due_date=TODAY + timedelta(days=9),
                confirm_followup_id=existing.pk,
                expected_version=existing.version,
            )
        existing.refresh_from_db()
        self.assertEqual(result.pk, existing.pk)
        self.assertEqual(existing.due_date, TODAY + timedelta(days=9))
        self.assertEqual(existing.source_interaction, interaction)
        self.assertEqual(FollowUp.objects.filter(status="pending").count(), 1)

    def test_fol_05_stale_confirmation_rolls_back_interaction(self):
        existing = make_followup(self.target, due_date=TODAY + timedelta(days=2))
        stale_version = existing.version
        with frozen():
            reschedule(
                actor=self.ana,
                followup=existing,
                due_date=TODAY + timedelta(days=4),
                expected_version=stale_version,
            )
        interaction = Interaction(
            client=self.target, type="call", description="Llamada", occurred_at=FROZEN_NOW
        )
        with frozen(), self.assertRaises(FollowUpStale):
            create_interaction_with_followup(
                actor=self.ana,
                interaction=interaction,
                due_date=TODAY + timedelta(days=9),
                confirm_followup_id=existing.pk,
                expected_version=stale_version,
            )
        self.assertEqual(Interaction.objects.count(), 0)


class FollowUpViewTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.ana = make_sales("ana")
        self.bruno = make_sales("bruno")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.foreign = make_client(self.bruno, "Ajeno", "Cliente")
        self.client.force_login(self.ana)

    def test_fol_10_foreign_followup_is_404_on_every_action(self):
        foreign = make_followup(self.foreign)
        for name in ("followups:reschedule", "followups:complete", "followups:cancel"):
            with self.subTest(name=name):
                response = self.client.post(reverse(name, args=[foreign.pk]))
                self.assertEqual(response.status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.status, "pending")

    def test_cli_08_fol_10_access_follows_current_owner(self):
        followup = make_followup(self.target)
        reassign_clients(actor=self.admin, clients=[self.target], new_owner=self.bruno)
        ana = self.client
        bruno = HttpClient()
        bruno.force_login(self.bruno)
        self.assertNotContains(ana.get(reverse("followups:list")), "Elena")
        self.assertEqual(
            ana.post(reverse("followups:complete", args=[followup.pk])).status_code, 404
        )
        self.assertContains(bruno.get(reverse("followups:list")), "Elena")
        bruno.post(reverse("followups:complete", args=[followup.pk]))
        followup.refresh_from_db()
        self.assertEqual(followup.status, "completed")

    def test_fol_15_list_categories_order_and_cancelled_only_by_filter(self):
        with frozen():
            other = make_client(self.ana, "Zoe", "X")
            third = make_client(self.ana, "Ana", "X")
            make_followup(self.target, due_date=TODAY - timedelta(days=2))
            make_followup(other, due_date=TODAY)
            make_followup(third, due_date=TODAY + timedelta(days=4))
            make_followup(third, due_date=TODAY, status="cancelled")
            url = reverse("followups:list")

            def clients(category):
                page = self.client.get(url, {"category": category}).context["page_obj"]
                return [f.client.first_name for f in page.object_list]

            self.assertEqual(clients("overdue"), ["Elena"])
            self.assertEqual(clients("today"), ["Zoe"])
            self.assertEqual(clients("upcoming"), ["Ana"])
            self.assertEqual(clients("cancelled"), ["Ana"])
            self.assertEqual(clients("pending"), ["Elena", "Zoe", "Ana"])
            default = self.client.get(url).context["page_obj"].object_list
            self.assertTrue(all(f.status == "pending" for f in default))

    def test_fol_15_date_range_filter_is_inclusive_and_validated(self):
        with frozen():
            make_followup(self.target, due_date=TODAY + timedelta(days=1))
            url = reverse("followups:list")
            day = (TODAY + timedelta(days=1)).isoformat()
            page = self.client.get(url, {"category": "pending", "from": day, "to": day})
            self.assertEqual(len(page.context["page_obj"].object_list), 1)
            bad = self.client.get(url, {"category": "pending", "from": "x", "to": day})
            self.assertEqual(bad.status_code, 200)
            reversed_range = self.client.get(url, {"from": day, "to": TODAY.isoformat()})
            self.assertContains(reversed_range, "La fecha inicial no puede ser posterior")

    def test_complete_requires_post_and_csrf(self):
        followup = make_followup(self.target)
        url = reverse("followups:complete", args=[followup.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        csrf_client = HttpClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.ana)
        self.assertEqual(csrf_client.post(url).status_code, 403)
        followup.refresh_from_db()
        self.assertEqual(followup.status, "pending")

    def test_fol_08_cancel_get_asks_confirmation_post_cancels(self):
        followup = make_followup(self.target)
        url = reverse("followups:cancel", args=[followup.pk])
        self.assertContains(self.client.get(url), "¿Cancelar el seguimiento")
        followup.refresh_from_db()
        self.assertEqual(followup.status, "pending")
        self.client.post(url)
        followup.refresh_from_db()
        self.assertEqual(followup.status, "cancelled")

    def test_fol_03_schedule_independent_from_client(self):
        with frozen():
            response = self.client.post(
                reverse("followups:create"),
                {"client": self.target.pk, "due_date": TODAY.isoformat()},
            )
        self.assertRedirects(
            response,
            reverse("clients:detail", args=[self.target.pk]),
            fetch_redirect_response=False,
        )
        self.assertEqual(FollowUp.objects.get().client, self.target)

    def test_fol_03_cannot_schedule_for_foreign_client(self):
        with frozen():
            response = self.client.post(
                reverse("followups:create"),
                {"client": self.foreign.pk, "due_date": TODAY.isoformat()},
            )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(FollowUp.objects.exists())

    def test_fol_05_independent_schedule_with_pending_requires_confirmation(self):
        existing = make_followup(self.target, due_date=TODAY + timedelta(days=1))
        new_day = (TODAY + timedelta(days=6)).isoformat()
        with frozen():
            response = self.client.post(
                reverse("followups:create"), {"client": self.target.pk, "due_date": new_day}
            )
            self.assertContains(response, "Ya existe un seguimiento pendiente")
            existing.refresh_from_db()
            self.assertEqual(existing.due_date, TODAY + timedelta(days=1))
            self.client.post(
                reverse("followups:create"),
                {
                    "client": self.target.pk,
                    "due_date": new_day,
                    "confirm_followup": existing.pk,
                    "followup_version": existing.version,
                },
            )
        existing.refresh_from_db()
        self.assertEqual(existing.due_date.isoformat(), new_day)
        self.assertEqual(FollowUp.objects.count(), 1)

    def test_reschedule_view_rejects_past_date_and_stale_version(self):
        followup = make_followup(self.target, due_date=TODAY + timedelta(days=1))
        url = reverse("followups:reschedule", args=[followup.pk])
        with frozen():
            past = self.client.post(
                url,
                {"due_date": (TODAY - timedelta(days=1)).isoformat(), "version": followup.version},
            )
            self.assertEqual(past.status_code, 200)
            stale = self.client.post(
                url, {"due_date": (TODAY + timedelta(days=3)).isoformat(), "version": "old"}
            )
            self.assertContains(stale, "ha cambiado")
        followup.refresh_from_db()
        self.assertEqual(followup.due_date, TODAY + timedelta(days=1))


class InteractionWithFollowUpViewTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.client.force_login(self.ana)
        self.url = reverse("interactions:create")

    def post(self, **extra):
        data = {
            "client": self.target.pk,
            "type": "call",
            "occurred_at": timezone.localtime(FROZEN_NOW - timedelta(minutes=5)).strftime(
                "%Y-%m-%dT%H:%M"
            ),
            "description": "Llamada de seguimiento",
        }
        data.update(extra)
        with frozen():
            return self.client.post(self.url, data)

    def test_fol_03_interaction_with_new_followup_links_source(self):
        self.post(next_followup="2026-12-01")
        followup = FollowUp.objects.get()
        self.assertEqual(followup.source_interaction, Interaction.objects.get())

    def test_fol_14_invalid_followup_date_saves_nothing(self):
        response = self.post(next_followup="2026-11-25")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Interaction.objects.count(), 0)
        self.assertEqual(FollowUp.objects.count(), 0)

    def test_fol_05_existing_pending_shows_confirmation_and_saves_nothing(self):
        existing = make_followup(self.target, due_date=date(2026, 11, 28))
        response = self.post(next_followup="2026-12-05")
        self.assertContains(response, "Ya existe un seguimiento pendiente")
        self.assertEqual(Interaction.objects.count(), 0)
        response = self.post(
            next_followup="2026-12-05",
            confirm_followup=existing.pk,
            followup_version=existing.version,
        )
        self.assertEqual(response.status_code, 302)
        existing.refresh_from_db()
        self.assertEqual(existing.due_date, date(2026, 12, 5))
        self.assertEqual(existing.source_interaction, Interaction.objects.get())

    def test_int_12_editing_interaction_does_not_touch_followup(self):
        self.post(next_followup="2026-12-01")
        interaction = Interaction.objects.get()
        followup = FollowUp.objects.get()
        version = followup.version
        with frozen():
            self.client.post(
                reverse("interactions:edit", args=[interaction.pk]),
                {
                    "type": "email",
                    "occurred_at": "2026-11-25T10:00",
                    "description": "Cambiada",
                    "next_followup": "2026-12-20",
                },
            )
        followup.refresh_from_db()
        self.assertEqual(followup.due_date, date(2026, 12, 1))
        self.assertEqual(followup.version, version)


class ClientDetailFollowUpTests(TestCase):
    def setUp(self):
        self.ana = make_sales("ana")
        self.target = make_client(self.ana, "Elena", "Ruiz")
        self.client.force_login(self.ana)
        self.url = reverse("clients:detail", args=[self.target.pk])

    def test_detail_shows_pending_with_actions_and_source_in_timeline(self):
        source = make_interaction(self.target, self.ana)
        pending = make_followup(
            self.target, due_date=TODAY + timedelta(days=3), source_interaction=source
        )
        with frozen():
            response = self.client.get(self.url)
        self.assertEqual(response.context["pending_followup"], pending)
        self.assertContains(response, reverse("followups:complete", args=[pending.pk]))
        self.assertContains(response, reverse("followups:reschedule", args=[pending.pk]))
        self.assertContains(response, "Próximo seguimiento: ")
        self.assertContains(response, "29/11/2026")

    def test_detail_without_pending_offers_scheduling_and_keeps_history(self):
        make_followup(self.target, due_date=TODAY, status="completed")
        response = self.client.get(self.url)
        self.assertIsNone(response.context["pending_followup"])
        self.assertContains(response, "Sin seguimiento pendiente.")
        self.assertContains(response, f"{reverse('followups:create')}?client={self.target.pk}")
