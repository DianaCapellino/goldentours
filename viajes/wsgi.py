"""
WSGI config for viajes project.

PythonAnywhere: point your WSGI file to this module.
Example path: /home/<username>/viajes/viajes/wsgi.py
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'viajes.settings')

application = get_wsgi_application()
