from .base import *  # noqa: F403
from .base import DATABASES

if DATABASES["default"]["NAME"] != "forma_test" or DATABASES["default"]["HOST"] != "db":
    raise RuntimeError("Isolated PostgreSQL required")
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
