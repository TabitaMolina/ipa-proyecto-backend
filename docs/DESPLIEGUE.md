# Publicar el proyecto en Render

El proyecto ya incluye `render.yaml` (Blueprint), `build.sh`, `Procfile`, WhiteNoise y soporte para PostgreSQL mediante `DATABASE_URL`. **La publicación debe hacerse desde la cuenta de Render de la estudiante**; al terminar se debe anotar aquí la URL pública.

## Pasos

1. Sube esta carpeta a un repositorio propio en GitHub (el `.gitignore` ya excluye `.venv/`, `.env` y `db.sqlite3`). La carpeta `media/momentos/` sí se sube porque contiene las fotos de la sección "Momentos".
2. En Render: **New > Blueprint**, conecta el repositorio y elige la rama principal. Render lee `render.yaml` y crea el servicio web y la base PostgreSQL.
3. Cuando Render pida las variables marcadas como secretas, completa:
   - `DJANGO_DEMO_PASSWORD`: contraseña de las cuentas de demostración (`admin`, `Pastor_IPA` y `Lider_IPA`). Si no la defines, se usaría `IPA2026`, que es pública en el guion: no lo dejes así en un sitio publicado.
   - `DJANGO_SUPERUSER_PASSWORD`: contraseña del administrador propio (`admin_ipa`, variable `DJANGO_SUPERUSER_USERNAME`).
   - `DJANGO_SUPERUSER_EMAIL`: correo de ese administrador.
   - No guardes ninguna de estas claves en Git.
4. Pulsa **Apply** y espera el primer despliegue. `build.sh` instala dependencias, migra la base, carga el contenido público, crea los roles (`setup_roles`), crea el superusuario y ejecuta `collectstatic`.
5. Entra a `https://TU-SERVICIO.onrender.com/admin/`, crea las cuentas Pastor y Líder de equipo, asigna cada grupo y relaciona líderes con sus equipos. Comprueba inicio de sesión, agenda, API, informes y permisos.
6. Registra la URL pública aquí: **Pendiente de publicar**.

## Limitaciones del plan gratuito de Render

- Los servicios web gratuitos **no tienen consola (Shell)**, por eso el superusuario se crea desde `build.sh` con variables de entorno en lugar de `createsuperuser` a mano.
- El servicio se duerme tras 15 minutos sin visitas y tarda cerca de un minuto en despertar.
- La base PostgreSQL gratuita **expira 30 días después de crearse** (más 14 días de gracia antes de borrarse). Para una entrega o defensa dentro de ese plazo funciona; para uso continuo hay que pasar a un plan de pago o migrar a otra base.
- El disco es temporal: las imágenes y PDF que se suban desde el administrador se pierden al reiniciar o redesplegar. Las fotos de `media/momentos/` y las de `web/static/web/images/` forman parte del código y no se pierden.
- Si `DJANGO_LOAD_DEMO_DATA=1`, cada despliegue ejecuta `cargar_datos_demo`. Ponla en `0` cuando ya no quieras datos de demostración.
