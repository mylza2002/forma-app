"""Offline Grype scan of FORMA images only. Update the Grype DB separately."""
import collections
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

grype = os.environ.get("GRYPE_BIN", "grype")
env = dict(os.environ, GRYPE_DB_AUTO_UPDATE="false", GRYPE_CHECK_FOR_APP_UPDATE="false")
subprocess.run([grype, "db", "status"], check=True, env=env)
images = ["db","redis","mailpit","forma-runtime:f0f","forma-python:foundation","forma-frontend:foundation","forma-build:foundation","forma-proxy:foundation"]
blocked = False
for name in [x for x in sys.argv[1:] if x != "--gate"] or images:
    if name not in images:
        raise ValueError("Only FORMA images allowed")
    ref = name
    if ":" not in name:
        container = subprocess.check_output(["docker","compose","-p","forma","ps","-q",name],text=True).strip()
        ref = subprocess.check_output(["docker","inspect","--format","{{.Config.Image}}",container],text=True).strip()
        running = subprocess.check_output(["docker","inspect","--format","{{.Image}}",container],text=True).strip()
    digest = subprocess.check_output(["docker","image","inspect","--format","{{.Id}}",ref],text=True).strip()
    if ":" not in name and running != digest:
        raise RuntimeError("Running image differs from built image: "+name)
    print(name,digest,flush=True)
    with tempfile.TemporaryDirectory(prefix="forma-scan-") as folder:
        archive=Path(folder)/"image.tar"
        subprocess.run(["docker","image","save","-o",str(archive),digest],check=True)
        data=subprocess.check_output([grype,"docker-archive:image.tar","-o","json"],cwd=folder,env=env)
        matches=json.loads(data)["matches"]
    details = set()
    for match in matches:
        vuln, pkg = match["vulnerability"], match["artifact"]
        if vuln["severity"] in ("Critical","High") and vuln["fix"]["state"]=="fixed":
            details.add((pkg["name"],pkg["version"],tuple(vuln["fix"]["versions"])))
    print("Package versions and fixes",sorted(details),flush=True)
    print(dict(collections.Counter(m["vulnerability"]["severity"] for m in matches)),flush=True)
    for severity in ["Critical","High"]:
        issues={m["artifact"]["name"]+":"+m["vulnerability"]["id"]+":"+m["vulnerability"]["fix"]["state"] for m in matches if m["vulnerability"]["severity"]==severity}
        if issues:
            blocked = True
        available = sorted(item for item in issues if item.endswith(":fixed"))
        print(severity,len(issues),"with fix",len(available),*(available[:5] or sorted(issues)[:3]),flush=True)

if blocked and "--gate" in sys.argv:
    sys.exit("Critical/high findings require remediation or explicit authorization")
