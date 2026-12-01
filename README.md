# IPA Curicó en la Roca

Aplicación web de la Evaluación N4 para el sitio público y la gestión pastoral de IPA Curicó · en la Roca. Está desarrollada con Django 5.2, Django REST Framework y Bootstrap 5.3. Usa SQLite en local y PostgreSQL en producción.

## Sitio publicado

- Sitio: <https://ipa-curico.onrender.com>
- Administración: <https://ipa-curico.onrender.com/admin/>
- Portal de Pastor y Líder: <https://ipa-curico.onrender.com/portal/ingresar/>
- API de agenda: <https://ipa-curico.onrender.com/api/agenda/>

## Funciones

- Sitio público, calendario de actividades, formularios y contenido editable.
- Portal privado con roles, avances de equipos, notas privadas, historial y reportes CSV, Excel y PDF.
- API REST de agenda con búsqueda, filtros y paginación.
- Sección musical con una lista de reproducción externa; el sitio no publica letras de canciones.

## Cuentas de demostración local

El comando `cargar_datos_demo` crea estas cuentas para las pruebas locales:

| Rol | Usuario | Inicio de sesión |
|---|---|---|
| Administrador | `admin` | `/admin/` |
| Pastor | `Pastor_IPA` | `/portal/ingresar/` |
| Líder de equipo | `Lider_IPA` | `/portal/ingresar/` |

La contraseña de las cuentas de prueba la defines localmente con DJANGO_DEMO_PASSWORD. No se guarda en el código ni en el repositorio.

## Ejecutar en Windows

Abre PowerShell en la carpeta del proyecto y ejecuta, línea por línea:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata web/fixtures/contenido_publico.json
.\.venv\Scripts\python.exe manage.py setup_roles
$env:DJANGO_DEMO_PASSWORD = Read-Host "Define una contraseña temporal para las cuentas de prueba"
.\.venv\Scripts\python.exe manage.py cargar_datos_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Deja abierta esa ventana mientras usas el sitio. Para detener el servidor, presiona `Ctrl + C`. Si PowerShell no reconoce `python`, instala Python y vuelve a abrirlo.

## Direcciones locales

- Sitio: <http://127.0.0.1:8000/>
- Calendario: <http://127.0.0.1:8000/calendario-eventos/>
- Administración: <http://127.0.0.1:8000/admin/>
- Portal de Pastor y Líder: <http://127.0.0.1:8000/portal/ingresar/>
- API de agenda: <http://127.0.0.1:8000/api/agenda/>

## Roles y permisos

- **Administrador:** gestiona el contenido, las cuentas, equipos, asignaciones e historial desde `/admin/`.
- **Pastor:** revisa todos los equipos, actualiza avances, edita su perfil, guarda notas privadas, consulta historial y descarga reportes.
- **Líder de equipo:** ve los equipos que le asignó Administración, actualiza sus avances y administra sus propias notas.

Después de ejecutar `setup_roles`, crea usuarios normales y asígnales el grupo **Pastor** o **Líder de equipo**. En **Equipos de liderazgo**, relaciona cada líder en **Líderes asignados**. El administrador se crea con `createsuperuser`; no se asigna como grupo. Cierra sesión entre cuentas para probar cada rol.

## API de agenda

- `GET /api/` muestra el índice de la API.
- `GET /api/agenda/` lista próximos eventos publicados y admite `buscar`, `desde`, `hasta`, `orden` y `page`.
- `POST /api/agenda/` crea eventos y requiere autenticación de Administrador o Pastor. Valida fechas futuras y evita duplicados publicados en el mismo horario.

## Funciones de evaluación

El proyecto incluye entidades relacionadas y operaciones CRUD; protección de rutas por rol; notas privadas por propietario; edición de perfil y cambio de contraseña; un panel con cuatro indicadores, progreso y actividad reciente; avances con tres estados; búsqueda, filtros, orden y paginación; reportes que respetan los filtros elegidos; e historial con fecha, actor y permisos. Un avance no concretado debe incluir una explicación.

## Agenda y datos de demostración

El comando `cargar_datos_demo` crea seis equipos, avances para reportes y reuniones semanales. La agenda de ejemplo incluye oración los martes a las 19:00, reunión los miércoles a las 19:00, ensayo de A&A en la Roca los jueves a las 18:30 y reunión/Kids los domingos a las 11:00. El lugar de oración y la fecha de la salida al cerro quedan pendientes de confirmación. Los responsables se muestran como información de equipo; no se crean cuentas personales para ellos.

La pantalla **Reportes** usa Bootstrap 5.3 desde CDN para su diseño; necesita Internet para cargar esos estilos.

## Estructura principal

```text
iglesia_project/      Configuración Django, URLs y servidores
web/api/              Serializadores, permisos y API REST
web/fixtures/         Contenido público de demostración
web/management/       Comandos para roles y datos de práctica
web/migrations/       Cambios de esquema de la base de datos
web/static/web/       Estilos, JavaScript e imágenes
web/templates/web/    Páginas públicas y portal privado
web/admin.py          Gestión CRUD, filtros e historial
web/forms.py          Formularios y validaciones
web/models.py         Entidades y relaciones
web/urls.py           Rutas del sitio y portal
web/views.py          Páginas, procesos, informes e historial
build.sh              Preparación para el hosting
manage.py             Comandos de Django
render.yaml           Configuración de Render
requirements.txt      Dependencias de Python
```

## Uso de herramientas de IA

Se utilizaron herramientas de inteligencia artificial como apoyo para organizar el código, implementar funciones, revisar pruebas y preparar la documentación.