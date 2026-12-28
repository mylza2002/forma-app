"""Explicit PostgreSQL provisioning or schema management. Run from project root."""

import json
import os
import subprocess
import sys

action = sys.argv[1]
compose = ["docker", "compose"]
config = json.loads(
    subprocess.check_output(
        compose + ["--profile", "apps", "config", "--format", "json"]
    )
)
admin = config["services"]["db"]["environment"]
application = config["services"]["backend"]["environment"]
name = admin["POSTGRES_DB"]
mode = application["FORMA_ENV"]
if name != application["FORMA_DB_NAME"] or application["FORMA_DB_USER"] != "forma_app":
    raise SystemExit("Unexpected PostgreSQL configuration")
if mode == "test":
    migration_password = "migration-test-only"
else:
    key = (
        "FORMA_PROD_MIGRATOR_PASSWORD"
        if mode == "production"
        else "FORMA_MIGRATOR_PASSWORD"
    )
    if mode == "production":
        migration_password = os.environ[key]
    else:
        with open(".env", encoding="utf-8") as source:
            local = dict(
                line.strip().split("=", 1)
                for line in source
                if line.startswith(key + "=")
            )
        migration_password = os.environ.get(key) or local[key]
app_password = application["FORMA_DB_PASSWORD"]
if (
    not migration_password
    or len({migration_password, app_password, admin["POSTGRES_PASSWORD"]}) != 3
):
    raise SystemExit("Require distinct credentials")
if action == "provision":
    # Pass values on stdin, never as arguments or in the resulting image.
    def literal(value):
        if any(c in value for c in "\r\n\0"):
            raise ValueError("Invalid credential")
        return "'" + value.replace("'", "''") + "'"

    script = """
BEGIN;
SET LOCAL standard_conforming_strings = on;
SET LOCAL log_statement = 'none';
SET LOCAL log_min_error_statement = 'panic';
SET LOCAL password_encryption = 'scram-sha-256';
SELECT current_database() AS dbname \\gset
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='forma_migrator') THEN
    CREATE ROLE forma_migrator LOGIN;
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname='forma_app') THEN
    CREATE ROLE forma_app LOGIN;
  END IF;
  IF EXISTS (SELECT FROM pg_auth_members WHERE member IN ('forma_app'::regrole, 'forma_migrator'::regrole)) THEN
    RAISE EXCEPTION 'Unexpected membership';
  END IF;
END $$;
"""
    for role, password in (
        ("forma_app", app_password),
        ("forma_migrator", migration_password),
    ):
        script += (
            f"ALTER ROLE {role} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE "
            f"NOREPLICATION NOBYPASSRLS PASSWORD {literal(password)};\n"
        )
    script += """
REVOKE ALL ON DATABASE :"dbname" FROM PUBLIC;
GRANT CONNECT ON DATABASE :"dbname" TO forma_app, forma_migrator;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE EXTENSION IF NOT EXISTS pg_trgm WITH SCHEMA public;
CREATE SCHEMA IF NOT EXISTS forma AUTHORIZATION forma_migrator;
REVOKE ALL ON SCHEMA forma FROM PUBLIC, forma_app;
GRANT USAGE ON SCHEMA forma TO forma_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA forma TO forma_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA forma TO forma_app;
ALTER DEFAULT PRIVILEGES FOR ROLE forma_migrator IN SCHEMA forma
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO forma_app;
ALTER DEFAULT PRIVILEGES FOR ROLE forma_migrator IN SCHEMA forma
    GRANT USAGE, SELECT ON SEQUENCES TO forma_app;
DO $$
BEGIN
 IF to_regclass('forma.django_migrations') IS NOT NULL THEN
   REVOKE INSERT, UPDATE, DELETE ON forma.django_migrations FROM forma_app;
 END IF;
END $$;
COMMIT;
"""
    result = subprocess.run(
        compose
        + [
            "exec",
            "-T",
            "db",
            "psql",
            "-Xq",
            "-v",
            "ON_ERROR_STOP=1",
            "-U",
            admin["POSTGRES_USER"],
            "-d",
            name,
        ],
        input=script,
        text=True,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise SystemExit(
            "Provision failed. Check administrator, ownership and role memberships."
        )
    print("PostgreSQL provisioned", config["name"])
elif action == "migrate":
    extra = sys.argv[2:]
    if extra and (
        mode != "test"
        or not config["name"].startswith("forma-ci-")
        or extra != ["accounts", "zero"]
    ):
        raise SystemExit("Rollback restricted to disposable test projects")
    subprocess.run(
        compose
        + [
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "-e",
            "FORMA_DB_USER=forma_migrator",
            "backend",
            "python",
            "-c",
            "import os,sys; os.environ['FORMA_DB_PASSWORD']=sys.stdin.readline().strip(); os.execvp('python', ['python','manage.py','migrate',*sys.argv[1:]])",
            "--noinput",
            *extra,
        ],
        input=migration_password + "\n",
        text=True,
        check=True,
    )
    subprocess.run(
        compose + ["exec", "-T", "db", "psql", "-Xq", "-v", "ON_ERROR_STOP=1",
                   "-U", admin["POSTGRES_USER"], "-d", name, "-c",
                   "REVOKE INSERT, UPDATE, DELETE ON forma.django_migrations FROM forma_app"],
        check=True,
    )
else:
    raise SystemExit("Use provision or migrate")
