#!/usr/bin/env python3
"""User-facing `tor-mcp` command: run, repair, update, inspect, uninstall."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import shlex
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

APP_VERSION = (Path(__file__).resolve().parent / "VERSION").read_text(encoding="utf-8").strip()
ROOT_DIR = Path(__file__).resolve().parent
REPOSITORY = "IvanShovtenko/LLM-Model-with-TOR-Qwen2-"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
PERSISTENT_NAMES = {
    ".venv", "components", "config.toml", "tor_data", ".downloads",
    "models", ".onion-session.json", "bin", ".git", "__pycache__",
}
GENERATED_LAUNCHERS = (
    "Start Research Agent.bat", "Start Research Agent.sh", "Start Research Agent.command",
    "Start Onion Session (Headless).bat", "Start Onion Session (Headless).sh",
    "Start Onion Session (Headless).command", "Stop Onion Session.bat",
    "Stop Onion Session.sh", "Stop Onion Session.command",
)


def venv_python() -> Path:
    if os.name == "nt":
        return ROOT_DIR / ".venv" / "Scripts" / "python.exe"
    return ROOT_DIR / ".venv" / "bin" / "python"


def run_agent() -> int:
    python = venv_python()
    if not python.is_file():
        print("Tor-Browser-MCP is not installed yet. Run the installer again or use `tor-mcp --repair`.")
        return 2
    config = ROOT_DIR / "config.toml"
    if config.is_file():
        try:
            import tomllib
            with config.open("rb") as handle:
                model = str(tomllib.load(handle).get("ollama", {}).get("model", "")).strip()
            if not model:
                print("No Ollama model is configured. Run `tor-mcp --repair` to select one.")
                return 2
        except Exception as exc:
            print(f"Could not read the configuration: {exc}")
            return 2
    return subprocess.call([str(python), str(ROOT_DIR / "bridge.py")], cwd=str(ROOT_DIR))


def run_installer() -> int:
    # Always use the interpreter that launched the CLI (normally uv-managed).
    # The installer itself recreates/repairs .venv, so it must not depend on
    # the potentially broken environment it is responsible for repairing.
    return subprocess.call(
        [str(Path(sys.executable)), str(ROOT_DIR / "installer.py")],
        cwd=str(ROOT_DIR),
    )


def _get_source_archive_url() -> str:
    request = urllib.request.Request(
        f"{GITHUB_API}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "Tor-Browser-MCP-updater"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            release = json.loads(response.read().decode("utf-8"))
        archive_url = release.get("zipball_url")
        if archive_url:
            return str(archive_url)
    except Exception:
        pass
    return f"https://api.github.com/repos/{REPOSITORY}/zipball/main"


def _copy_source_tree(source_root: Path) -> None:
    """Replace application source while leaving user data and installed tools intact."""
    for source in source_root.iterdir():
        if source.name in PERSISTENT_NAMES:
            continue
        target = ROOT_DIR / source.name
        if source.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)


def update_source() -> int:
    git_dir = ROOT_DIR / ".git"
    if git_dir.is_dir() and shutil.which("git"):
        status = subprocess.run(
            ["git", "status", "--porcelain"], cwd=str(ROOT_DIR),
            capture_output=True, text=True,
        )
        if status.returncode == 0 and status.stdout.strip():
            print("This Git checkout has uncommitted changes. Commit or stash them before updating.")
            print(status.stdout.rstrip())
            return 2
        result = subprocess.run(["git", "pull", "--ff-only"], cwd=str(ROOT_DIR))
        if result.returncode != 0:
            return result.returncode
    else:
        print("Downloading the latest published source from GitHub...")
        archive_url = _get_source_archive_url()
        with tempfile.TemporaryDirectory(prefix="tor-mcp-update-") as temp_name:
            temp_dir = Path(temp_name)
            archive_path = temp_dir / "source.zip"
            request = urllib.request.Request(
                archive_url,
                headers={"User-Agent": "Tor-Browser-MCP-updater"},
            )
            try:
                with urllib.request.urlopen(request, timeout=60) as response, archive_path.open("wb") as handle:
                    shutil.copyfileobj(response, handle)
                with zipfile.ZipFile(archive_path) as archive:
                    names = archive.namelist()
                    safe_names = [name for name in names if not name.startswith(("/", "\\")) and ".." not in Path(name).parts]
                    if len(safe_names) != len(names):
                        raise RuntimeError("The source archive contains unsafe paths.")
                    archive.extractall(temp_dir / "unpacked", members=safe_names)
                roots = [path for path in (temp_dir / "unpacked").iterdir() if path.is_dir()]
                if len(roots) != 1:
                    raise RuntimeError("Could not identify the source folder in the GitHub archive.")
                _copy_source_tree(roots[0])
            except (OSError, urllib.error.URLError, zipfile.BadZipFile, RuntimeError) as exc:
                print(f"Update failed: {exc}")
                return 1
    print("Source updated. Re-checking dependencies and installation...")
    return run_installer()


def _ollama_status() -> tuple[bool, list[str]]:
    try:
        import tomllib
        with (ROOT_DIR / "config.toml").open("rb") as handle:
            config = tomllib.load(handle)
        ollama = config.get("ollama", {})
        host = str(ollama.get("host", "http://127.0.0.1:11434")).rstrip("/")
        model = str(ollama.get("model", ""))
    except Exception:
        return False, []
    try:
        request = urllib.request.Request(host + "/api/tags", headers={"User-Agent": "Tor-Browser-MCP"})
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
        models = [str(item.get("name") or item.get("model") or "") for item in data.get("models", [])]
        return bool(model and model in models), models
    except Exception:
        return False, []


def doctor() -> int:
    print(f"Tor-Browser-MCP {APP_VERSION}")
    print(f"Install directory: {ROOT_DIR}")
    checks = [
        ("config.toml", (ROOT_DIR / "config.toml").is_file()),
        ("Python virtual environment", venv_python().is_file()),
        ("Tor Browser", (ROOT_DIR / "components" / ("TorBrowser" if os.name == "nt" else "tor-browser")).exists() or (ROOT_DIR / "components" / "Tor Browser.app").exists()),
        ("geckodriver", (ROOT_DIR / "components" / ("geckodriver.exe" if os.name == "nt" else "geckodriver")).is_file()),
    ]
    for label, ok in checks:
        print(f"  {'OK' if ok else 'MISSING'}  {label}")
    model_ok, models = _ollama_status()
    print(f"  {'OK' if model_ok else 'CHECK'}  Ollama API / configured model")
    if models:
        print("         Installed models: " + ", ".join(models))
    return 0 if all(item[1] for item in checks) and model_ok else 1


def _remove_windows_path_entry(path_to_remove: Path) -> None:
    if os.name != "nt":
        return
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE)
        try:
            try:
                current, _ = winreg.QueryValueEx(key, "Path")
            except FileNotFoundError:
                return
            kept = [item for item in current.split(";") if item and item.rstrip("\\/").casefold() != str(path_to_remove).rstrip("\\/").casefold()]
            winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, ";".join(kept))
        finally:
            winreg.CloseKey(key)
    except Exception as exc:
        print(f"Could not remove the command directory from PATH: {exc}")


def uninstall(assume_yes: bool = False) -> int:
    print("This removes Tor-Browser-MCP files and its `tor-mcp` command.")
    print("Ollama itself and models stored by Ollama will be left untouched.")
    if not assume_yes:
        answer = input("Continue? [y/N]: ").strip().lower()
        if answer not in {"y", "yes"}:
            print("Uninstall cancelled.")
            return 0

    if os.name == "nt":
        bin_dir = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "Programs" / "Tor-Browser-MCP" / "bin"
        launcher = bin_dir / "tor-mcp.cmd"
        launcher.unlink(missing_ok=True)
        _remove_windows_path_entry(bin_dir)
    else:
        launcher = Path.home() / ".local" / "bin" / "tor-mcp"
        launcher.unlink(missing_ok=True)

    if (ROOT_DIR / ".git").is_dir():
        # Never delete a user's development checkout or their tracked source.
        for name in (".venv", "components", "config.toml", "tor_data", ".downloads", "models", ".onion-session.json"):
            target = ROOT_DIR / name
            if target.is_dir():
                shutil.rmtree(target, ignore_errors=True)
            else:
                target.unlink(missing_ok=True)
        for name in GENERATED_LAUNCHERS:
            (ROOT_DIR / name).unlink(missing_ok=True)
        print("Installation data removed. Your Git source checkout was preserved.")
        return 0

    if os.name == "nt":
        # Schedule deletion after this Python process exits (Windows locks the
        # running interpreter and files loaded from its environment).
        temp_script = Path(tempfile.gettempdir()) / f"tor-mcp-uninstall-{os.getpid()}.cmd"
        escaped_root = str(ROOT_DIR).replace('"', '""')
        script = (
            "@echo off\r\n"
            ":retry\r\n"
            "timeout /t 2 /nobreak >nul\r\n"
            f'rmdir /s /q "{escaped_root}" 2>nul\r\n'
            f'if exist "{escaped_root}" goto retry\r\n'
            'del "%~f0"\r\n'
        )
        temp_script.write_text(script, encoding="ascii")
        subprocess.Popen(
            [os.environ.get("COMSPEC", "cmd.exe"), "/c", str(temp_script)],
            creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200) | getattr(subprocess, "DETACHED_PROCESS", 0x00000008),
            close_fds=True,
        )
    else:
        subprocess.Popen(["/bin/sh", "-c", f"sleep 2; rm -rf -- {shlex.quote(str(ROOT_DIR))}"], start_new_session=True, close_fds=True)
    print("Uninstall scheduled. This application directory will be removed after the command exits.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tor-mcp",
        description="Tor Browser MCP local research agent",
    )
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--repair", action="store_true", help="re-check and repair dependencies/configuration")
    actions.add_argument("--update", action="store_true", help="update source to the latest version and repair the install")
    actions.add_argument("--uninstall", action="store_true", help="remove Tor-Browser-MCP (Ollama and its models are preserved)")
    actions.add_argument("--doctor", action="store_true", help="check the local installation")
    actions.add_argument("--version", action="store_true", help="show installed version")
    parser.add_argument("-y", "--yes", action="store_true", help="confirm destructive actions")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.version:
        print(APP_VERSION)
        return 0
    if args.doctor:
        return doctor()
    if args.repair:
        return run_installer()
    if args.update:
        return update_source()
    if args.uninstall:
        return uninstall(args.yes)
    return run_agent()


if __name__ == "__main__":
    raise SystemExit(main())
