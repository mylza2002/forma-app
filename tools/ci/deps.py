"""Fail on audit errors, high severity and unreviewed moderate findings."""
import json
import os
import subprocess
import sys

blocked = False
for cwd in ("frontend","tools/api"):
    result = subprocess.run(["npm.cmd" if os.name=="nt" else "npm","audit","--json","--package-lock-only"],cwd=cwd,capture_output=True)
    report = json.loads(result.stdout)
    entries = report["vulnerabilities"]
    if result.returncode not in (0,1) or (result.returncode and not entries):
        sys.exit("npm audit failed")
    for package, detail in entries.items():
        severity=detail["severity"]
        ids=[via["url"].split("/")[-1] for via in detail["via"] if isinstance(via,dict)]
        print(cwd,package,severity,ids)
        reviewed=(cwd=="frontend" and package in {"vite-plugin-pwa","workbox-build","glob","minimatch"}
                  and set(ids)<={"GHSA-3g3m-2fjr-6pw4","GHSA-g3hv-75wg-m249","GHSA-c859-jr93-m5j4"})
        if severity in ("critical","high") or (severity=="moderate" and not reviewed):
            blocked=True
    subprocess.run(["npm.cmd" if os.name=="nt" else "npm","audit","--omit=dev","--package-lock-only"],cwd=cwd,check=True)
if blocked:
    sys.exit("Unresolved npm risks")
