# Comandas v2 · Django — Requisitos de despliegue

Entregamos **`comandas-django/`** (v2). Todo lo de la v1 sigue igual (Gunicorn con `comandas.wsgi`, `collectstatic`, variables `DJANGO_*` y `COMANDAS_LOCAL`, `http://django.localhost/`). **Novedades:**

## Base de datos
- **MariaDB 11**, base de datos `comandas`, con un **usuario propio** (no `root`). La tabla `platos` se crea con `initdb/01-esquema.sql`.
- *Driver*: **`mysqlclient`** (ya en `requirements.txt`). Se compila al instalarlo: la imagen necesita los paquetes del sistema `pkg-config`, `default-libmysqlclient-dev` y `build-essential`.

| Variable de entorno | Valor | Por defecto |
|---|---|---|
| `DB_HOST` | Servidor de la base de datos | `db` |
| `DB_PORT` | Puerto | `3306` |
| `DB_NAME` | Base de datos | `comandas` |
| `DB_USER` | Usuario | — |
| `DB_PASSWORD` | Contraseña (fuera del repositorio) | — |

## Migraciones
- Las tablas propias de Django (sesiones) se crean con **`python manage.py migrate`**, que debe ejecutarse en cada despliegue, **antes** de arrancar Gunicorn y con la base de datos ya disponible.

## Sesiones
- Se guardan en la base de datos (tabla `django_session`).

## Salud
- `GET /health` responde **200** si la aplicación y la base de datos funcionan, y **503** si no.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]` y el contador de visitas de la sesión.
