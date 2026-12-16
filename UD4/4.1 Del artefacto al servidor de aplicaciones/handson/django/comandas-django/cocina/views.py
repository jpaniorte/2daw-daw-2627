"""Comandas v1 (Django): la carta y la página de diagnóstico del despliegue."""
import os
import platform

import django
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render

PLATOS = [("Paella", "12,50"), ("Gazpacho", "6,00"), ("Tortilla de patatas", "8,00")]


def inicio(request):
    local = os.environ.get("COMANDAS_LOCAL") or "(local sin configurar)"
    return render(request, "cocina/inicio.html", {"local": local, "platos": PLATOS})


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

    total = len(filas)
    texto = [
        "Comandas v1 · Django",
        f"Servidor ....... {request.META.get('SERVER_SOFTWARE', '?')} (Python {platform.python_version()}, Django {django.get_version()})",
        "",
        *filas,
        "",
        f"Esquema ........ {request.scheme}",
        f"Resultado ...... {ok}/{total}" + ("  ✔ todo en verde" if ok == total else ""),
    ]
    return HttpResponse("\n".join(texto) + "\n", content_type="text/plain; charset=utf-8")
