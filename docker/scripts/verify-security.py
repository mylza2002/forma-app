"""Check running development services with synthetic canaries only."""
import json
import subprocess
import uuid
from urllib.request import urlopen


def output(*args):
    return subprocess.check_output(["docker", *args], stderr=subprocess.STDOUT, text=True)


def compose(*args):
    return output("compose", "-p", "forma", *args).strip()


for service in ("backend", "worker", "beat", "frontend"):
    cid = compose("ps", "-q", service)
    assert output("inspect", "-f", "{{.State.Health.Status}}", cid).strip() == "healthy"
    if service != "frontend":
        assert output("inspect", "-f", "{{.HostConfig.ReadonlyRootfs}}", cid).strip() == "true"
    assert "ALL" in output("inspect", "-f", "{{.HostConfig.CapDrop}}", cid)
    assert compose("exec", "-T", service, "id", "-u") != "0"
    print(service, "OK")

web = compose("port", "frontend", "5173")
assert web.startswith("127.0.0.1:")
marker = uuid.uuid4().hex
with urlopen("http://" + web + "/api/v1/health/live/?token=" + marker, timeout=10) as response:
    rid = response.headers["X-Request-ID"]
    assert uuid.UUID(rid).version == 4
    assert "no-store" in response.headers["Cache-Control"]
logs = compose("logs", "--no-log-prefix", "--since", "1m", "backend")
assert marker not in logs and any(
    json.loads(line).get("request_id") == rid for line in logs.splitlines() if line.startswith("{")
)
metrics = compose("exec","-T","backend","python","-c",
                  "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:9100/metrics',timeout=4).read().decode())")
assert "forma_http_responses_total" in metrics and marker not in metrics and rid not in metrics
compose("exec","-T","frontend","node","-e",
        "fetch('http://backend:9100/metrics').then(()=>process.exit(1)).catch(e=>process.exit(e.cause.code==='ECONNREFUSED'?0:1))")
print("Request ID, redaction and private metrics OK")
