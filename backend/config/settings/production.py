from django.core.exceptions import ImproperlyConfigured
from django.core.validators import validate_domain_name

from .base import *  # noqa: F403
from .base import CACHES, CELERY_BROKER_URL, DATABASES, SECRET_KEY, required

ALLOWED_HOSTS = [host.strip() for host in required("DJANGO_ALLOWED_HOSTS").split(",")]
for host in ALLOWED_HOSTS:
    validate_domain_name(host)
if (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 10
    or SECRET_KEY.startswith("django-insecure-")
):
    raise ImproperlyConfigured("Invalid DJANGO_SECRET_KEY")
if DATABASES["default"]["USER"] not in {"forma_app", "forma_migrator"}:
    raise ImproperlyConfigured("Unexpected DB role")
if (
    CELERY_BROKER_URL != "redis://redis:6379/0"
    or CACHES["default"]["LOCATION"] != "redis://redis:6379/1"
):
    raise ImproperlyConfigured("Expected private Redis endpoints")
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 3600
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
