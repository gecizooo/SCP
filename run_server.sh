#!/usr/bin/env bash
# SCP Entitásarchívum – FastAPI szerver indítása
set -euo pipefail
cd "$(dirname "$0")"

if [ -x .venv/bin/python ]; then
  PYTHON=".venv/bin/python"
else
  PYTHON="python3"
fi

exec "$PYTHON" -m uvicorn app:app \
  --host "${HOST:-0.0.0.0}" \
  --port "${PORT:-9000}" \
  "$@"
