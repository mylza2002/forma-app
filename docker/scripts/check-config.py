"""Inspect rendered models in memory without printing credentials."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def require(ok, label):
    if not ok:
        raise SystemExit("Invalid Compose setting: " + label)


for mode in ("development", "test", "prod"):
    dev = mode == "development"
    project = "forma" if dev else "forma-" + mode
    args = ["docker", "compose", "-p", project]
    env = dict(os.environ, FORMA_PROD_DB_NAME="validation", FORMA_PROD_SECRET_KEY="validation", FORMA_PROD_HOSTS="example.invalid",
               FORMA_PROD_DB_PASSWORD="validation-only", FORMA_PROD_ADMIN_PASSWORD="synthetic-only", FORMA_PROD_HSTS_POLICY="host")
    if not dev:
        args += ["-f", "docker-compose.yml", "-f", f"docker-compose.{mode}.yml"]
    args += ["config"]
    subprocess.run(args + ["--quiet"], cwd=ROOT, env=env, check=True)
    config = json.loads(subprocess.check_output(args + ["--format", "json"], cwd=ROOT, env=env))
    services = config["services"]
    networks = dict(db={"data"}, redis={"data"}, frontend={"app"}, beat={"app", "data"})
    networks["backend"] = networks["worker"] = {"app", "data", "mail"} if dev else {"app", "data"}
    if dev:
        networks["mailpit"] = {"mail"}
    require(config["name"] == project and services.keys() == networks.keys(), project)
    require(config["networks"]["data"]["internal"], "data")
    for field in ("networks", "volumes"):
        for key, resource in config[field].items():
            require(resource["name"] == project + "_" + key and not resource.get("external"), key)
    for name, service in services.items():
        require(set(service["networks"]) == networks[name], name + " networks")
        ports = service.get("ports", [])
        target = {"frontend": 5173, "mailpit": 8025}.get(name) if dev else None
        require(len(ports) == int(bool(target)), name + " ports")
        for port in ports:
            require(port["host_ip"] == "127.0.0.1" and port["target"] == target, name)
        mounts = service.get("volumes", [])
        expected = {"db": "postgres_data", "redis": "redis_data", "beat": "beat_data"}
        require([v["source"] for v in mounts] == ([expected[name]] if name in expected else []), name)
        require(all(v["type"] == "volume" for v in mounts), name)
        values = service.get("environment", {})
        if name in ("backend", "worker", "beat"):
            require(service["image"] == project + "-python:foundation", name)
            require(values["FORMA_ENV"] == ("production" if mode == "prod" else mode), name)
            require(int(values["FORMA_PROBE_SECONDS"]) >= 0, "invalid probe interval")
            require(service["build"]["target"] == {"development":"development","prod":"runtime","test":"test"}[mode], "Python target")
            for key in ("USER", "PASSWORD", "NAME"):
                pg = "POSTGRES_" + ("DB" if key == "NAME" else key)
                separate = key in ("USER", "PASSWORD")
                require((values["FORMA_DB_" + key] != services["db"]["environment"][pg]) == separate, key)
            deps = service["depends_on"]
            mail = dev and name != "beat"
            require(set(deps) == ({"db", "redis", "mailpit"} if mail else {"db", "redis"}), name)
            require(all(d["condition"] == "service_healthy" for d in deps.values()), name)
            require(("EMAIL_HOST" in values) == mail, name)
        command = str(service.get("command", []))
        require("migrate" not in command and "seed" not in command, name)
        print(project, name, sorted(service["networks"]), [p["published"] for p in ports])
    for name in ("backend", "beat", "worker", "frontend"):
        require("ALL" in services[name]["cap_drop"], name + " capabilities")
        if name != "frontend" or mode == "prod":
            require(services[name]["read_only"] and services[name]["tmpfs"], name + " filesystem")
    target = {"development": "development", "test": "build", "prod": "production"}[mode]
    require(services["frontend"]["build"]["target"] == target, target)
    require(services["beat"]["deploy"]["replicas"] == 1, "beat")
    print(project, "OK")
