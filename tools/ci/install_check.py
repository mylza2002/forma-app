"""Time a new isolated development project, including explicit migrations and seed."""
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return str(sock.getsockname()[1])


def run(*args, capture=False, data=None):
    result = subprocess.run(args, cwd=root, env=env, text=True, input=data,
                            stdout=subprocess.PIPE if capture else None, check=True)
    return result.stdout.strip() if capture else None


def dc(*args, **kwargs):
    return run("docker", "compose", "-p", project, *args, **kwargs)


def sql(statement):
    return dc("exec", "-T", "db", "psql", "-XAtq", "-v", "ON_ERROR_STOP=1",
              "-U", "forma_local", "-d", "forma_dev", data=statement, capture=True)


start = time.monotonic()
project = "forma-install-" + secrets.token_hex(8)
env = {k:v for k,v in os.environ.items() if not k.startswith(("COMPOSE_", "FORMA_", "DJANGO_", "SENTRY_"))}
env.update(COMPOSE_PROJECT_NAME=project, FORMA_FRONTEND_PORT=free_port(), FORMA_MAILPIT_PORT=free_port())
if env["FORMA_FRONTEND_PORT"] == env["FORMA_MAILPIT_PORT"]:
    raise RuntimeError("Port collision")
print("Disposable project", project, flush=True)
with tempfile.TemporaryDirectory(prefix=project) as tmp:
    root = Path(tmp)
    for item in subprocess.check_output(["git","ls-files","-z"]).decode().split("\0"):
        if item and not item.startswith(("docs/",".github/")):
            path = Path(item)
            if path.is_symlink() or path.name == ".env":
                raise RuntimeError("Unexpected file")
            (root/item).parent.mkdir(parents=True,exist_ok=True)
            (root/item).write_bytes(path.read_bytes())
    for kind in ("volume","network"):
        if run("docker",kind,"ls","-q","--filter","name="+project,capture=True):
            raise RuntimeError("Existing resources")
    run("pwsh" if os.name!="nt" else "powershell.exe","-NoProfile","-File","docker/scripts/init-local.ps1")
    run(sys.executable,"docker/scripts/credentials.py")
    model = json.loads(dc("config","--format","json",capture=True))
    if model["name"]!=project or not all(item["name"].startswith(project+"_") for section in ("volumes","networks") for item in model[section].values()):
        raise RuntimeError("Unsafe cleanup target")
    try:
        dc("build","-q","db","redis","mailpit")
        dc("up","-d","--wait","db","redis","mailpit")
        dc("build","-q","backend","frontend")
        for action in ("provision","migrate"):
            run(sys.executable,"docker/scripts/database.py",action)
        dc("up","-d","--wait","--wait-timeout","180")
        for _ in range(2):
            dc("exec","-T","backend","python","manage.py","seed_demo")
        url="http://127.0.0.1:"+env["FORMA_FRONTEND_PORT"]
        if urlopen(url,timeout=10).status!=200 or json.load(urlopen(url+"/api/v1/health/ready/",timeout=10))!={"status":"ok"}:
            raise RuntimeError("Not ready")
        if len(dc("ps","--services","--status","running",capture=True).splitlines())!=7:
            raise RuntimeError("Incomplete installation")
        elapsed=time.monotonic()-start
        print("Installation seconds",round(elapsed,2),flush=True)
        marker=secrets.token_hex(8)
        sql("CREATE TABLE public.install_probe (value text); INSERT INTO public.install_probe VALUES ('"+marker+"');")
        old=dc("ps","-q","db",capture=True)
        dc("up","-d","--force-recreate","--no-deps","--wait","db")
        if old==dc("ps","-q","db",capture=True) or sql("SELECT value FROM public.install_probe;")!=marker:
            raise RuntimeError("Persistence failed")
        print("Recreation and persistence OK",flush=True)
        if elapsed>=900:
            raise RuntimeError("Installation exceeded target")
    finally:
        dc("down","--volumes")
