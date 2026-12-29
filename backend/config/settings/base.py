import os

from django.core.exceptions import ImproperlyConfigured

from config.observability import configure_sentry
from config.schedule import database_schedule


def required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Missing {name}")
    return value


FORMA_ENV = required("FORMA_ENV")
SECRET_KEY = required("DJANGO_SECRET_KEY")
DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "rest_framework",
    "drf_spectacular",
    "apps.core",
    "apps.accounts",
]
MIDDLEWARE = [
    "apps.core.api.errors.request_context",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "config.security.api_csrf",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "accounts.User"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]
LANGUAGE_CODE = "es-co"
TIME_ZONE = "America/Bogota"
USE_TZ = True
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": required("FORMA_DB_NAME"),
        "USER": required("FORMA_DB_USER"),
        "PASSWORD": required("FORMA_DB_PASSWORD"),
        "HOST": required("FORMA_DB_HOST"),
        "PORT": int(required("FORMA_DB_PORT")),
        "OPTIONS": {"options": "-c search_path=forma,public", "connect_timeout": 4},
    }
}
CELERY_BROKER_URL = required("CELERY_BROKER_URL")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": required("FORMA_CACHE_URL"),
        "KEY_PREFIX": "forma",
        "OPTIONS": {"socket_connect_timeout": 3, "socket_timeout": 3},
    }
}
CELERY_TASK_IGNORE_RESULT = True
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_BEAT_SYNC_EVERY = 1
CELERY_BEAT_MAX_LOOP_INTERVAL = 5

CELERY_BEAT_SCHEDULE = database_schedule(FORMA_ENV)
CELERY_TIMEZONE = "UTC"
CELERY_ACCEPT_CONTENT = ["json"]

API_DOCS_ENABLED = FORMA_ENV in {"development", "test"}
TEMPLATES = [
    {"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}
]
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "apps.core.api.pagination.Page",
    "PAGE_SIZE": 20,
    "EXCEPTION_HANDLER": "apps.core.api.errors.exception_handler",
    "DATE_FORMAT": "iso-8601",
    "DATETIME_FORMAT": "iso-8601",
}
SPECTACULAR_SETTINGS = {
    "TITLE": "FORMA API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_DIST": "/api/docs/assets",
    "SWAGGER_UI_FAVICON_HREF": "",
    "SWAGGER_UI_SETTINGS": {"validatorUrl": None, "persistAuthorization": False},
}

CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SECURE_REFERRER_POLICY = "no-referrer"
X_FRAME_OPTIONS = "DENY"
CELERY_WORKER_HIJACK_ROOT_LOGGER = False
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"safe": {"()": "config.observability.JsonFormatter"}},
    "handlers": {"safe": {"class": "logging.StreamHandler", "formatter": "safe"}},
    "root": {"handlers": ["safe"], "level": "INFO"},
    "loggers": {
        name: {
            "handlers": ["safe"],
            "level": "INFO" if name == "forma" else "WARNING",
            "propagate": False,
        }
        for name in (
            "django",
            "django.server",
            "gunicorn.error",
            "gunicorn.access",
            "forma",
            "celery",
        )
    },
}
configure_sentry(os.environ.get("SENTRY_DSN", "").strip())
