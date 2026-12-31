import socket
import time
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.core.availability import Unavailable, check_dependencies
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
                    b"GET /api/v1/health/live/ HTTP/1.0\r\nX-Forwarded-Proto: https\r\nHost: "
                    + settings.ALLOWED_HOSTS[0].encode()
                    + b"\r\n\r\n"
                )
                response = sock.recv(128).split()
                if (
                    len(response) < 2
                    or not response[0].startswith(b"HTTP/")
                    or response[1] != b"200"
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
            try:
                check_dependencies(schema=level == "ready")
            except Unavailable as exc:
                raise CommandError(str(exc)) from exc
        self.stdout.write(level + " OK")
