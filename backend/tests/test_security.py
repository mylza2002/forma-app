import json
import logging
from uuid import uuid4

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.test import Client
from prometheus_client import generate_latest

from config import observability as obs

LIVE = "/api/v1/health/live/"


def test_headers_and_csrf(settings):
    client = Client(enforce_csrf_checks=True)
    for method in (client.post, client.put, client.patch, client.delete):
        result = method(LIVE, HTTP_ORIGIN="https://outside.invalid")
        assert result.status_code == 403
        assert result.json()["code"] == "permission_denied"
        assert result["X-Frame-Options"] == "DENY"
        assert "default-src 'none'" in result["Content-Security-Policy"]
        assert result["Referrer-Policy"] == "no-referrer"
        assert result["X-Content-Type-Options"] == "nosniff"
        assert "Access-Control-Allow-Origin" not in result
    assert client.post(LIVE).status_code == 403
    assert settings.CSRF_COOKIE_HTTPONLY and settings.SESSION_COOKIE_HTTPONLY
    assert settings.CSRF_COOKIE_SAMESITE == settings.SESSION_COOKIE_SAMESITE == "Lax"
    assert (
        client.options(LIVE, HTTP_ORIGIN="https://outside.invalid").get(
            "Access-Control-Allow-Origin"
        )
        is None
    )


def test_observability(client, monkeypatch):
    secret = "private-example-789"
    events = []
    monkeypatch.setattr(
        obs.logger,
        "handle",
        lambda record: events.append(obs.JsonFormatter().format(record)),
    )
    reply = client.get(
        "/api/" + secret + "/?value=" + secret,
        HTTP_AUTHORIZATION=secret,
        HTTP_COOKIE=secret,
    )
    entry = json.loads(events[-1])
    assert entry["request_id"] == reply["X-Request-ID"] and entry["status"] == 404
    assert secret not in events[-1] + reply.content.decode()
    metrics = generate_latest().decode()
    assert 'forma_http_responses_total{family="4xx"}' in metrics
    assert secret not in metrics and entry["request_id"] not in metrics
    assert client.get("/metrics").status_code == 404
    record = logging.LogRecord("django", 40, secret, 2, secret, (), None)
    assert secret not in obs.JsonFormatter().format(record)


def test_sentry_policy(monkeypatch):
    assert not obs.sentry_sdk.is_initialized()
    with pytest.raises(ImproperlyConfigured):
        obs.configure_sentry("http://invalid")
    options = {}
    monkeypatch.setattr(obs.sentry_sdk, "init", lambda **kwargs: options.update(kwargs))
    obs.configure_sentry("https://synthetic@example.invalid/1")
    assert not options["send_default_pii"] and not options["default_integrations"]
    sent: list[dict] = []
    monkeypatch.setattr(obs.sentry_sdk, "is_initialized", lambda: True)
    monkeypatch.setattr(obs.sentry_sdk, "capture_event", sent.append)
    rid = str(uuid4())
    obs.observe(rid, 500)
    event = dict(
        sent[0],
        event_id=uuid4().hex,
        request={"data": "private"},
        user={"id": "private"},
    )
    clean = options["before_send"](event, {})
    assert "private" not in str(clean) and clean["tags"]["request_id"] == rid
    assert obs.safe_event({}, {}) is None
