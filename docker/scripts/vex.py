"""Versioned VEX inventory and fail-closed development policy for FORMA."""
import csv
import hashlib
import json
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
START = date(2026, 12, 30)
END = date(2027, 1, 29)
IMAGES = ["db", "redis", "mailpit", "forma-runtime:f0f", "forma-python:foundation",
          "forma-frontend:foundation", "forma-build:foundation", "forma-proxy:foundation"]


def inventory():
    with (ROOT / "docs/F0G1.csv").open(encoding="utf8") as source:
        for row in csv.DictReader(source):
            yield ("db", row["binario"], row["version"], row["CVE"], row["nivel CI"])
    for image in IMAGES[1:]:
        busybox = {"redis": "1.37.0-r24", "forma-proxy:foundation": "1.37.0-r35"}.get(image, "1.38.0-r13")
        for name in ("busybox", "busybox-binsh", "ssl_client"):
            yield image, name, busybox, "CVE-2026-157324", "High"
        for name in ("libssl3", "libcrypto3"):
            yield image, name, "3.5.10-r0", "CVE-2026-120664", "High"
        if image in IMAGES[3:5]:
            for cve in ("CVE-2026-154739", "CVE-2026-154740"):
                yield image, "sqlite-libs", "3.54.1-r2", cve, "High"
    yield "redis", "redis", "8.2.13", "CVE-2026-156562", "High"


def document():
    groups = {}
    for image, package, version, cve, _ in inventory():
        product = {"@id": "urn:forma:image:" + image,
                   "subcomponents": [{"@id": f"pkg:generic/{package}@{version.replace(':', '%3A').replace('+', '%2B')}"}]}
        groups.setdefault(cve, []).append(product)
    statements = []
    for cve, products in sorted(groups.items()):
        statement = {"vulnerability": {"@id": "https://www.cve.org/CVERecord?id=" + cve,
                                       "name": cve}, "products": products, "status": "affected",
                     "action_statement": "Restrict to isolated synthetic development. See docs/SECURITY.md and docs/F0G1.md. Block deployment."}
        if cve in {"CVE-2026-119586", "CVE-2026-74860", "CVE-2026-157324"}:
            statement.pop("action_statement")
            statement.update(status="not_affected", justification="vulnerable_code_not_in_execute_path",
                             impact_statement={"CVE-2026-119586": "SQLite shell absent from PostgreSQL image.",
                                               "CVE-2026-74860": "Python libxml2 bindings absent from PostgreSQL image.",
                                               "CVE-2026-157324": "No BusyBox httpd or CGI in the audited topology."}[cve])
        elif cve in {"CVE-2026-19499", "CVE-2026-111423"}:
            statement.pop("action_statement")
            statement.update(status="under_investigation", status_notes="Debian and upstream ranges differ.")
        statements.append(statement)
    return {"@context": "https://openvex.dev/ns/v0.2.0", "@id": "urn:forma:vex:20261230",
            "author": "FORMA", "timestamp": "2026-12-30T17:00:00Z", "version": 1,
            "statements": statements}


def fingerprint():
    digest = hashlib.sha256()
    for path in ("Dockerfile.backend", "Dockerfile.frontend", "docker-compose.yml",
                 "docker-compose.override.yml", "docker-compose.test.yml", "docker-compose.prod.yml",
                 "docker/scripts/vex.py", "docker/scripts/audit-images.py", "docs/F0G1.csv",
                 "docs/forma.vex.json", ".github/workflows/forma.yml"):
        digest.update((ROOT / path).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def decision(findings, approval, today=None):
    today = today or datetime.now(timezone.utc).date()
    if not findings:
        return True
    known = set(inventory())
    if not START <= today < END or approval != fingerprint():
        return False
    return all(key in known and not fix for key, fix in findings)


if __name__ == "__main__":
    print(json.dumps(document(), indent=2))
