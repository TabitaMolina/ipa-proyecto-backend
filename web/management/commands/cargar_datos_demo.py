import os
from datetime import datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import BaseCommand, call_command
from django.core.management.base import CommandError
from django.utils import timezone

from web.models import (
    ActivityLog,
    ChurchEvent,
    ChurchMilestone,
    LeadershipTeam,
    MemberRegistration,
    PersonalNote,
    PrayerRequest,
    SiteContent,
    TeamProgress,
)
from web.roles import LEADER_ROLE, PASTOR_ROLE

User = get_user_model()
DEMO_PASSWORD = os.environ.get("DJANGO_DEMO_PASSWORD")


def next_weekly_date(weekday, hour, minute):
    now = timezone.localtime()
    days_until = (weekday - now.weekday()) % 7
    target_day = now.date() + timedelta(days=days_until)
    occurrence = timezone.make_aware(
        datetime.combine(target_day, time(hour, minute)),
        timezone.get_current_timezone(),
    )
    return occurrence if occurrence > now else occurrence + timedelta(days=7)


class Command(BaseCommand):
    help = "Crea equipos, avances y reuniones de ejemplo, además de las tres cuentas de evaluación."

    def handle(self, *args, **options):
        if not DEMO_PASSWORD:
            raise CommandError('Define DJANGO_DEMO_PASSWORD para crear las cuentas de prueba.')
        call_command("setup_roles", verbosity=0)
        # Actualiza instalaciones previas que todavía tienen los nombres *_demo.
        for old_name, new_name in (
            ("pastor_demo", "Pastor_IPA"),
            ("lider_demo", "Lider_IPA"),
            ("admin_demo", "admin"),
        ):
            old_user = User.objects.filter(username=old_name).first()
            if old_user and not User.objects.filter(username=new_name).exists():
                old_user.username = new_name
                old_user.save(update_fields=("username",))
        content, _ = SiteContent.objects.get_or_create(pk=1)
        if content.welcome_schedule == "Miércoles · 19:30\nDomingos · 11:00":
            content.welcome_schedule = (
                "Martes · 19:00 · Grupo de oración\n"
                "Miércoles · 19:00 · Reunión\n"
                "Jueves · 18:30 · Ensayo A&A en la Roca\n"
                "Domingos · 11:00 · Reunión y Kids"
            )
            content.save(update_fields=("welcome_schedule",))

        accounts = {}
        for username, group_name, full_name in (
            ("Pastor_IPA", PASTOR_ROLE, "Pastor de demostración"),
            ("Lider_IPA", LEADER_ROLE, "Líder de demostración"),
        ):
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={"first_name": full_name, "email": f"{username}@example.invalid"},
            )
            user.groups.add(Group.objects.get(name=group_name))
            user.set_password(DEMO_PASSWORD)
            user.save(update_fields=("password",))
            accounts[group_name] = username

        admin_user, _ = User.objects.get_or_create(
            username="admin",
            defaults={"is_staff": True, "is_superuser": True, "email": "admin@example.invalid"},
        )
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password(DEMO_PASSWORD)
        admin_user.save(update_fields=("is_staff", "is_superuser", "password"))
        accounts["Administrador"] = admin_user.username

        LeadershipTeam.objects.filter(
            name="Equipo de bienvenida",
            description="Acompañamos a quienes visitan la iglesia.",
        ).delete()
        ChurchEvent.objects.filter(
            title="Encuentro de bienvenida",
            description="Una reunión de ejemplo para mostrar la agenda y el API.",
        ).delete()

        team_data = (
            ("Activos por Cristo", "Jonathan Pinto, Constanza Dumulef", "Servicio a la comunidad, comunión en hogares y mensaje semanal por WhatsApp."),
            ("A&A en la Roca", "Barbara Olguín, Andrés Guajardo", "Grupo de adoración; ensayos los jueves a las 18:30 e incorporación de nuevas canciones."),
            ("Kids", "Andrea (apellido pendiente)", "Enseñanzas bíblicas para niños los domingos a las 11:00."),
            ("Identidad en Cristo", "", "Equipo de reuniones y actividades para crecer en la vida cristiana."),
            ("Grupo de Ancianos y Viudas", "Jonathan Pinto, Constanza Dumulef", "Acompañamiento a personas mayores y viudas."),
            ("Grupo de Oración", "", "Reunión semanal los martes a las 19:00."),
        )
        teams = {}
        for order, (name, responsible_names, description) in enumerate(team_data, start=1):
            team, _ = LeadershipTeam.objects.get_or_create(name=name)
            team.responsible_names = responsible_names
            team.description = description
            team.order = order
            team.is_active = True
            team.save()
            teams[name] = team

        demo_leader = User.objects.get(username="Lider_IPA")
        teams["Activos por Cristo"].leaders.add(demo_leader)

        progress_data = (
            ("Activos por Cristo", "Visitas de acompañamiento en consultorios", "Organizar salidas para acompañar y compartir con personas en consultorios.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Encuentros de comunión en los hogares", "Coordinar juntas con hermanos en sus casas; falta acordar fechas.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Mensaje de la semana por WhatsApp", "Cada semana se coordina a un hermano para compartir una palabra del Señor en el grupo.", TeamProgress.Status.IN_PROGRESS),
            ("Activos por Cristo", "Salida de convivencia al cerro", "Pendiente confirmar fecha, horario, lugar y traslado.", TeamProgress.Status.NOT_COMPLETED),
            ("A&A en la Roca", "Cambio de ensayo semanal al jueves a las 18:30", "El ensayo cambia del viernes al jueves.", TeamProgress.Status.IN_PROGRESS),
            ("A&A en la Roca", "Incorporar canciones nuevas al repertorio", "Canciones propuestas: Al estar ante ti y Unción en el aire.", TeamProgress.Status.IN_PROGRESS),
            ("Kids", "Enseñanzas bíblicas dominicales", "Realizar reuniones de enseñanza para niños los domingos a las 11:00.", TeamProgress.Status.IN_PROGRESS),
            ("Kids", "Organizar temas y materiales de enseñanza", "Preparar el calendario de temas y los materiales para las próximas reuniones.", TeamProgress.Status.IN_PROGRESS),
            ("Identidad en Cristo", "Definir calendario y temas de reuniones", "Falta confirmar actividades, fechas y responsables para registrar avances concretos.", TeamProgress.Status.NOT_COMPLETED),
            ("Grupo de Ancianos y Viudas", "Iniciar llamados de acompañamiento", "Aún no se han iniciado los llamados; falta organizar responsables y contactos.", TeamProgress.Status.NOT_COMPLETED),
            ("Grupo de Oración", "Mantener reunión semanal de oración los martes", "Reunión semanal establecida a las 19:00; falta confirmar el lugar.", TeamProgress.Status.ACHIEVED),
        )
        for team_name, title, description, status in progress_data:
            TeamProgress.objects.get_or_create(
                team=teams[team_name], title=title,
                defaults={"description": description, "status": status},
            )

        weekly_events = (
            ("Reunión", 2, 19, 0, "Reunión semanal de los miércoles."),
            ("Reunión", 6, 11, 0, "Reunión semanal de los domingos."),
            ("Ensayo de adoración · A&A en la Roca", 3, 18, 30, "Ensayo semanal del grupo de adoración. Repertorio en preparación: Al estar ante ti y Unción en el aire."),
            ("Enseñanza bíblica para niños · Kids", 6, 11, 0, "Enseñanza dominical de Kids, a las 11:00."),
            ("Reunión de oración · Grupo de Oración", 1, 19, 0, "Reunión semanal los martes a las 19:00. Lugar pendiente de confirmar."),
        )
        for title, weekday, hour, minute, description in weekly_events:
            event = next((
                candidate for candidate in ChurchEvent.objects.filter(title=title, repeat_weekly=True)
                if timezone.localtime(candidate.date).weekday() == weekday
            ), None)
            if event is None:
                ChurchEvent.objects.create(
                    title=title,
                    date=next_weekly_date(weekday, hour, minute),
                    repeat_weekly=True,
                    description=description,
                    is_published=True,
                )
            else:
                event.description = description
                event.is_published = True
                event.save(update_fields=("description", "is_published"))

        milestones = (
            ("Febrero 2019", "Inicio de la obra en Curicó", "Primeras reuniones familiares en el hogar bajo cobertura de IPA.", 1),
            ("Julio 2019", "Primera familia integrada", "La congregación comienza a extenderse a nuevos hogares de Curicó.", 2),
            ("Enero 2020", "Primer culto en sede arrendada", "Apertura de un espacio estable para adoración y discipulado.", 3),
        )
        for year, title, description, order in milestones:
            ChurchMilestone.objects.get_or_create(
                year=year, title=title,
                defaults={"description": description, "order": order, "is_active": True},
            )

        pastor_user = User.objects.get(username="Pastor_IPA")
        PersonalNote.objects.get_or_create(
            owner=pastor_user,
            title="Revisión mensual de equipos",
            defaults={"body": "Confirmar fecha de salida al cerro con Activos por Cristo y lugar del Grupo de Oración."},
        )
        PersonalNote.objects.get_or_create(
            owner=demo_leader,
            title="Acuerdos de Activos por Cristo",
            defaults={"body": "Coordinar turnos semanales para mensajes de ánimo y visitas en consultorios."},
        )

        if not PrayerRequest.objects.exists():
            PrayerRequest.objects.create(
                name="Familia González",
                contact="+56 9 8412 3300",
                message="Agradecemos su oración por salud y fortaleza laboral para nuestra familia.",
            )
            PrayerRequest.objects.create(
                name="Hermana Camila",
                contact="",
                message="Oración por sabiduría y paz en los estudios de este semestre.",
            )

        if not MemberRegistration.objects.exists():
            MemberRegistration.objects.create(
                full_name="Matías Rojas",
                email="matias.rojas@example.cl",
                phone="+56 9 7654 3210",
                message="Asistimos los domingos con mi familia y queremos integrarnos formalmente.",
                privacy_consent=True,
                status=MemberRegistration.Status.PENDING,
            )
            MemberRegistration.objects.create(
                full_name="Valentina Soto",
                email="",
                phone="+56 9 6123 4567",
                message="Me interesa participar en el equipo de servicio y oración.",
                privacy_consent=True,
                status=MemberRegistration.Status.CONTACTED,
            )

        if not ActivityLog.objects.exists():
            sample_progress = TeamProgress.objects.filter(team=teams["Grupo de Oración"]).first()
            ActivityLog.objects.create(
                actor=admin_user,
                action="Crear",
                model_name="Equipo de liderazgo",
                object_id=str(teams["Activos por Cristo"].pk),
                summary="Configuró el equipo Activos por Cristo y asignó al líder de demostración",
            )
            ActivityLog.objects.create(
                actor=pastor_user,
                action="Modificar",
                model_name="Avance de equipo",
                object_id=str(sample_progress.pk) if sample_progress else "",
                summary="Confirmó estado Logrado en Mantener reunión semanal de oración los martes",
            )
            ActivityLog.objects.create(
                actor=None,
                action="Recibir",
                model_name="Solicitud de membresía",
                object_id="1",
                summary="Se recibió una solicitud de membresía",
            )

        self.stdout.write(self.style.SUCCESS("Datos de IPA listos: seis equipos, hitos, notas, avances y agenda semanal."))
        for role, username in accounts.items():
            self.stdout.write(f"{role}: {username} · contraseña definida mediante DJANGO_DEMO_PASSWORD")
