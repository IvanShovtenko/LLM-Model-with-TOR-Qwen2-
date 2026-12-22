#!/bin/bash
set -e
cd "$(dirname "$0")"
if [[ ! -x ".venv/bin/python" ]]; then
  echo "Project is not installed yet. Run install.sh first."
  read -r -p "Press Enter to close..."
  exit 1
fi
".venv/bin/python" bridge.py
