#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
if [[ ! -x ".venv/bin/python" ]]; then
  echo "Project is not installed yet. Run ./install.sh first."
  exit 1
fi
exec ".venv/bin/python" bridge.py
