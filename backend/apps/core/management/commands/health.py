import socket
import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from redis import Redis

from config.celery import app


class Command(BaseCommand):
    requires_system_checks: list[str] = []

    def add_arguments(self, parser):
        parser.add_argument(
            "level", choices=["web", "worker", "beat", "dependencies", "ready"]
        )

    def handle(self, level, **options):
        if level == "web":
            with socket.create_connection(("127.0.0.1", 8100), timeout=2) as sock:
                sock.sendall(
                    b"GET / HTTP/1.0\r\nHost: "
                    + settings.ALLOWED_HOSTS[0].encode()
                    + b"\r\n\r\n"
                )
                response = sock.recv(128).split()
                if (
                    len(response) < 2
                    or not response[0].startswith(b"HTTP/")
                    or int(response[1]) >= 500
                ):
                    raise CommandError("Gunicorn not responding")
        elif level == "worker":
            node = "celery@" + socket.gethostname()
            replies = app.control.inspect(destination=[node], timeout=3).ping() or {}
            if replies.get(node, {}).get("ok") != "pong":
                raise CommandError("Worker unavailable")
        elif level == "beat":
            if time.time() - Path("/tmp/beat.tick").stat().st_mtime > 20:
                raise CommandError("Scheduler stalled")
        else:
            connection.ensure_connection()
            Redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=3).ping()
            if level == "ready":
                executor = MigrationExecutor(connection)
                if (
                    executor.migration_plan(executor.loader.graph.leaf_nodes())
                    or "accounts_user" not in connection.introspection.table_names()
                ):
                    raise CommandError("Schema not ready")
        self.stdout.write(level + " OK")
