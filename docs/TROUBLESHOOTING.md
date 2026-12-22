# Troubleshooting

## Python version error

The installer requires Python 3.11 or newer. Check with `python --version` (Windows) or `python3 --version` (Linux/macOS), then rerun the platform launcher.

## Ollama is not reachable

1. Start the Ollama desktop app or run `ollama serve` in a terminal.
2. Verify that `http://127.0.0.1:11434/api/tags` responds.
3. Run `ollama list` and make sure at least one chat model is installed.
4. Rerun the project installer to select the model, or edit `[ollama].model` in `config.toml`.

## Model not found

Run `ollama pull <model-tag>` and make sure the tag exactly matches the value in `config.toml`. Model names are not case-normalized.

## Tor Browser or geckodriver missing

Run the installer again. It checks `components/` and downloads missing platform files. If moving the project between operating systems, delete `components/` before running the installer on the new OS.

## Tor startup timeout

Make sure the network can reach the Tor Project and that no firewall or endpoint security product is blocking the bundled Tor executable. Retry after a short interval. Do not reuse a `components/` folder from another operating system.

## Existing session is reported

Run `Stop Onion Session` for your operating system or execute:

```bash
python stop_session.py
```

If the session file is stale, `stop_session.py` removes it after attempting to stop the recorded process.

## MCP client cannot start the server

Rerun the installer after moving the project, then replace the old `mcpServers.tor-browser-mcp` entry with the newly printed JSON. The `command` and `args` paths must point to the current project location.

## `uv` could not be installed or found

The bootstrap uses the official `uv` installer and then asks uv to install Python 3.12. Open a new terminal and rerun the platform bootstrap. If uv still cannot be found, install it using the [official uv instructions](https://docs.astral.sh/uv/getting-started/installation/), then run the project installer again.

## `tor-mcp` is not recognized after installation

Open a new terminal so the updated user `PATH` is loaded. On Linux/macOS, confirm `~/.local/bin` is on `PATH`; you can temporarily add it with:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

On Windows, confirm `%LOCALAPPDATA%\Programs\Tor-Browser-MCP\bin` is present in the current user's PATH, then open a new PowerShell window.

## Recommended GGUF download or checksum verification failed

The installer checks the expected byte length and SHA-256 digest before importing the GGUF. If the download is interrupted, rerun:

```text
tor-mcp --repair
```

If the checksum fails, the file is deliberately not imported. This can happen if the upstream model asset changes; do not bypass the check. Verify the model repository and update `model-catalog.json` plus `model_manager.py` only after independently confirming the new file and checksum.

## Model does not respond through Ollama

Run `ollama list` and `ollama ps`, check that the configured model tag matches `[ollama].model` in `config.toml`, and run `tor-mcp --repair`. The installer performs a basic `/api/chat` check when a model is selected. If Ollama is not reachable, start the Ollama application or run `ollama serve`.

## Update refuses because the Git working tree is dirty

For a Git checkout, `tor-mcp --update` uses `git pull --ff-only` and will not overwrite local edits. Commit or stash your work, then run `tor-mcp --update` again. For a non-Git one-command installation, the updater downloads the latest public Release archive (or `main` if there is no Release yet) and preserves local runtime data.
