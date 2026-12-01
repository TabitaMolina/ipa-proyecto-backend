#!/usr/bin/env bash
set -o errexit

python -m pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py shell -c "from web.models import SiteContent; import sys; sys.exit(0 if SiteContent.objects.exists() else 1)" || python manage.py loaddata web/fixtures/contenido_publico.json
python manage.py setup_roles
if [ -n "${DJANGO_SUPERUSER_USERNAME:-}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
  python manage.py createsuperuser --noinput --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" || true
fi
if [ "${DJANGO_LOAD_DEMO_DATA:-1}" = "1" ]; then
  python manage.py cargar_datos_demo
fi
python manage.py collectstatic --noinput
