import json
from uuid import UUID

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError
from django.test import override_settings
from redis.exceptions import ConnectionError as RedisDown
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.settings import api_settings
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from config.schedule import database_schedule

LIVE = "/api/v1/health/live/"
READY = "/api/v1/health/ready/"


def assert_problem(response, status, code):
    assert response.status_code == status
    assert response["Content-Type"] == "application/problem+json"
    body = response.json()
    assert body["status"] == status and body["code"] == code
    assert body["message"] == body["detail"]
    assert body["request_id"] == response["X-Request-ID"]
    assert body["instance"] == "urn:uuid:" + str(UUID(body["request_id"]))
    assert body["type"].endswith(code)
    assert body["title"] and isinstance(body["fields"], dict)
    assert "private-value" not in response.content.decode()


def test_denied_by_default():
    class Closed(APIView):
        def get(self, request):
            return Response({"unsafe": True})

    assert Closed.as_view()(APIRequestFactory().get("/")).status_code == 403


def test_live_without_database(client):
    first = client.get(LIVE, HTTP_X_REQUEST_ID="private-value")
    assert first.json() == {"status": "ok"}
    assert first.status_code == 200
    assert UUID(first["X-Request-ID"]).version == 4
    assert first["X-Request-ID"] != client.get(LIVE)["X-Request-ID"]
    assert "no-store" in first["Cache-Control"]


@pytest.mark.django_db
def test_ready(client):
    assert client.get(READY).json() == {"status": "ok"}


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("target", "error"),
    [
        ("django.db.backends.base.base.BaseDatabaseWrapper.cursor", OperationalError),
        ("redis.Redis.ping", RedisDown),
    ],
)
def test_dependencies(client, monkeypatch, target, error):
    def fail(*args, **kwargs):
        raise error("private-value")

    monkeypatch.setattr(target, fail)
    assert_problem(client.get(READY), 503, "service_unavailable")
    assert client.get(LIVE).status_code == 200


def test_safe_failures(client, monkeypatch):
    assert_problem(client.get("/api/v2/nope/?key=private-value"), 404, "not_found")
    assert_problem(client.post(LIVE), 405, "method_not_allowed")
    assert_problem(client.get(LIVE, HTTP_ACCEPT="text/plain"), 406, "not_acceptable")

    def broken(**kwargs):
        raise RuntimeError("private-value")

    monkeypatch.setattr("apps.core.api.views.check_dependencies", broken)
    assert_problem(client.get(READY), 500, "internal_error")


def test_validation_codes():
    from apps.core.api.errors import exception_handler

    result = exception_handler(
        serializers.ValidationError({"email": ["private-value"]}),
        {"request": APIRequestFactory().get("/")},
    )
    assert result.data["fields"] == {"email": ["invalid"]}
    assert "private-value" not in str(result.data)


@pytest.mark.parametrize(
    ("query", "size"),
    [
        ({}, 20),
        ({"page_size": "101"}, 100),
        ({"page_size": "0"}, 20),
        ({"page_size": "5", "page": "2"}, 5),
    ],
)
def test_pagination(query, size):
    pager = api_settings.DEFAULT_PAGINATION_CLASS()
    request = APIView().initialize_request(APIRequestFactory().get("/", query))
    with override_settings(ALLOWED_HOSTS=["testserver"]):
        items = pager.paginate_queryset(list(range(125)), request)
        result = pager.get_paginated_response(items).data
    assert len(items) == size
    assert set(result) == {"results", "next", "previous", "count"}
    assert result["count"] == 125 and result["next"]
    assert bool(result["previous"]) == ("page" in query)


def test_schema_and_swagger(client):
    schema = json.loads(client.get("/api/schema/").content)
    assert set(schema["paths"]) == {LIVE, READY}
    ready = schema["paths"][READY]["get"]["responses"]
    assert "application/problem+json" in ready["503"]["content"]
    assert "X-Request-ID" in ready["200"]["headers"]
    html = client.get("/api/docs/")
    assert html.status_code == 200 and b"SwaggerUIBundle" in html.content
    assert b"/api/schema/" in html.content
    for asset in (
        "swagger-ui.css",
        "swagger-ui-bundle.js",
        "swagger-ui-standalone-preset.js",
    ):
        response = client.get("/api/docs/assets/" + asset)
        assert response.status_code == 200
        assert sum(map(len, response.streaming_content)) > 1000


def test_probe_config(monkeypatch):
    monkeypatch.delenv("FORMA_PROBE_SECONDS", raising=False)
    assert database_schedule("production") == {}
    assert database_schedule("development")["check-database"]["schedule"] == 15
    monkeypatch.setenv("FORMA_PROBE_SECONDS", "42")
    assert database_schedule("production")["check-database"]["schedule"] == 42
    for raw in ("-1", "bad"):
        monkeypatch.setenv("FORMA_PROBE_SECONDS", raw)
        with pytest.raises(ImproperlyConfigured):
            database_schedule("test")


def test_wire_types():
    from datetime import UTC, datetime
    from decimal import Decimal

    from rest_framework.renderers import JSONRenderer

    class Sample(serializers.Serializer):
        id = serializers.UUIDField()
        instant = serializers.DateTimeField()
        day = serializers.DateField()
        value = serializers.DecimalField(max_digits=6, decimal_places=2)
        active = serializers.BooleanField()
        note = serializers.CharField(allow_null=True)

    instant = datetime(2026, 1, 1, 2, tzinfo=UTC)
    sample = Sample(
        {
            "id": UUID(int=1),
            "instant": instant,
            "day": instant.date(),
            "value": Decimal("12.40"),
            "active": False,
            "note": None,
        }
    )
    assert json.loads(JSONRenderer().render(sample.data)) == {
        "id": str(UUID(int=1)),
        "instant": "2025-12-31T21:00:00-05:00",
        "day": "2026-01-01",
        "value": "12.40",
        "active": False,
        "note": None,
    }


@pytest.mark.django_db
def test_stable_pages():
    from apps.accounts.models import User

    for n in (3, 1, 2):
        User.objects.create_user(f"user{n}@example.org", "CLIENT", id=UUID(int=n))

    def page(queryset, number):
        req = APIRequestFactory().get("/", {"page": number, "page_size": 2})
        pager = api_settings.DEFAULT_PAGINATION_CLASS()
        rows = pager.paginate_queryset(queryset, APIView().initialize_request(req))
        return [row.pk.int for row in rows]

    for qs in (User.objects.order_by(), User.objects.order_by("role")):
        assert page(qs, 1) + page(qs, 2) == [1, 2, 3]
    assert page(User.objects.order_by("-email"), 1) == [3, 2]
    with pytest.raises(ValueError):
        page(User.objects.order_by("?"), 1)


def test_url_inventory():
    from config.urls import urlpatterns

    assert sorted(str(route.pattern) for route in urlpatterns) == sorted(
        [
            LIVE[1:],
            READY[1:],
            "api/schema/",
            "api/docs/",
            "api/docs/assets/swagger-ui.css",
            "api/docs/assets/swagger-ui-bundle.js",
            "api/docs/assets/swagger-ui-standalone-preset.js",
        ]
    )
