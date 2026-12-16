# Comandas v1 · Django — Requisitos de despliegue

Entregamos la carpeta **`comandas-django/`** (proyecto `comandas`, aplicación `cocina`) y su `requirements.txt`. No hay que modificarla.

## Servidor
- **Python 3.12**. Dependencias: `pip install -r requirements.txt` (incluye **Gunicorn**).
- Punto de entrada WSGI: **`comandas.wsgi`**. No usar `manage.py runserver` (es solo para desarrollo).
- Los estáticos se reúnen con `python manage.py collectstatic --noinput` en la carpeta que indique `DJANGO_STATIC_ROOT`, y se publican en `/static/`.
- La aplicación debe responder en `http://django.localhost/`.

## Configuración (variables de entorno)
| Variable | Valor | Por defecto (inseguro) |
|---|---|---|
| `COMANDAS_LOCAL` | El nombre del local | — |
| `DJANGO_SECRET_KEY` | Una clave larga y aleatoria, propia de cada entorno | Una de ejemplo |
| `DJANGO_DEBUG` | `0` en producción | `1` |
| `DJANGO_ALLOWED_HOSTS` | Nombres de dominio admitidos, separados por comas | Vacío |
| `DJANGO_STATIC_ROOT` | Carpeta donde `collectstatic` deja los estáticos | `./staticfiles` |
| `DJANGO_BEHIND_PROXY` | `1` si hay un proxy inverso delante: la aplicación tomará la IP de `X-Forwarded-For` y el esquema de `X-Forwarded-Proto` | `0` |

## Proxy
- El proxy debe enviar `X-Real-IP`, `X-Forwarded-For` y `X-Forwarded-Proto`.

## Comprobación
`GET /estado` muestra cada requisito con `[OK]` o `[FALTA]`. El despliegue está terminado cuando sale **todo en verde**, y la hoja de estilos de la portada responde 200.
