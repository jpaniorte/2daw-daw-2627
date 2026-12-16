"""Punto de entrada WSGI: el servidor de aplicaciones (Gunicorn) llama a «application»."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "comandas.settings")
application = get_wsgi_application()
