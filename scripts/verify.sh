#!/usr/bin/env sh
# Gate B — Python prototype suite (POSIX). Runs from repo root, no git pull,
# no branch lock, no pause. Stdlib-only, deterministic.
set -eu
cd "$(dirname "$0")/.."

if [ -d tests ]; then
  PY="${PYTHON:-python3.14}"
  if ! command -v "$PY" >/dev/null 2>&1; then
    if command -v python3 >/dev/null 2>&1; then PY=python3; else
      echo "Python 3.14 not found (set PYTHON or install Python >=3.14)." >&2
      exit 1
    fi
  fi
  exec "$PY" -m unittest discover -s tests -v
fi

echo "No tests/ directory found — Gate B skipped (main structural-only)."
exit 0
