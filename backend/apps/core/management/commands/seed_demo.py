from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    requires_system_checks: list[str] = []

    def handle(self, **options):
        if settings.FORMA_ENV not in {"development", "test"}:
            raise CommandError("seed_demo disabled in this environment")
        self.stdout.write("F0c: no demo entities yet. 0 changes.")
