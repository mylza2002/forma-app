"""Append only missing local secrets. Never replace F0b cluster credentials."""

import secrets
from pathlib import Path

path = Path(__file__).resolve().parents[2] / ".env"
text = path.read_text(encoding="utf-8")
with path.open("a", encoding="utf-8", newline="\n") as output:
    for key in ("FORMA_APP_PASSWORD", "FORMA_MIGRATOR_PASSWORD", "DJANGO_SECRET_KEY"):
        if not any(line.startswith(key + "=") for line in text.splitlines()):
            output.write(f"\n{key}={secrets.token_hex(40)}\n")
