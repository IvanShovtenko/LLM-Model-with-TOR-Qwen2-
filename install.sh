#!/usr/bin/env bash
set -euo pipefail

REPOSITORY='IvanShovtenko/LLM-Model-with-TOR-Qwen2-'
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
SOURCE_ROOT=''
if [[ -n "$SCRIPT_PATH" && -f "$SCRIPT_PATH" ]]; then
  CANDIDATE_ROOT="$(cd -- "$(dirname -- "$SCRIPT_PATH")" && pwd)"
  if [[ -f "$CANDIDATE_ROOT/installer.py" ]]; then
    SOURCE_ROOT="$CANDIDATE_ROOT"
  fi
fi

if [[ -z "$SOURCE_ROOT" ]]; then
  echo 'Tor-Browser-MCP bootstrap installer'
  if [[ "$(uname -s)" == 'Darwin' ]]; then
    DEFAULT_ROOT="$HOME/Library/Application Support/Tor-Browser-MCP"
  else
    DEFAULT_ROOT="${XDG_DATA_HOME:-$HOME/.local/share}/tor-browser-mcp"
  fi
  APP_ROOT="${TOR_MCP_INSTALL_DIR:-$DEFAULT_ROOT}"
  mkdir -p "$APP_ROOT"
  TEMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/tor-mcp-install.XXXXXX")"
  trap 'rm -rf "$TEMP_ROOT"' EXIT
  ARCHIVE="$TEMP_ROOT/source.tar.gz"
  EXTRACT_ROOT="$TEMP_ROOT/source"
  mkdir -p "$EXTRACT_ROOT"

  ARCHIVE_URL=''
  RELEASE_JSON="$(curl -fsSL --retry 2 -H 'Accept: application/vnd.github+json' \
    -H 'User-Agent: Tor-Browser-MCP-installer' "https://api.github.com/repos/$REPOSITORY/releases/latest" 2>/dev/null || true)"
  if [[ -n "$RELEASE_JSON" ]]; then
    ARCHIVE_URL="$(printf '%s' "$RELEASE_JSON" | sed -n 's/.*"tarball_url"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)"
  fi
  if [[ -z "$ARCHIVE_URL" ]]; then
    ARCHIVE_URL="https://api.github.com/repos/$REPOSITORY/tarball/main"
  fi

  echo 'Downloading project source from GitHub...'
  curl -fL --retry 3 --retry-delay 2 "$ARCHIVE_URL" -o "$ARCHIVE"
  tar -xzf "$ARCHIVE" -C "$EXTRACT_ROOT" --strip-components=1
  cp -R "$EXTRACT_ROOT/." "$APP_ROOT/"
  SOURCE_ROOT="$APP_ROOT"
else
  SOURCE_ROOT="$SOURCE_ROOT"
  APP_ROOT="$SOURCE_ROOT"
fi

# uv bootstraps its own managed Python 3.12, so users do not need a system
# Python installation. The app itself uses an isolated .venv in APP_ROOT.
if ! command -v uv >/dev/null 2>&1; then
  echo 'Installing uv (Python environment manager)...'
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
fi
UV_BIN="$(command -v uv || true)"
if [[ -z "$UV_BIN" ]]; then
  for candidate in "$HOME/.local/bin/uv" "$HOME/.cargo/bin/uv"; do
    if [[ -x "$candidate" ]]; then UV_BIN="$candidate"; break; fi
  done
fi
if [[ -z "$UV_BIN" ]]; then
  echo 'uv could not be found after installation. See https://docs.astral.sh/uv/.' >&2
  exit 1
fi

"$UV_BIN" python install 3.12
cd "$SOURCE_ROOT"
"$UV_BIN" run --python 3.12 --no-project "$SOURCE_ROOT/installer.py"
