import runpy
import secrets
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.core.management import CommandError, call_command
from django.test import override_settings

from apps.core.services import business_date, business_now
from apps.core.tasks import check_database
from config.celery import app
from config.scheduler import SingletonScheduler


@pytest.mark.parametrize(
    ("instant", "expected"),
    [
        ("2027-01-01T00:00:00Z", "2026-12-31"),
        ("2027-01-01T04:59:59Z", "2026-12-31"),
        ("2027-01-01T05:00:00Z", "2027-01-01"),
        ("2028-03-01T04:59:59Z", "2028-02-29"),
        ("2028-03-01T05:00:00Z", "2028-03-01"),
        ("2026-06-14T05:00:00Z", "2026-06-14"),
    ],
)
def test_business_day(instant, expected):
    assert business_date(datetime.fromisoformat(instant)) == date.fromisoformat(
        expected
    )
    assert str(business_now().tzinfo) == "America/Bogota"
    with pytest.raises(ValueError):
        business_date(datetime(2026, 1, 1))


def test_seed():
    call_command("seed_demo")
    call_command("seed_demo")
    with override_settings(FORMA_ENV="production"), pytest.raises(CommandError):
        call_command("seed_demo")


def test_production(monkeypatch):
    from config.settings import base

    monkeypatch.delenv("DJANGO_ALLOWED_HOSTS", raising=False)
    with pytest.raises(ImproperlyConfigured):
        runpy.run_module("config.settings.production")
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "example.invalid")
    with pytest.raises(ImproperlyConfigured):
        runpy.run_module("config.settings.production")
    monkeypatch.setattr(base, "SECRET_KEY", secrets.token_hex(40))
    monkeypatch.setenv("FORMA_HSTS_POLICY", "host")
    with pytest.raises(ImproperlyConfigured, match="Unsafe production"):
        runpy.run_module("config.settings.production")
    monkeypatch.setitem(base.DATABASES["default"], "PASSWORD", secrets.token_hex(32))
    config = runpy.run_module("config.settings.production")
    assert not config["DEBUG"] and config["CSRF_COOKIE_SECURE"]
    assert not config["SECURE_HSTS_PRELOAD"]
    monkeypatch.setenv("FORMA_HSTS_POLICY", "invalid")
    with pytest.raises(ImproperlyConfigured):
        runpy.run_module("config.settings.production")


def test_scheduler_exclusion(tmp_path):
    path = str(tmp_path / "schedule")
    with patch.object(Path, "touch", autospec=True) as tick:
        scheduler = SingletonScheduler(app=app, schedule_filename=path)
        try:
            scheduler.tick()
            tick.assert_called_once()
            with pytest.raises(RuntimeError, match="already active"):
                SingletonScheduler(app=app, schedule_filename=path)
        finally:
            scheduler.close()
            scheduler.lock.close()


@pytest.mark.django_db
def test_real_dependencies():
    call_command("health", "dependencies")
    call_command("health", "ready")
    result = check_database.apply(throw=True)
    assert cache.get("probe:" + result.id)["retries"] == 0
