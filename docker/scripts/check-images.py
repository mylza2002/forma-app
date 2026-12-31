"""Check FORMA images against private local files without exporting them."""
import hashlib
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

root = Path(__file__).resolve().parents[2]
private = [p for p in (root / "docs/references").glob("*") if p.is_file()]
private += [p for p in root.glob(".env*") if p.name != ".env.example" and p.is_file()]
sizes = {p.stat().st_size for p in private}
hashes = {hashlib.sha256(p.read_bytes()).digest() for p in private}
names = {p.name for p in private}
images = ["forma-" + component + ":foundation" for component in ("python", "frontend", "build", "proxy")]

for image in images:
    metadata = json.loads(subprocess.check_output(["docker", "image", "inspect", image]))[0]
    user = metadata["Config"]["User"].split(":")[0]
    if user in ("", "0", "root"):
        raise SystemExit("Unexpected user")
    for entry in metadata["Config"]["Env"]:
        if any(word in entry.partition("=")[0] for word in ("PASSWORD", "SECRET", "TOKEN", "DSN")):
            raise SystemExit("Unexpected environment key")
    with tempfile.TemporaryFile() as stream:
        subprocess.run(["docker", "image", "save", image], stdout=stream, check=True)
        stream.seek(0)
        with tarfile.open(fileobj=stream) as archive:
            layers = json.load(archive.extractfile("manifest.json"))[0]["Layers"]
            if len(layers) != len(metadata["RootFS"]["Layers"]):
                raise SystemExit("Layer count mismatch")
            for layer in layers:
                with tarfile.open(fileobj=archive.extractfile(layer), mode="r|*") as contents:
                    for item in contents:
                        path = PurePosixPath(item.name)
                        if path.name in names or path.name.startswith(".env") or "docs/references/" in item.name:
                            raise SystemExit("Private path in " + image)
                        if item.isfile() and item.size in sizes:
                            if hashlib.sha256(contents.extractfile(item).read()).digest() in hashes:
                                raise SystemExit("Private file in " + image)
    print(image, user, len(layers), "layers OK", metadata["Id"])
