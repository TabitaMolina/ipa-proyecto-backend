from datetime import timedelta
import csv
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import ActivityLog, ChurchEvent, LeadershipTeam, MemberRegistration, PersonalNote, PrayerRequest, SiteContent, TeamProgress
from .roles import LEADER_ROLE, PASTOR_ROLE


User = get_user_model()


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class PortalAccessTests(TestCase):
    def setUp(self):
        self.pastor = User.objects.create_user(username="pastor_portal", password="PortalTest-42!")
        self.pastor.groups.add(Group.objects.get_or_create(name=PASTOR_ROLE)[0])
        self.other_user = User.objects.create_user(username="another_user", password="PortalTest-43!")
        self.admin = User.objects.create_superuser(
            username="portal_admin", email="admin@example.test", password="PortalTest-44!"
        )

    def test_dashboard_requires_login(self):
        self.assertEqual(self.client.get(reverse("web:portal_login")).status_code, 200)
        response = self.client.get(reverse("web:portal_dashboard"))
        self.assertRedirects(
            response,
            f"{reverse('web:portal_login')}?next={reverse('web:portal_dashboard')}",
            fetch_redirect_response=False,
        )

    def test_pastor_can_log_in_to_the_portal(self):
        response = self.client.post(
            reverse("web:portal_login"),
            {"username": "pastor_portal", "password": "PortalTest-42!"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        self.assertEqual(self.client.get(reverse("web:portal_dashboard")).status_code, 200)

    def test_regular_user_cannot_open_django_admin(self):
        self.client.force_login(self.pastor)
        response = self.client.get("/admin/")
        self.assertRedirects(
            response,
            "/admin/login/?next=/admin/",
            fetch_redirect_response=False,
        )

    def test_pastor_can_view_progress_and_private_notes(self):
        team = LeadershipTeam.objects.create(name="Equipo de prueba")
        TeamProgress.objects.create(team=team, title="Actividad realizada", status=TeamProgress.Status.ACHIEVED)
        TeamProgress.objects.create(team=team, title="Actividad pendiente", status=TeamProgress.Status.NOT_COMPLETED)
        own_note = PersonalNote.objects.create(owner=self.pastor, title="Nota propia", body="Texto privado")
        PersonalNote.objects.create(owner=self.other_user, title="Nota ajena", body="No debe mostrarse")

        self.client.force_login(self.pastor)
        response = self.client.get(reverse("web:portal_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Equipo de prueba")
        self.assertContains(response, "Actividad realizada")
        self.assertContains(response, "Actividad pendiente")
        self.assertContains(response, "Nota propia")
        self.assertNotContains(response, "Nota ajena")
        self.assertEqual(response.context["summary"]["achieved"], 1)
        self.assertEqual(response.context["summary"]["not_completed"], 1)
        self.assertContains(response, f"portal/notas/{own_note.pk}/editar/")

    def test_pastor_can_create_edit_and_delete_only_own_notes(self):
        self.client.force_login(self.pastor)
        response = self.client.post(
            reverse("web:portal_note_create"),
            {"title": "Reunión", "body": "Recordar acuerdos"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        note = PersonalNote.objects.get(owner=self.pastor, title="Reunión")

        response = self.client.post(
            reverse("web:portal_note_edit", args=(note.pk,)),
            {"title": "Reunión actualizada", "body": "Acuerdos revisados"},
        )
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        note.refresh_from_db()
        self.assertEqual(note.title, "Reunión actualizada")

        other_note = PersonalNote.objects.create(owner=self.other_user, title="Privada", body="Secreta")
        response = self.client.get(reverse("web:portal_note_edit", args=(other_note.pk,)))
        self.assertEqual(response.status_code, 404)

        response = self.client.post(reverse("web:portal_note_delete", args=(note.pk,)))
        self.assertRedirects(response, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        self.assertFalse(PersonalNote.objects.filter(pk=note.pk).exists())

    def test_unassigned_user_cannot_open_the_portal(self):
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(reverse("web:portal_dashboard")).status_code, 403)

    def test_staff_users_are_sent_to_admin_not_portal(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("web:portal_dashboard"))
        self.assertRedirects(response, reverse("admin:index"), fetch_redirect_response=False)

    def test_portal_login_routes_staff_to_admin(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("web:portal_login"))
        self.assertRedirects(response, reverse("admin:index"), fetch_redirect_response=False)

    def test_admin_can_manage_teams_and_progress(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Equipos de liderazgo")
        self.assertContains(response, "Avances de equipos")


class WelcomePopupTests(TestCase):
    def test_homepage_includes_first_visit_welcome_and_visit_details(self):
        response = self.client.get(reverse("web:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="welcome-dialog"')
        self.assertContains(response, "Bienvenida a IPA en la Roca")
        self.assertContains(response, "Estado 131, Curicó")
        self.assertContains(response, "Miércoles · 19:30")
        self.assertContains(response, "Domingos · 11:00")
        self.assertContains(response, "Números 6:24–26")
        self.assertContains(response, "https://www.instagram.com/ipa_roca/")
        self.assertContains(response, "ipaWelcomeDismissed")

    def test_welcome_copy_can_be_edited_from_site_content_admin(self):
        content = SiteContent(pk=1)
        content.save()
        admin_user = User.objects.create_superuser(
            username="welcome_admin", email="welcome@example.test", password="WelcomeTest-42!"
        )
        self.client.force_login(admin_user)

        response = self.client.get(f"/admin/web/sitecontent/{content.pk}/change/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="welcome_title"')
        self.assertContains(response, 'name="welcome_address"')
        self.assertContains(response, 'name="welcome_schedule"')


class AgendaCalendarTests(TestCase):
    def test_calendar_marks_and_lists_only_published_upcoming_events(self):
        event_date = timezone.now() + timedelta(days=20)
        event = ChurchEvent.objects.create(
            title="Encuentro de prueba",
            date=event_date,
            description="Compartiremos en comunidad.",
            location="Estado 131, Curicó",
        )
        ChurchEvent.objects.create(
            title="Evento no publicado",
            date=event_date + timedelta(days=1),
            is_published=False,
        )
        ChurchEvent.objects.create(
            title="Evento pasado",
            date=timezone.now() - timedelta(days=2),
        )

        home_response = self.client.get(reverse("web:home"))
        self.assertEqual(home_response.status_code, 200)
        self.assertContains(home_response, "data-mini-grid")
        self.assertContains(
            home_response,
            f'data-event-dates="{timezone.localtime(event.date).strftime("%Y-%m-%d")}"',
        )
        self.assertContains(home_response, "mini-calendar.js")
        self.assertContains(home_response, "Alabanza")

        cal_response = self.client.get(reverse("web:calendar_events"))
        self.assertEqual(cal_response.status_code, 200)
        self.assertContains(cal_response, 'id="calendar-grid"')
        self.assertContains(cal_response, 'id="agenda-event-list"')
        self.assertContains(cal_response, 'data-agenda-title="Encuentro de prueba"')
        self.assertContains(cal_response, f'data-agenda-date="{timezone.localtime(event.date).strftime("%Y-%m-%d")}"')
        self.assertContains(cal_response, "Compartiremos en comunidad.")
        self.assertNotContains(cal_response, "Evento no publicado")
        self.assertNotContains(cal_response, "Evento pasado")
        self.assertContains(cal_response, "agenda.js?v=20261130-calendar-events")


class ReportPreviewTests(TestCase):
    def setUp(self):
        pastor_group = Group.objects.get_or_create(name=PASTOR_ROLE)[0]
        self.pastor = User.objects.create_user(username="report_pastor", password="ReportTest-42!")
        self.pastor.groups.add(pastor_group)
        self.client.force_login(self.pastor)
        self.team = LeadershipTeam.objects.create(name="Equipo norte")
        other_team = LeadershipTeam.objects.create(name="Equipo sur")
        self.target_progress = TeamProgress.objects.create(
            team=self.team,
            title="Preparar bienvenida",
            status=TeamProgress.Status.ACHIEVED,
            description="Material listo.",
        )
        TeamProgress.objects.create(
            team=other_team,
            title="Visitar familias",
            status=TeamProgress.Status.IN_PROGRESS,
            description="Coordinando horarios.",
        )
        event_date = timezone.now() + timedelta(days=20)
        ChurchEvent.objects.create(title="Encuentro norte", date=event_date, location="Curicó")

    def test_report_page_shows_filtered_preview_and_summary(self):
        response = self.client.get(reverse("web:reports"), {
            "equipo": self.team.pk,
            "estado": TeamProgress.Status.ACHIEVED,
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Preparar bienvenida")
        self.assertNotContains(response, "Visitar familias")
        self.assertContains(response, "Encuentro norte")
        self.assertEqual(response.context["progress_summary"]["total"], 1)
        self.assertContains(response, "bootstrap@5.3.9")

    def test_download_uses_the_same_team_and_status_filters_as_preview(self):
        response = self.client.get(reverse("web:report_export", args=("avances", "csv")), {
            "equipo": self.team.pk,
            "estado": TeamProgress.Status.ACHIEVED,
        })

        self.assertEqual(response.status_code, 200)
        rows = list(csv.reader(StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(len(rows), 2)
        self.assertIn("Preparar bienvenida", rows[1])
        self.assertNotIn("Visitar familias", response.content.decode("utf-8-sig"))

    def test_excel_and_pdf_downloads_have_the_expected_file_formats(self):
        excel = self.client.get(reverse("web:report_export", args=("avances", "xlsx")))
        pdf = self.client.get(reverse("web:report_export", args=("agenda", "pdf")))

        self.assertEqual(excel.status_code, 200)
        self.assertTrue(excel.content.startswith(b"PK"))
        self.assertEqual(pdf.status_code, 200)
        self.assertTrue(pdf.content.startswith(b"%PDF"))

    def test_report_rejects_reversed_date_range(self):
        response = self.client.get(reverse("web:reports"), {
            "desde": "2026-12-10",
            "hasta": "2026-12-01",
        })

        self.assertEqual(response.status_code, 400)

    def test_report_supports_text_search_ordering_and_pagination(self):
        for i in range(12):
            TeamProgress.objects.create(
                team=self.team,
                title=f"Meta paginada {i:02d}",
                status=TeamProgress.Status.IN_PROGRESS,
                description="Seguimiento.",
            )
        page1 = self.client.get(reverse("web:reports"), {"buscar": "paginada", "orden": "titulo"})
        self.assertEqual(page1.status_code, 200)
        self.assertTrue(page1.context["progress_page"].has_next())
        self.assertContains(page1, "Página 1 de 2")

        page2 = self.client.get(reverse("web:reports"), {"buscar": "paginada", "orden": "titulo", "pagina": 2})
        self.assertEqual(page2.status_code, 200)
        self.assertContains(page2, "Página 2 de 2")


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class RolePermissionsProfileAndRulesTests(TestCase):
    def setUp(self):
        self.pastor = User.objects.create_user(username="pastor_role", password="RoleTest-42!")
        self.pastor.groups.add(Group.objects.get_or_create(name=PASTOR_ROLE)[0])
        self.leader = User.objects.create_user(username="leader_role", password="RoleTest-42!")
        self.leader.groups.add(Group.objects.get_or_create(name=LEADER_ROLE)[0])

        self.own_team = LeadershipTeam.objects.create(name="Equipo asignado")
        self.own_team.leaders.add(self.leader)
        self.other_team = LeadershipTeam.objects.create(name="Equipo ajeno")

        self.own_progress = TeamProgress.objects.create(
            team=self.own_team, title="Meta propia", status=TeamProgress.Status.IN_PROGRESS
        )
        self.other_progress = TeamProgress.objects.create(
            team=self.other_team, title="Meta ajena", status=TeamProgress.Status.IN_PROGRESS
        )

    def test_leader_only_sees_and_updates_assigned_team_and_cannot_access_reports(self):
        self.client.force_login(self.leader)
        dash = self.client.get(reverse("web:portal_dashboard"))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, "Equipo asignado")
        self.assertContains(dash, "Distribución de avances por equipo")
        self.assertNotContains(dash, "Equipo ajeno")

        self.assertEqual(self.client.get(reverse("web:reports")).status_code, 403)
        forbidden = self.client.post(
            reverse("web:portal_progress_update", args=(self.other_progress.pk,)),
            {"status": TeamProgress.Status.ACHIEVED, "description": "Intento no autorizado"},
        )
        self.assertEqual(forbidden.status_code, 403)

        allowed = self.client.post(
            reverse("web:portal_progress_update", args=(self.own_progress.pk,)),
            {"status": TeamProgress.Status.ACHIEVED, "description": "Completado por el equipo"},
        )
        self.assertRedirects(allowed, reverse("web:portal_dashboard"), fetch_redirect_response=False)
        self.own_progress.refresh_from_db()
        self.assertEqual(self.own_progress.status, TeamProgress.Status.ACHIEVED)
        self.assertTrue(ActivityLog.objects.filter(actor=self.leader, model_name="Avance de equipo").exists())

    def test_not_completed_progress_requires_description(self):
        self.client.force_login(self.leader)
        self.client.post(
            reverse("web:portal_progress_update", args=(self.own_progress.pk,)),
            {"status": TeamProgress.Status.NOT_COMPLETED, "description": "   "},
        )
        self.own_progress.refresh_from_db()
        self.assertEqual(self.own_progress.status, TeamProgress.Status.IN_PROGRESS)

    def test_profile_update_password_change_and_history_search(self):
        self.client.force_login(self.pastor)
        res = self.client.post(
            reverse("web:portal_profile"),
            {"first_name": "Cristian", "last_name": "Olguín", "email": "pastor@ipa.test"},
        )
        self.assertRedirects(res, reverse("web:portal_profile"), fetch_redirect_response=False)
        self.pastor.refresh_from_db()
        self.assertEqual(self.pastor.first_name, "Cristian")

        pw_res = self.client.post(
            reverse("web:portal_password_change"),
            {
                "old_password": "RoleTest-42!",
                "new_password1": "NuevaClaveSegura-99!",
                "new_password2": "NuevaClaveSegura-99!",
            },
        )
        self.assertRedirects(pw_res, reverse("web:portal_dashboard"), fetch_redirect_response=False)

        hist = self.client.get(reverse("web:activity_history"), {"buscar": "perfil", "accion": "Modificar"})
        self.assertEqual(hist.status_code, 200)
        self.assertContains(hist, "Actualizó sus datos de perfil")

    def test_admin_can_use_profile_and_password_change_from_admin_bar(self):
        admin = User.objects.create_superuser(username="admin_role", email="admin@ipa.test", password="RoleTest-42!")
        self.client.force_login(admin)
        index = self.client.get(reverse("admin:index"))
        self.assertContains(index, reverse("web:portal_profile"))
        self.assertContains(index, reverse("web:portal_password_change"))

        res = self.client.post(
            reverse("web:portal_profile"),
            {"first_name": "Ana", "last_name": "Soto", "email": "ana@ipa.test"},
        )
        self.assertRedirects(res, reverse("web:portal_profile"), fetch_redirect_response=False)
        admin.refresh_from_db()
        self.assertEqual(admin.first_name, "Ana")

        pw_res = self.client.post(
            reverse("web:portal_password_change"),
            {
                "old_password": "RoleTest-42!",
                "new_password1": "NuevaClaveSegura-99!",
                "new_password2": "NuevaClaveSegura-99!",
            },
        )
        self.assertRedirects(pw_res, reverse("admin:index"), fetch_redirect_response=False)

    def test_user_without_role_cannot_open_profile_or_password_change(self):
        plain = User.objects.create_user(username="sin_rol", password="RoleTest-42!")
        self.client.force_login(plain)
        self.assertEqual(self.client.get(reverse("web:portal_profile")).status_code, 403)
        self.assertEqual(self.client.get(reverse("web:portal_password_change")).status_code, 403)


@override_settings(PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class AgendaApiAndPublicFormsTests(TestCase):
    def setUp(self):
        self.pastor = User.objects.create_user(username="api_pastor", password="ApiTest-42!")
        self.pastor.groups.add(Group.objects.get_or_create(name=PASTOR_ROLE)[0])
        self.leader = User.objects.create_user(username="api_leader", password="ApiTest-42!")
        self.leader.groups.add(Group.objects.get_or_create(name=LEADER_ROLE)[0])

    def test_api_get_and_post_permissions_validation_and_web_sync(self):
        future = timezone.now() + timedelta(days=15)
        ChurchEvent.objects.create(title="Culto de jóvenes", date=future, location="Estado 131", is_published=True)

        root_res = self.client.get("/api/")
        self.assertEqual(root_res.status_code, 200)

        list_res = self.client.get("/api/agenda/?buscar=jóvenes")
        self.assertEqual(list_res.status_code, 200)
        self.assertEqual(list_res.json()["count"], 1)

        payload = {
            "title": "Vigilia de oración",
            "date": (timezone.now() + timedelta(days=25)).isoformat(),
            "description": "Encuentro comunitario",
            "location": "Curicó",
            "is_published": True,
        }
        self.assertIn(self.client.post("/api/agenda/", data=payload, content_type="application/json").status_code, (401, 403))

        self.client.force_login(self.leader)
        self.assertEqual(
            self.client.post("/api/agenda/", data=payload, content_type="application/json").status_code, 403
        )

        self.client.force_login(self.pastor)
        created = self.client.post("/api/agenda/", data=payload, content_type="application/json")
        self.assertEqual(created.status_code, 201)
        self.assertContains(self.client.get(reverse("web:calendar_events")), "Vigilia de oración")

        duplicate = self.client.post("/api/agenda/", data=payload, content_type="application/json")
        self.assertEqual(duplicate.status_code, 400)

    def test_public_prayer_and_membership_validations(self):
        bad_prayer = self.client.post(
            reverse("web:prayer_request"),
            {"name": "Anónimo", "contact": "", "message": "Mensaje con mierda"},
        )
        self.assertEqual(bad_prayer.status_code, 200)
        self.assertEqual(PrayerRequest.objects.count(), 0)

        bad_member = self.client.post(
            reverse("web:member_registration"),
            {"full_name": "Sin contacto", "email": "", "phone": "", "privacy_consent": True},
        )
        self.assertEqual(bad_member.status_code, 200)
        self.assertEqual(MemberRegistration.objects.count(), 0)

        ok_member = self.client.post(
            reverse("web:member_registration"),
            {
                "full_name": "Camila Torres",
                "email": "camila@example.cl",
                "phone": "",
                "privacy_consent": True,
            },
        )
        self.assertEqual(ok_member.status_code, 200)
        self.assertEqual(MemberRegistration.objects.count(), 1)

        # Ensure visitor activity logs (actor=None) do not crash portal dashboard or history
        self.client.force_login(self.pastor)
        self.assertEqual(self.client.get(reverse("web:portal_dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("web:activity_history")).status_code, 200)
