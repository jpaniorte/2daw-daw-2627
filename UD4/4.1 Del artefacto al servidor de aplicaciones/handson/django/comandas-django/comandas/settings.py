"""Comandas v1 (Django). Todo lo que cambia entre entornos se lee de variables de entorno."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Lo que debe aportar sistemas (ver REQUISITOS.md) ---------------------------------
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "django-insecure-cambiame-en-produccion")
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
DETRAS_DE_PROXY = os.environ.get("DJANGO_BEHIND_PROXY", "0") == "1"
if DETRAS_DE_PROXY:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
STATIC_ROOT = os.environ.get("DJANGO_STATIC_ROOT", str(BASE_DIR / "staticfiles"))
# --------------------------------------------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.staticfiles",
    "cocina",
]
MIDDLEWARE = [
    "cocina.middleware.IpRealDetrasDeProxy",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
ROOT_URLCONF = "comandas.urls"
WSGI_APPLICATION = "comandas.wsgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": []},
}]
DATABASES = {}
STATIC_URL = "/static/"
LANGUAGE_CODE = "es-es"
TIME_ZONE = "Europe/Madrid"
USE_TZ = True
