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
