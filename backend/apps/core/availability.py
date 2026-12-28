from django.conf import settings
from django.db import DatabaseError, connection
from django.db.migrations.executor import MigrationExecutor
from redis import Redis
from redis.exceptions import RedisError


class Unavailable(Exception):
    pass


def check_dependencies(*, schema: bool) -> None:
    """Verify SQL, broker and optionally all migration targets and the user table."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        with Redis.from_url(
            settings.CELERY_BROKER_URL, socket_connect_timeout=2, socket_timeout=2
        ) as client:
            client.ping()
        if schema:
            executor = MigrationExecutor(connection)
            if executor.migration_plan(executor.loader.graph.leaf_nodes()):
                raise Unavailable("Schema not ready")
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM forma.accounts_user LIMIT 0")
    except (DatabaseError, RedisError, OSError) as exc:
        raise Unavailable("Dependency unavailable") from exc
