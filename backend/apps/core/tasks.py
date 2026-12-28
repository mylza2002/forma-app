from django.core.cache import cache
from django.db import OperationalError, connection
from redis.exceptions import RedisError

from config.celery import app


@app.task(bind=True, name="core.check_database", acks_late=True, max_retries=4)
def check_database(self):
    """Probe the database and record the latest successful execution in Redis."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT CURRENT_TIMESTAMP")
            stamp = cursor.fetchone()[0].isoformat()
        result = {"id": self.request.id, "at": stamp, "retries": self.request.retries}
        cache.set("probe:" + self.request.id, result, timeout=120)
        cache.set("probe:latest", result, timeout=120)
    except (OperationalError, RedisError) as exc:
        raise self.retry(
            exc=RuntimeError("dependency unavailable"),
            countdown=2 ** (self.request.retries + 1),
        ) from exc
