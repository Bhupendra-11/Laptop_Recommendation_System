"""Expose the Django site to production WSGI web servers."""

# os selects the settings module before Django creates the web application.
import os
# Create the callable object a WSGI server uses to handle requests.
from django.core.wsgi import get_wsgi_application

# Tell web servers which settings to load, then expose the Django application.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lapmate.settings")
application = get_wsgi_application()
