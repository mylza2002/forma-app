"""Emit or verify the OpenAPI document and TypeScript declarations without a live API."""
import argparse
import json
import os
import secrets
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
os.chdir(root)
schema_path = root / "docs/openapi.json"
types_path = root / "frontend/src/api/schema.d.ts"
parser = argparse.ArgumentParser()
parser.add_argument("--write", action="store_true", help="update both versioned artifacts")
args = parser.parse_args()


def build(target):
    tag = "forma-contract-" + target + ":f0d"
    subprocess.run(["docker", "build", "-q", "-f", "Dockerfile.backend", "--target", target, "-t", tag, "."], check=True)
    return tag


backend = build("runtime")
tools = build("contract")
isolated = ["docker", "run", "--rm", "--network", "none"]
variables = {
    "FORMA_ENV": "test",
    "FORMA_DB_HOST": "db",
    "FORMA_DB_NAME": "forma_test",
    "FORMA_DB_PORT": "5432",
    "FORMA_DB_USER": "forma_app",
    "FORMA_DB_PASSWORD": secrets.token_hex(24),
    "DJANGO_SECRET_KEY": secrets.token_hex(48),
    "CELERY_BROKER_URL": "redis://redis:6379/0",
    "FORMA_CACHE_URL": "redis://redis:6379/1",
}
schema = subprocess.check_output(
    isolated + [item for key in variables for item in ("-e", key)]
    + [backend, "python", "manage.py", "spectacular", "--format", "openapi-json", "--validate", "--fail-on-warn"],
    env={**os.environ, **variables},
)
json.loads(schema)
types = subprocess.check_output(
    isolated + ["-i", tools, "./node_modules/.bin/openapi-typescript"], input=schema
)
subprocess.run(
    isolated + ["-i", tools, "sh", "-ec",
        "cat >/tmp/schema.d.ts && ./node_modules/.bin/tsc --strict --noEmit --lib es2022 /tmp/schema.d.ts"],
    input=types, check=True,
)
stale = []
for path, data in [(schema_path, schema), (types_path, types)]:
    if args.write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    elif not path.exists() or path.read_bytes() != data:
        stale.append(str(path.relative_to(root)))
if stale:
    raise SystemExit("Out of sync: " + ", ".join(stale))
print("OpenAPI and TypeScript OK")
