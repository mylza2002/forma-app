"""Live delivery and restart checks for disposable F0c projects only."""
import json
import os
import re
import subprocess
import time

project = os.environ["COMPOSE_PROJECT_NAME"]
if not re.fullmatch("forma-ci-[a-f0-9]{6,12}", project):
    raise SystemExit("Disposable test project required")
compose = ["docker", "compose", "-p", project]


def output(*args):
    return subprocess.check_output(compose + list(args), text=True).strip()


services = json.loads(output("config", "--format", "json"))["services"]
if services["backend"]["environment"]["FORMA_ENV"] != "test" or services["db"]["environment"]["POSTGRES_DB"] != "forma_test":
    raise SystemExit("Unexpected environment")


def django(code):
    return output("exec", "-T", "backend", "python", "manage.py", "shell", "-c",
                  "from apps.core.tasks import check_database;from django.core.cache import cache;" + code).splitlines()[-1]


def publish():
    task = django("print(check_database.delay().id)")
    if not re.fullmatch("[a-f0-9-]{36}", task):
        raise RuntimeError(task)
    print("Published", task, flush=True)
    return task


def verify(key, retry=False):
    result = django(f"""
import time
for i in range(45):
    value=cache.get('{key}')
    if value:
        print(value['id'],value['retries'])
        break
    time.sleep(1)
else:
    raise RuntimeError('No delivery')
""")
    task, attempts = result.split()
    if key not in ("probe:latest", "probe:" + task) or (retry and int(attempts) < 1):
        raise RuntimeError(result)
    print("Consumed", result, flush=True)


if len(output("ps", "-q", "beat").splitlines()) != 1:
    raise SystemExit("Unexpected Beat count")
django("cache.delete('probe:latest');print('ok')")
verify("probe:latest")
output("up", "-d", "--no-deps", "--force-recreate", "--wait", "beat")
logs = output("logs", "--no-color", "beat")
if not re.search(r"Persisted dispatch count: [1-9]", logs):
    raise RuntimeError("Beat did not recover its schedule")
print("Beat restored schedule", flush=True)
verify("probe:" + publish())
output("stop", "worker")
job = publish()
output("start", "worker")
verify("probe:" + job)
worker = output("ps", "-q", "worker")
output("restart", "redis")
output("up", "-d", "--wait", "--no-deps", "redis")
verify("probe:" + publish())
if output("ps", "-q", "worker") != worker:
    raise RuntimeError("Worker replaced")
print("Redis reconnect OK", flush=True)
output("stop", "db")
job = publish()
time.sleep(4)
output("start", "db")
verify("probe:" + job, retry=True)
output("exec", "-T", "backend", "python", "manage.py", "health", "ready")
print("Recovery OK", flush=True)
