#!/bin/sh
set -eu
dsn=${FORMA_WEB_SENTRY_DSN:-}
if [ -n "$dsn" ]; then
  case "$dsn" in *[!a-zA-Z0-9./:@-]*) exit 1;; esac
  printf '%s\n' "$dsn" | grep -Eq '^https://[a-zA-Z0-9]+@o[0-9]+\.ingest\.(us\.|de\.)?sentry\.io/[0-9]+$' || exit 1
fi
printf '%s' "$dsn" >/tmp/telemetry.txt
exec nginx "$@"
