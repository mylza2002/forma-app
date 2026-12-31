import os

from django.core.exceptions import ImproperlyConfigured


def database_schedule(environment: str) -> dict:
    defaults = {"development": "15", "test": "5", "production": "0"}
    try:
        seconds = int(os.environ.get("FORMA_PROBE_SECONDS", defaults[environment]))
    except (KeyError, ValueError) as exc:
        raise ImproperlyConfigured("Invalid FORMA_PROBE_SECONDS") from exc
    if seconds < 0:
        raise ImproperlyConfigured("Negative FORMA_PROBE_SECONDS")
    if not seconds:
        return {}
    return {
        "check-database": {
            "task": "core.check_database",
            "schedule": float(seconds),
            "options": {"expires": max(1, seconds - 1)},
        }
    }
