from django.core.wsgi import get_wsgi_application
from django_prometheus.exports import SetupPrometheusEndpointOnPort

from config import configure

configure()
application = get_wsgi_application()

# Only Gunicorn opens this socket. Never start exporters in management commands.
SetupPrometheusEndpointOnPort(9100, addr="127.0.0.1")
