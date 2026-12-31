"""Validate authorized blobs and history. Never echo paths or matching text."""
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

ORIGINALS = {
    "docs/references/FORMA · Prototipo final.html": "842271244a500dbf1d7c06dd58bdfb583f2db747",
    "docs/references/FORMA-especificacion-tecnica.md": "2111293bb524bbf596d8d3838256209108bf6859",
    "docs/references/FORMA-prototipo-pantallas-y-anotaciones.pdf": "39771f83a91c069f69c138bc2e7c4cb19a9a96e6",
}
BLOCK = re.compile(r"(^|/)(\.env(?!\.example$)|sha256sums|\.npmrc|\.netrc|id_rsa|id_ed25519|.*\.(pem|key|pfx|p12|sql|dump|sqlite3?|bak|log|zip|7z|tar|gz|pdf)$)", re.I)
SECRET = re.compile(rb"(?im)^(?:export\s+)?(?:DJANGO_SECRET_KEY|FORMA_\w*PASSWORD|SENTRY_DSN|FORMA_WEB_SENTRY_DSN)\s*=\s*[^\s#$]+")
ZERO = "0"*40


def git(*args):
    return subprocess.check_output(["git", *args])


def validate(path, oid, content, manifest_hash):
    if path in ORIGINALS:
        if oid != ORIGINALS[path]:
            raise ValueError
        return
    if (path.lower().startswith("docs/references/") or BLOCK.search(path)
            or oid in ORIGINALS.values() or any(path.lower().endswith("/"+Path(p).name.lower()) or path.lower()==Path(p).name.lower() for p in ORIGINALS)
            or hashlib.sha256(content).digest() == manifest_hash or SECRET.search(content)):
        raise ValueError
    # Detect the local manifest even after line-ending changes.
    if re.search(rb"(?m)^[a-f0-9]{64}  FORMA", content):
        raise ValueError


def inspect(revisions, manifest, index=False):
    seen = set()
    pending = []
    for rev in revisions:
        entries = git("ls-files","--stage","-z") if index else git("ls-tree","-rz",rev)
        paths = set()
        for row in entries.split(b"\0"):
            if not row:
                continue
            meta, name = row.split(b"\t",1)
            path = name.decode("utf8")
            paths.add(path)
            oid = meta.split()[1 if index else 2].decode()
            if meta.startswith((b"120000",b"160000")):
                raise ValueError
            if (path,oid) not in seen:
                pending.append((path,oid))
                seen.add((path,oid))
        if (index or rev==revisions[0]) and not ORIGINALS.keys() <= paths:
            raise ValueError

    with subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as reader:
        try:
            for path,oid in pending:
                reader.stdin.write(oid.encode()+b"\n")
                reader.stdin.flush()
                header=reader.stdout.readline().split()
                if len(header)!=3 or header[1]!=b"blob":
                    raise ValueError
                data=reader.stdout.read(int(header[2]))
                if reader.stdout.read(1)!=b"\n":
                    raise ValueError
                validate(path,oid,data,manifest)
        finally:
            reader.stdin.close()


def main():
    manifest = Path("docs/references/SHA256SUMS")
    fingerprint = hashlib.sha256(manifest.read_bytes()).digest() if manifest.exists() else None
    local = Path(git("rev-parse","--git-dir").decode().strip())/"forma-tools"/"gitleaks.exe"
    exe = str(local.resolve()) if local.exists() else shutil.which("gitleaks")

    index = "--index" in sys.argv
    tips = ["HEAD"]
    if "--push" in sys.argv:
        tips = []
        for line in sys.stdin:
            _, head, _, remote = line.split()
            if head != ZERO:
                tips.append(git("rev-parse","--verify",head+"^{commit}").decode().strip())
    for tip in tips:
        revisions = [tip] if index else git("rev-list",tip).decode().splitlines()
        inspect(revisions,fingerprint,index)
        if not exe:
            raise SystemExit("Gitleaks required")
        mode = ["--staged"] if index else ["--log-opts="+tip]
        subprocess.run([exe,"git","--redact=100","--no-banner",*mode,"."],check=True)
    print("Publication checks OK")


if __name__ == "__main__":
    try:
        main()
    except (ValueError,subprocess.CalledProcessError):
        sys.exit("Blocked by publication policy or scanner error")
