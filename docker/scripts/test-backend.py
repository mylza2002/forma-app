"""Run F0c in a new isolated project. Only its resources are disposable."""
import os
import secrets
import subprocess
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parents[2])
project = "forma-ci-" + secrets.token_hex(6)
print("Disposable project:", project, flush=True)
os.environ.update(COMPOSE_PROJECT_NAME=project, COMPOSE_PATH_SEPARATOR=os.pathsep,
                  COMPOSE_FILE=os.pathsep.join(["docker-compose.yml", "docker-compose.test.yml"]))
variants = {
    "trixie": "8c56a5f8982cf54400049fdfa1887ac6c3894f9a3c2e1c96646a69a7b9751084",
    "alpine": "e7642ac3e515e24afb33f63eb6a21f3326e4c0ae6110129f5ef206ee48502c93",
}
variant = None
if "--variant" in sys.argv:
    import tempfile
    variant = sys.argv[sys.argv.index("--variant") + 1]
    digest = variants[variant]
    folder = tempfile.TemporaryDirectory(prefix=project)
    override = Path(folder.name) / "candidate.yml"
    override.write_text(f"services:\n  db:\n    build: !reset null\n    pull_policy: missing\n    image: postgres:16.16-{variant}@sha256:{digest}\n")
    os.environ["COMPOSE_FILE"] += os.pathsep + str(override)
compose = ["docker", "compose", "-p", project]
run = ["run", "-T", "--no-deps", "--rm"]
manage = run + ["backend", "python", "manage.py"]


def dc(*args):
    subprocess.run(compose + list(args), check=True)


def database(*args):
    subprocess.run([sys.executable, "docker/scripts/database.py", *args], check=True)


if subprocess.check_output(compose + ["config", "--volumes"]).strip() == b"":
    raise RuntimeError("Missing volume definitions")
for resource in ("volume", "network"):
    if subprocess.check_output(["docker", resource, "ls", "-q", "--filter", "name=" + project]):
        raise RuntimeError("Unexpected existing resources")

try:
    dc("build", "-q", *([] if variant else ["db"]), "redis", "backend")
    dc("up", "-d", "--wait", "db", "redis")
    database("provision")
    database("provision")
    before = subprocess.run(compose + manage + ["health", "ready"], capture_output=True)
    if not before.returncode or b"Schema not ready" not in before.stderr:
        raise SystemExit("Expected missing schema")
    print("Confirmed not ready before migration", flush=True)
    database("migrate")
    database("migrate", "accounts", "zero")
    database("migrate")
    if variant:
        def query(sql):
            return subprocess.check_output(compose + [
                "exec", "-T", "db", "psql", "-XAtq", "-v", "ON_ERROR_STOP=1",
                "-U", "forma_test", "-d", "forma_test", "-c", sql
            ], text=True).strip()

        print(variant, query("SELECT version(),datcollate,similarity('forma','forma') FROM pg_database WHERE datname=current_database()"))
        marker = secrets.token_hex(16)
        query(f"CREATE TABLE probe(id text); INSERT INTO probe VALUES ('{marker}')")
        old = subprocess.check_output(compose + ["ps", "-q", "db"])
        dc("up", "-d", "--force-recreate", "--no-deps", "--wait", "db")
        if old == subprocess.check_output(compose + ["ps", "-q", "db"]) or query("SELECT id FROM probe") != marker:
            raise RuntimeError("Candidate persistence failed")
        print("Candidate persistence OK")
        query("DROP TABLE probe")
    dc(*manage, "check")
    dc(*manage, "makemigrations", "--check", "--dry-run")
    dc(*manage, "health", "ready")
    production = run + ["-e", "FORMA_ENV=production", "-e", "FORMA_HSTS_POLICY=preload", "-e", "DJANGO_ALLOWED_HOSTS=example.invalid", "backend"]
    missing = subprocess.run(compose + production + ["env", "-u", "DJANGO_SECRET_KEY", "python", "manage.py", "check"], capture_output=True)
    if not missing.returncode or b"Missing DJANGO_SECRET_KEY" not in missing.stderr:
        raise RuntimeError("Expected fail-closed production secret check")
    weak = subprocess.run(compose + production + ["python", "-c", "import os,secrets;os.environ['DJANGO_SECRET_KEY']=secrets.token_hex(48);import config.settings.production"], capture_output=True)
    if not weak.returncode or b"Unsafe production database credential" not in weak.stderr:
        raise RuntimeError("Weak production password guard")
    production += ["python", "-c", "import secrets,os,sys;os.environ['DJANGO_SECRET_KEY']=secrets.token_hex(48);os.environ['FORMA_DB_PASSWORD']=secrets.token_hex(24);os.execvp('python',['python','manage.py',*sys.argv[1:]])"]
    dc(*production, "check", "--deploy", "--fail-level", "WARNING")
    dc(*production, "shell", "-c", """
import os
from django.test import Client
from django.conf import settings
from config.schedule import database_schedule
client = Client(HTTP_HOST='example.invalid')
for path in ('/api/schema/', '/api/docs/', '/api/docs/assets/swagger-ui.css'):
    assert client.get(path, secure=True).status_code == 404, path
assert client.get('/api/v1/health/live/', secure=True).status_code == 200
assert not settings.API_DOCS_ENABLED
assert settings.CSRF_COOKIE_SECURE and settings.SESSION_COOKIE_SECURE
assert not settings.DEBUG
assert client.get('/api/v1/health/live/').status_code == 301
assert client.get('/api/v1/health/live/', HTTP_X_FORWARDED_PROTO='https').status_code == 200
print('Production cookies and TLS OK')
os.environ.pop('FORMA_PROBE_SECONDS', None)
assert not database_schedule('production')
print('Production routes closed OK')
""")
    denied = subprocess.run(compose + production + ["seed_demo"], capture_output=True)
    if not denied.returncode or b"seed_demo disabled" not in denied.stderr:
        raise RuntimeError("Production seed guard failed")
    print("Production checks and seed denial OK", flush=True)
    dc(*run, "-e", "FORMA_TEST_PROJECT=" + project, "-e", "COVERAGE_FILE=/tmp/.coverage",
       "backend", "pytest", "-p", "no:cacheprovider", "-q", "--cov", "--cov-report=term-missing", "--tb=short")
    dc(*run, "backend", "sh", "-ec",
       "pip check && ruff check --no-cache . && black --check . && mypy apps config tests")
    if "--recovery" in sys.argv:
        dc("up", "-d", "--wait", "--wait-timeout", "100", "backend", "worker", "beat")
        subprocess.run([sys.executable, "docker/scripts/recovery.py"],check=True)
finally:
    dc("down", "--volumes")
