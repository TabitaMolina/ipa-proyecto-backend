# IPA Curicó en la Roca — Sistema Web Django (Evaluación N4)

Aplicación web desarrollada en **Django 5.2**, **Django REST Framework**, **Bootstrap 5.3** y **SQLite/PostgreSQL** para la gestión pública, pastoral y operativa de **IPA Curicó · en la Roca**, cumpliendo los requisitos **RF01–RF15** de la asignatura *Programación Back-End (TI3041)*.

> Guía completa paso a paso en español disponible también en [Leeme.md](Leeme.md), documentación de endpoints en [docs/API.md](docs/API.md) y guía de publicación en [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

## Credenciales de prueba por rol

Contraseña para las tres cuentas de evaluación local/demo: **`IPA2026`**

| Rol | Usuario | Ruta de acceso | Permisos principales |
|---|---|---|---|
| **Administrador** | `admin` | `/admin/` | Gestión CRUD total, apariencia, equipos, asignaciones e historial completo |
| **Pastor** | `Pastor_IPA` | `/portal/ingresar/` | Dashboard global, actualización de todos los equipos, notas privadas, historial y reportes CSV/XLSX/PDF |
| **Líder de equipo** | `Lider_IPA` | `/portal/ingresar/` | Dashboard acotado a equipos asignados (`Activos por Cristo`), actualización de sus avances y notas propias |

## Instalación y ejecución local (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata web/fixtures/contenido_publico.json
.\.venv\Scripts\python.exe manage.py setup_roles
.\.venv\Scripts\python.exe manage.py cargar_datos_demo
.\.venv\Scripts\python.exe manage.py runserver
```

- Sitio público: <http://127.0.0.1:8000/>
- Calendario interactivo: <http://127.0.0.1:8000/calendario-eventos/>
- Portal de liderazgo: <http://127.0.0.1:8000/portal/ingresar/>
- Administración Django: <http://127.0.0.1:8000/admin/>
- API RESTful: <http://127.0.0.1:8000/api/agenda/>

## Endpoints de la API RESTful (`RF13`)

- `GET /api/` — Índice navegable de la API.
- `GET /api/agenda/` — Lista paginada de próximos eventos publicados (soporta `buscar`, `desde`, `hasta`, `orden`, `page`).
- `POST /api/agenda/` — Crea un nuevo evento en la base de datos (requiere sesión o Basic Auth como `Administrador` o `Pastor`; valida fechas futuras y duplicados).

## URL del sistema publicado en hosting (`RF14`)

- **Estado:** Pendiente de publicar desde cuenta personal en Render (`render.yaml` y `build.sh` incluidos) — ver [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

## Declaración sobre uso de herramientas de IA

Se utilizó un asistente de inteligencia artificial como apoyo para auditar requisitos técnicos, corregir pruebas y plantillas, estructurar la visualización de métricas y preparar la documentación y configuración de despliegue.
