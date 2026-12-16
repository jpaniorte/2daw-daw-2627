# Comandas v2 · PHP — Requisitos de despliegue

Entregamos **`comandas-php/`** (v2). Todo lo de la v1 sigue igual (PHP 8.3 con PHP-FPM, raíz web `public/`, `COMANDAS_LOCAL`, `php.ini` de producción, `http://php.localhost/`). **Novedades:**

## Base de datos
- **MariaDB 11**, base de datos `comandas`, con un **usuario propio** (no `root`). Esquema inicial en `initdb/01-esquema.sql`.
- La aplicación se conecta con **PDO** y necesita la extensión **`pdo_mysql`**.

| Variable de entorno | Valor | Por defecto |
|---|---|---|
| `DB_HOST` | Servidor de la base de datos | `db` |
| `DB_PORT` | Puerto | `3306` |
| `DB_NAME` | Base de datos | `comandas` |
| `DB_USER` | Usuario | — |
| `DB_PASSWORD` | Contraseña (fuera del repositorio) | — |

## Sesiones
- Las sesiones de PHP (`PHPSESSID`) deben **sobrevivir** a la recreación del contenedor. La aplicación usa el almacenamiento estándar de PHP (`session.save_path`).

## Salud
- `GET /health` responde **200** si la aplicación y la base de datos funcionan, y **503** si no.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`, el contador de visitas de la sesión y dónde se guarda.
