#!/usr/bin/env python3
"""Stop the project's persistent Tor Browser session."""

from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SESSION_FILE = ROOT / ".onion-session.json"


def main() -> int:
    if not SESSION_FILE.is_file():
        print("No active Onion session file was found.")
        return 0

    try:
        session = json.loads(SESSION_FILE.read_text(encoding="utf-8"))
        pid = int(session["pid"])
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"Could not read the session file: {exc}")
        SESSION_FILE.unlink(missing_ok=True)
        return 1

    if sys.platform == "win32":
        result = subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(f"Stopped Onion session process tree (PID {pid}).")
        else:
            print(f"The session process (PID {pid}) was not running or could not be stopped.")
            if result.stderr.strip():
                print(result.stderr.strip())
    else:
        try:
            os.kill(pid, signal.SIGTERM)
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    break
                time.sleep(0.25)
            else:
                print("Session did not exit after SIGTERM; sending SIGKILL.")
                os.kill(pid, signal.SIGKILL)
            print(f"Stopped Onion session (PID {pid}).")
        except ProcessLookupError:
            print("The recorded Onion session is already stopped.")
        except PermissionError:
            print(f"Permission denied while stopping PID {pid}.")
            return 1

    SESSION_FILE.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
