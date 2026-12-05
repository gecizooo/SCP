#!/usr/bin/env bash
# SCP Entitásarchívum – admin felület indítása
set -euo pipefail
cd "$(dirname "$0")"

if [ -x .venv/bin/python ]; then
  exec .venv/bin/python admin.py "$@"
fi

exec python3 admin.py "$@"
