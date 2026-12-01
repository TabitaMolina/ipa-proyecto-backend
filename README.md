# IPA Curicó en la Roca

Aplicación web para el sitio público y la gestión pastoral de IPA Curicó · en la Roca. Está desarrollada con Django 5.2, Django REST Framework y Bootstrap 5.3. Usa SQLite en local y PostgreSQL en producción.

## Funciones

- Sitio público, calendario de actividades y formularios.
- Portal privado con roles de Administración, Pastor y Líder de equipo.
- Gestión de equipos, avances, historial y reportes CSV, Excel y PDF.
- API REST de agenda con filtros, búsqueda y paginación.

## Ejecutar en Windows

Desde esta carpeta, ejecuta en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata web/fixtures/contenido_publico.json
.\.venv\Scripts\python.exe manage.py setup_roles
.\.venv\Scripts\python.exe manage.py cargar_datos_demo
.\.venv\Scripts\python.exe manage.py runserver
```

El comando `cargar_datos_demo` genera cuentas y contenido de práctica para uso local. No uses esas cuentas en producción. Para detener el servidor, presiona `Ctrl + C`.

## Direcciones locales

- Sitio: <http://127.0.0.1:8000/>
- Calendario: <http://127.0.0.1:8000/calendario-eventos/>
- Portal: <http://127.0.0.1:8000/portal/ingresar/>
- Administración: <http://127.0.0.1:8000/admin/>
- API de agenda: <http://127.0.0.1:8000/api/agenda/>

## Publicar en Render

El archivo `render.yaml` configura el servicio web y PostgreSQL como un Blueprint. Render instala las dependencias y ejecuta `build.sh`; el servidor inicia con `gunicorn iglesia_project.wsgi:application`.

Antes de usar el sitio públicamente, configura `DJANGO_LOAD_DEMO_DATA=0` en Render y crea allí una cuenta administradora nueva. Guarda las claves en la configuración de Render; no las agregues al repositorio. Los archivos cargados desde el administrador necesitan almacenamiento persistente.

La URL pública se agregará cuando el despliegue en Render quede activo.