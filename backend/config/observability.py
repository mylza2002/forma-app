import json
import logging
import re
from datetime import UTC, datetime
from uuid import UUID

import sentry_sdk
from django.core.exceptions import ImproperlyConfigured
from prometheus_client import Counter

requests = Counter("forma_http_responses", "HTTP responses by status class", ["family"])
logger = logging.getLogger("forma")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        # Never serialize arbitrary messages, exception text, arguments or extras.
        payload = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "event": "process",
        }
        if record.name == "forma" and isinstance(getattr(record, "rid", None), UUID):
            payload.update(
                event="http", request_id=str(record.rid), status=record.status
            )
        return json.dumps(payload)


def safe_event(event, hint):
    rid = event.get("tags", {}).get("request_id", "")
    if not re.fullmatch(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}", str(rid)):
        return None
    return {
        "event_id": event["event_id"],
        "level": "error",
        "message": "HTTP 500",
        "tags": {"request_id": rid},
    }


def configure_sentry(dsn):
    if not dsn:
        return
    if not re.fullmatch(r"https://[a-zA-Z0-9]+@[a-zA-Z0-9.-]+/[0-9]+", dsn):
        raise ImproperlyConfigured("Invalid Sentry configuration")
    sentry_sdk.init(
        dsn=dsn,
        default_integrations=False,
        auto_enabling_integrations=False,
        send_default_pii=False,
        max_breadcrumbs=0,
        before_send=safe_event,
        auto_session_tracking=False,
        send_client_reports=False,
    )


def observe(rid, status):
    requests.labels(f"{status // 100}xx").inc()
    logger.info("http", extra={"rid": UUID(rid), "status": status})
    if status == 500 and sentry_sdk.is_initialized():
        sentry_sdk.capture_event({"message": "HTTP 500", "tags": {"request_id": rid}})
