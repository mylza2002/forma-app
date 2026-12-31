"""Reconcile F0g evidence. Inputs are local JSON reports and the original CI log."""
import csv
import json
import re
import sys
from pathlib import Path

root, log = map(Path, sys.argv[1:])
packages = {}
for row in (root / "packages.txt").read_text().splitlines():
    binary, source, version = row.split()
    packages[binary] = source, version
tracker = json.loads((root / "tracker.json").read_bytes())
def applicability(source, cve):
    if cve in {"CVE-2026-119586", "CVE-2026-74860"}:
        return "Componente específico ausente"
    if cve in {"CVE-2026-19499", "CVE-2026-111423"}:
        return "Rango upstream discrepante, pendiente de confirmar"
    if source in {"sqlite3", "perl", "gzip", "ncurses", "acl", "cryptsetup"}:
        return "Exposición auxiliar, sin ruta SQL constatada"
    if source in {"krb5", "openldap"}:
        return "Biblioteca enlazada, autenticación no configurada"
    return "Biblioteca enlazada, revisar ruta específica"


original = re.findall(r"(Critical 14|High 122) with fix 0 (.*)", log.read_text("utf8"))
if [len(line.split()) for _, line in original] != [14, 122]:
    raise ValueError("Incorrect baseline log")
for variant in ("bookworm", "trixie", "alpine", "derived"):
    grype = json.loads((root / f"{variant}.json").read_bytes())
    trivy = json.loads((root / f"{variant}-trivy.json").read_bytes())
    g = {(m["artifact"]["name"], m["vulnerability"]["id"]): m["vulnerability"]
         for m in grype["matches"]}
    t = {(m["PkgName"], m["VulnerabilityID"]): m
         for result in trivy["Results"] for m in result.get("Vulnerabilities", [])}
    for dataset, field in ((g, "severity"), (t, "Severity")):
        print(variant, field, [sum(v[field].upper() == level for v in dataset.values())
                               for level in ("CRITICAL", "HIGH")])
    if variant == "derived":
        if any(m["Target"].endswith("/gosu") for m in trivy["Results"]):
            raise RuntimeError("gosu still installed")
        if any(m["Severity"] in {"HIGH", "CRITICAL"} and m.get("FixedVersion") for m in t.values()):
            raise RuntimeError("Review newly fixable findings")
    if variant != "bookworm":
        continue
    with open("docs/F0G1.csv", "w", newline="", encoding="utf8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["imagen", "nivel CI", "binario", "version", "fuente", "CVE", "Grype CI",
                         "Grype local", "Trivy", "parche Trivy", "Debian", "parche Debian",
                         "criterio Debian", "aplicabilidad", "aviso"])
        for level, line in original:
            for pair in line.split():
                binary, cve, state = pair.split(":")
                source, version = packages[binary]
                deb = tracker.get(source, {}).get(cve, {}).get("releases", {}).get("bookworm", {})
                other = t.get((binary, cve), {})
                writer.writerow(["postgres:16.16-bookworm", level.split()[0], binary, version,
                                 source, cve, state, g.get((binary, cve), {}).get("severity", "-"),
                                 other.get("Severity", "-"), other.get("FixedVersion", "-"),
                                 deb.get("status", "-"), deb.get("fixed_version", "-"),
                                 deb.get("nodsa_reason", "-"), applicability(source, cve), "https://security-tracker.debian.org/tracker/" + cve])
