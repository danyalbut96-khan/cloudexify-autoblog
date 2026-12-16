#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"
SKIP_CLOUDFLARE=0
SKIP_SETUP=0
for arg in "$@"; do
  case "$arg" in
    --skip-cloudflare) SKIP_CLOUDFLARE=1 ;;
    --skip-setup) SKIP_SETUP=1 ;;
    -h|--help) printf 'Usage: bash scripts/install-linux.sh [--skip-cloudflare] [--skip-setup]\n'; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$arg" >&2; exit 2 ;;
  esac
done
if command -v python3.13 >/dev/null 2>&1; then PYTHON=python3.13
elif command -v python3.12 >/dev/null 2>&1; then PYTHON=python3.12
elif command -v python3.11 >/dev/null 2>&1; then PYTHON=python3.11
elif command -v python3 >/dev/null 2>&1; then PYTHON=python3
else
  echo "Python 3.11+ is required. Install it with your distribution package manager." >&2
  exit 1
fi
"$PYTHON" - <<'PY'
import sys
if sys.version_info < (3, 11):
    raise SystemExit("Python 3.11+ is required; found " + sys.version.split()[0])
print("Using Python " + sys.version.split()[0])
PY
if ! "$PYTHON" -c 'import venv' >/dev/null 2>&1; then
  echo "The Python venv module is missing. Install your distribution's python venv package." >&2
  exit 1
fi
if [[ ! -x .venv/bin/python ]]; then "$PYTHON" -m venv .venv; fi
.venv/bin/python -m pip install --upgrade pip
if (( SKIP_CLOUDFLARE )); then .venv/bin/python -m pip install '.[anthropic,dashboard]'
else .venv/bin/python -m pip install '.[all]'; fi
echo "Installation completed. CLI: .venv/bin/autoblog"
if (( ! SKIP_SETUP )); then
  .venv/bin/autoblog init
  .venv/bin/autoblog validate
fi
