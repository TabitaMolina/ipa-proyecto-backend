# Guion de Presentación y Defensa — Evaluación Sumativa N4 (Programación Back-End)

- **Asignatura:** Programación Back-End (`TI3041`) — Docente: **David Zúñiga Rubilar** (Sede Curicó)
- **Proyecto:** Sistema Web de Gestión Comunitaria y Pastoral **«IPA Curicó · en la Roca»**
- **Duración recomendada:** **10 a 12 minutos** (demostración en vivo + explicación técnica)
- **Formato:** Dividido para **2 expositoras** (**Bloque A: Compañera** / **Bloque B: Tabita**), cubriendo los **15 requisitos (`RF01`–`RF15`)** y los **15 criterios de evaluación (90 pts)**.

---

## Preparación antes de empezar (Checklist 2 minutos antes)

1. Abrir **3 ventanas/pestañas** en el navegador (o 2 + ventana incógnito para cambiar de rol rápido):
   - **Pestaña 1:** Sitio público → `http://127.0.0.1:8000/` *(o la URL pública del hosting cuando esté desplegado)*
   - **Pestaña 2:** Portal de liderazgo → `http://127.0.0.1:8000/portal/ingresar/`
   - **Pestaña 3:** API REST navegable → `http://127.0.0.1:8000/api/agenda/`
2. Tener abierto **VS Code** con la carpeta del proyecto para mostrar rápidamente `models.py`, `views.py`, `forms.py`, `web/api/` y `tests.py` si el profesor pregunta por el código.
3. Tener a mano las **3 cuentas de prueba** (todas con contraseña **`IPA2026`**):
   - **Administrador (Staff/Superusuario):** `admin` → entra directo a `/admin/`
   - **Pastor:** `Pastor_IPA` → entra a `/portal/` (ve todos los equipos, reportes, historial y crea eventos por API)
   - **Líder de equipo:** `Lider_IPA` → entra a `/portal/` (solo ve y actualiza su equipo asignado: *Activos por Cristo*)

---

## BLOQUE A (Expositora 1 — 0:00 a 5:30): Introducción, Arquitectura, Sitio Público, Modelos, CRUD y Roles

### 1. Introducción y problemática (`0:00 – 1:00`)
> **En pantalla:** Portada pública `http://127.0.0.1:8000/` (si aparece el modal de bienvenida, mostrarlo brevemente y cerrarlo).

**Lo que dicen:**
> «Buenos días profesor David. Nosotras desarrollamos el sistema web **IPA Curicó · en la Roca**, orientado a resolver la gestión comunitaria, pastoral y operativa de una iglesia local.
>
> En el día a día, este tipo de comunidades suele manejar su información de forma dispersa: avisos y calendarios por chat, solicitudes de oración o membresía sin seguimiento, y avances de equipos ministeriales en planillas separadas. Nuestro sistema unifica en una sola plataforma web un **sitio público administrable**, un **portal privado por roles para seguimiento de equipos**, **reportes exportables**, **historial de auditoría** y una **API RESTful** conectada a la misma base de datos.»

---

### 2. Organización del proyecto Django y Modelos (`RF01` y `RF02` — `1:00 – 2:15`)
> **En pantalla:** Mostrar brevemente en VS Code el árbol del proyecto (`iglesia_project/`, `web/`, `web/api/`, `web/templates/`, `web/migrations/`) y abrir `web/models.py`.

**Lo que dicen:**
> «En cuanto a arquitectura (**RF01**), el proyecto está construido en **Django 5.2**, con separación clara de proyecto (`iglesia_project`) y aplicación (`web`), subpaquete `web/api/` para DRF, formularios en `forms.py`, control de roles en `roles.py`, auditoría en `audit.py`, plantillas HTML, Bootstrap 5.3 en la vista de reportes y soporte para **SQLite** en desarrollo y **PostgreSQL** en producción mediante `dj-database-url`.
>
> En base de datos (**RF02**), implementamos **10 modelos propios** —superando el mínimo de cuatro—, entre ellos:
> - `SiteContent` (identidad visual y textos administrables),
> - `CommunityMoment`, `ChurchMilestone` y `ChurchEvent` (vida comunitaria, trayectoria y agenda),
> - `LeadershipTeam` con relación **ManyToMany** hacia `User` para asignar líderes,
> - `TeamProgress` con clave foránea **ForeignKey** a `LeadershipTeam`,
> - `PersonalNote` con **ForeignKey** al usuario propietario,
> - `PrayerRequest`, `MemberRegistration` y `ActivityLog` con **ForeignKey** al usuario actor.»

---

### 3. Funcionalidades Públicas, Reglas de Negocio y Funcionalidad Adicional (`RF04` y `RF15` — `2:15 – 3:30`)
> **En pantalla:** Navegar por `/` → hacer clic en **Calendario de eventos** (`/calendario-eventos/`) → probar **Pedir oración** (`/oracion/`) y **Ser miembro** (`/membresia/`).

**Lo que dicen:**
> «En el sitio público incorporamos funcionalidades adicionales integradas al proyecto (**RF15**):
> 1. Un **calendario interactivo en JavaScript** (`mini-calendar.js` en el inicio y `agenda.js` en `/calendario-eventos/`) que marca los días con actividad, expande eventos semanales recurrentes (`repeat_weekly`) y permite filtrar por día o mes.
> 2. Carga de **imágenes desde administración** y ventanas dinámicas configurables (Bienvenida y Palabra de hoy).
>
> En **Pedir oración** (`/oracion/`) y **Ser miembro** (`/membresia/`) mostramos nuestras **validaciones y reglas de negocio (RF04)**:
> - En `PrayerRequestForm`, el método `clean_message()` filtra lenguaje ofensivo.
> - En `MemberRegistration`, `clean()` exige ingresar correo electrónico **o** teléfono y marcar obligatoriamente la casilla de consentimiento de privacidad (`privacy_consent`).»

*(Demostración rápida opcional: intentar enviar `/membresia/` sin correo/teléfono para que muestre la validación, luego enviarla con datos válidos para mostrar el mensaje de confirmación).*

---

### 4. Autenticación, Roles, Permisos y CRUD (`RF03`, `RF05`, `RF06`, `RF07` — `3:30 – 5:30`)
> **En pantalla:** Ir a `/portal/ingresar/`, intentar entrar directo a `/portal/` sin sesión (mostrar redirección al login). Luego entrar primero como **`Lider_IPA`** (clave `IPA2026`).

**Lo que dicen:**
> «El sistema maneja **autenticación y sesiones (RF05)** protegiendo todas las rutas privadas con `@login_required` y **tres roles diferenciados (RF06)**:
> 1. **Administrador (`admin`):** usuario `staff`/`superuser` que accede a `/admin/` para gestionar el CRUD completo de contenido, apariencia (colores del sitio), equipos, avances, solicitudes y usuarios.
> 2. **Líder de equipo (`Lider_IPA`):** al iniciar sesión con `Lider_IPA`, el sistema lo redirige a `/portal/` y **solo muestra su equipo asignado** (*Activos por Cristo*). Si este usuario intenta entrar por URL directa a `/portal/reportes/` o a `/admin/`, el sistema bloquea el acceso (HTTP `403 Forbidden` o redirección al login de admin).
> 3. **Pastor (`Pastor_IPA`):** tiene visión global de los 6 equipos, historial completo, reportes y escritura en la API.
>
> Además, cada usuario —Administrador, Pastor o Líder— cuenta con **gestión de perfil (RF07)** en `/portal/perfil/` y cambio de contraseña en `/portal/contrasena/` (el Administrador llega desde los enlaces «Mi perfil» y «Cambiar contraseña» de la barra de Django Admin), donde se muestra su rol actual y se actualiza su sesión de forma segura (`update_session_auth_hash`).
>
> En **CRUD completo (RF03)**, aquí mismo en el portal un miembro puede **crear, ver, editar y eliminar sus notas privadas (`PersonalNote`)** —con aislamiento estricto por propietario (`owner=request.user`, devolviendo `404` si intenta abrir la nota de otro usuario)— y el administrador realiza CRUD completo de todas las entidades en `/admin/`.»

*(En vivo con `Lider_IPA`: crear o editar una nota privada en `/portal/`, mostrar `/portal/perfil/`, y probar entrar a `/portal/reportes/` para demostrar el bloqueo `403`).*

---

## BLOQUE B (Expositora 2 — 5:30 a 11:00): Dashboard, Estados, Reportes, Historial, API REST y Despliegue

### 5. Dashboard con Indicadores/Gráfico y Gestión de Estados (`RF08`, `RF10`, `RF04` — `5:30 – 7:15`)
> **En pantalla:** Cerrar sesión de `Lider_IPA` y entrar con **`Pastor_IPA`** (clave `IPA2026`) en `/portal/ingresar/`.

**Lo que dicen:**
> «Ahora ingresamos como **Pastor (`Pastor_IPA`)**, quien visualiza el **Dashboard principal (RF08)**. Aquí observamos **cuatro indicadores calculados directamente desde la base de datos** (*Total registrados, Logrado, En proceso y No concretado*), una barra de porcentaje global y un **gráfico de barras apiladas por equipo** que se recalcula automáticamente cada vez que cambia un registro.
>
> Bajando a los equipos vemos la **gestión de estados del sistema (RF10)** en `TeamProgress`, que maneja tres estados: **Logrado**, **En proceso** y **No concretado**.
>
> Además, aquí aplicamos otra **regla de negocio crítica (RF04)**: si intentamos marcar un avance como *No concretado* dejando el detalle vacío, el método `clean()` del modelo bloquea el guardado y exige explicar el motivo. En cambio, si ingresamos un motivo o lo pasamos a *Logrado*, el cambio se guarda, actualiza de inmediato los indicadores y el gráfico del dashboard, y queda auditado.»

*(En vivo: intentar cambiar un avance a `No concretado` con detalle vacío → mostrar error; luego cambiarlo a `Logrado` con texto → mostrar cómo suben los indicadores y el gráfico arriba).*

---

### 6. Reportes, Búsquedas, Filtros, Paginación y Exportación (`RF09`, `RF11`, `RF15` — `7:15 – 8:45`)
> **En pantalla:** Clic en **Abrir reportes →** (`/portal/reportes/`).

**Lo que dicen:**
> «Desde el panel pasamos al módulo de **Reportes (`/portal/reportes/`)**, estilizado con **Bootstrap 5.3**, que integra **búsquedas, filtros, ordenamiento, paginación (RF09)** y **generación/exportación de reportes (RF11)**.
>
> Como ven, podemos buscar por texto (`buscar`), filtrar por rango de fechas (`desde`, `hasta`), por equipo (`equipo`), por estado (`estado`), y elegir el orden (`orden`). Además cuenta con paginación y resumen numérico en tiempo real de los resultados filtrados.
>
> Una característica clave de consistencia es que los botones **CSV**, **Excel (`.xlsx` con `openpyxl`)** y **PDF (generado con `ReportLab`, RF15)** reutilizan exactamente la misma función `_filtered_report_rows`, por lo que el archivo descargado coincide al 100 % con los filtros aplicados en pantalla.»

*(En vivo: aplicar un filtro por equipo o estado, mostrar la tabla filtrada y descargar uno de los reportes —por ejemplo PDF o Excel— para mostrarlo abierto).*

---

### 7. Historial de Operaciones (`RF12` — `8:45 – 9:20`)
> **En pantalla:** Ir a **Ver historial completo** (`/portal/historial/`).

**Lo que dicen:**
> «En `/portal/historial/` implementamos el **historial de operaciones (`ActivityLog`, RF12)**. Cada acción relevante —crear o editar avances, cambios en el administrador, actualizaciones de perfil, creación de eventos por API o recepción de solicitudes— registra automáticamente al **usuario actor**, el **tipo de operación**, el **detalle**, y la **fecha y hora**.
>
> También incluye buscador por texto, filtro por operación y paginación, respetando la privacidad: excluye el contenido privado de las notas personales y restringe a cada Líder únicamente a los registros de sus equipos.»

*(En vivo: mostrar la actualización de avance recién hecha en el paso 5 apareciendo arriba del historial).*

---

### 8. API RESTful con Django REST Framework (`RF13` — `9:20 – 10:25`)
> **En pantalla:** Abrir `http://127.0.0.1:8000/api/agenda/` (ya autenticados como `Pastor_IPA` en la misma sesión del navegador).

**Lo que dicen:**
> «Para el requisito **RF13**, desarrollamos una **API RESTful con Django REST Framework** en `web/api/`:
> - **`GET /api/agenda/`** entrega en formato **JSON** los próximos eventos publicados desde la misma base de datos del sistema web, soportando búsqueda (`?buscar=`), filtro de fechas (`?desde=&hasta=`), ordenamiento (`?orden=`) y paginación.
> - **`POST /api/agenda/`** permite crear nuevos eventos (solo a usuarios con rol **Administrador** o **Pastor** mediante la clase de permiso personalizada `PublicReadPastorWrite`; las visitas y los líderes pueden consultar pero reciben `403` si intentan crear).
>
> Además, el serializador `ChurchEventSerializer` aplica reglas de negocio: rechaza eventos publicados con fecha pasada y **previene eventos duplicados** en el mismo título y horario.»

*(En vivo en la interfaz Browsable API de DRF: crear un evento futuro en JSON o formulario HTML, mostrar la respuesta `201 Created` en JSON, y luego abrir `/calendario-eventos/` y recargar para demostrar que el evento creado desde la API aparece inmediatamente en la agenda web).*

---

### 9. Despliegue en Hosting, Pruebas Automatizadas y Cierre (`RF14` — `10:25 – 11:30`)
> **En pantalla:** Mostrar `README.md` / `render.yaml` / `build.sh` o el sitio publicado en la URL del hosting *(si ya lo subieron a Render/PythonAnywhere, mostrarlo directamente en la URL pública)*.

**Lo que dicen:**
> «Finalmente, respecto al **despliegue en producción (RF14)**, el proyecto quedó configurado con `WhiteNoise` para archivos estáticos comprimidos, `gunicorn` en el `Procfile`, variables de entorno en `.env.example`, soporte para PostgreSQL con `dj-database-url`, script `build.sh` idempotente y `render.yaml` para despliegue automatizado *(si ya tienen URL en Render/PythonAnywhere: «como pueden ver aquí en la URL pública operando en Internet»)*.
>
> Además verificamos el sistema con **24 pruebas automatizadas en `web/tests.py`** que validan permisos por URL, CRUD, reglas de negocio, reportes, filtros y la sincronización entre la API REST y la web. Muchas gracias profesor, quedamos atentas a sus preguntas.»

---

## Posibles preguntas del profesor (Defensa rápida)

1. **¿Cómo garantizan que un Líder o visitante no entre por URL directa a vistas privadas (`RF06`)?**  
   - Todas las vistas del portal usan `@login_required(login_url="web:portal_login")`. Además validan explícitamente `has_role(...)` o `item.team.leaders.filter(pk=request.user.pk).exists()`, devolviendo `HttpResponseForbidden` (`403`) si alguien intenta acceder por URL directa a `/portal/reportes/` o editar un equipo ajeno; en `PersonalNote` filtramos por `owner=request.user` (`404`).

2. **¿Cuáles son sus dos reglas de negocio principales (`RF04`)?**  
   - 1) **No duplicar eventos publicados** con el mismo nombre y horario (`ChurchEvent.clean()` y `ChurchEventSerializer.validate()`), además de exigir fecha futura en la API.  
   - 2) **Motivo obligatorio cuando un avance queda «No concretado»** (`TeamProgress.clean()`).  
   - *(Extra)* Filtro de lenguaje ofensivo en solicitudes de oración (`PrayerRequestForm`) y exigencia de contacto + consentimiento en membresía (`MemberRegistration`).

3. **¿Cómo aseguran que lo exportado en PDF/Excel/CSV coincida con la pantalla (`RF11`)?**  
   - Tanto la vista previa `reports` como `report_export` llaman a una única función compartida `_filtered_report_rows(request)` antes de generar la tabla paginada o construir el archivo CSV, Excel (`openpyxl`) o PDF (`ReportLab`).

4. **¿Qué modelos propios crearon y cómo se relacionan (`RF02`)?**  
   - 10 modelos propios en `web/models.py`, destacando `TeamProgress → LeadershipTeam` (`ForeignKey`), `LeadershipTeam ↔ User` (`ManyToManyField`), `PersonalNote → User` (`ForeignKey`) y `ActivityLog → User` (`ForeignKey` con `SET_NULL`).

5. **¿Cómo demuestran que la API comparte la misma base de datos que la web (`RF13`)?**  
   - `AgendaListCreateAPIView` consulta y guarda directamente sobre el modelo `ChurchEvent` de `web.models`. Al hacer `POST /api/agenda/`, el nuevo evento queda guardado en la misma tabla y aparece al instante tanto en `/calendario-eventos/` como en el reporte de agenda.
