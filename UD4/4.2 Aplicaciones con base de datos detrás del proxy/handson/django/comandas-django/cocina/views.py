"""Comandas v2 (Django): la carta y la página de diagnóstico del despliegue."""
import os
import platform

import django
from django.conf import settings
from django.db import connection
from django.http import HttpResponse
from django.shortcuts import render



def platos():
    with connection.cursor() as c:
        c.execute("SELECT nombre, precio FROM platos ORDER BY id")
        return [(n, str(p)) for n, p in c.fetchall()]


def error_corto(e):
    return f"{type(e).__name__}: {e}"


def inicio(request):
    local = os.environ.get("COMANDAS_LOCAL") or "(local sin configurar)"
    try:
        lista, error = platos(), None
    except Exception as e:  # la página se muestra igualmente, con el error
        lista, error = [], error_corto(e)
    return render(request, "cocina/inicio.html", {"local": local, "platos": lista, "error": error})


def health(request):
    try:
        with connection.cursor() as c:
            c.execute("SELECT 1")
        return HttpResponse("ok\n", content_type="text/plain")
    except Exception as e:
        return HttpResponse(f"bd no disponible: {error_corto(e)}\n", status=503, content_type="text/plain")


def estado(request):
    filas, ok = [], 0

    def fila(bien, texto):
        nonlocal ok
        ok += bien
        filas.append(("[OK]    " if bien else "[FALTA] ") + texto)

    local = os.environ.get("COMANDAS_LOCAL")
    fila(bool(local), f"Configuración COMANDAS_LOCAL = {local}" if local else
         "Configuración COMANDAS_LOCAL: la variable de entorno no está definida (ver REQUISITOS.md)")

    real_ip = request.META.get("HTTP_X_REAL_IP")
    fila(bool(real_ip), f"Llega a través de Nginx (X-Real-IP: {real_ip})" if real_ip else
         "Llega a través de Nginx: no hay cabecera X-Real-IP (¿acceso directo o Nginx no la envía?)")

    vista = request.META.get("REMOTE_ADDR")
    if real_ip and real_ip == vista:
        fila(True, f"IP real del cliente = {vista}")
    elif real_ip:
        fila(False, f"IP real del cliente: la aplicación ve {vista} (el proxy), pero el cliente es {real_ip}")
    else:
        fila(False, f"IP real del cliente: la aplicación ve {vista} y no puede compararla (falta X-Real-IP)")

    fila(not settings.DEBUG, "DEBUG desactivado" if not settings.DEBUG else
         "DEBUG está activado: en un error se enseñaría el código y la configuración al visitante")

    propia = not settings.SECRET_KEY.startswith("django-insecure")
    fila(propia, "SECRET_KEY propia" if propia else
         "SECRET_KEY: es la de ejemplo del repositorio (falta DJANGO_SECRET_KEY)")

    try:
        n = len(platos())
        fila(True, f"Base de datos: conectada ({n} platos)")
        bd_ok = True
    except Exception as e:
        fila(False, f"Base de datos: {error_corto(e)}")
        bd_ok = False

    sesion = ""
    if bd_ok and "django_session" in connection.introspection.table_names():
        fila(True, "Tablas de Django creadas (migrate)")
        request.session["visitas"] = request.session.get("visitas", 0) + 1
        request.session.save()
        sesion = f"{request.session.session_key[:8]} · visitas = {request.session['visitas']}"
    elif bd_ok:
        fila(False, "Tablas de Django: no existen (falta ejecutar «python manage.py migrate»)")

    total = len(filas)
    texto = [
        "Comandas v2 · Django",
        f"Servidor ....... {request.META.get('SERVER_SOFTWARE', '?')} (Python {platform.python_version()}, Django {django.get_version()})",
        "",
        *filas,
        "",
        f"Sesión ......... {sesion or '(sin sesiones hasta que la BD y migrate estén listos)'}",
        f"Esquema ........ {request.scheme}",
        f"Resultado ...... {ok}/{total}" + ("  ✔ todo en verde" if ok == total else ""),
    ]
    return HttpResponse("\n".join(texto) + "\n", content_type="text/plain; charset=utf-8")
