# Installation guide

## One-command bootstrap

The bootstrap scripts are hosted in the project repository and support Windows, Linux and macOS. They fetch the latest GitHub Release archive; before the first Release they use the `main` branch.

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.ps1 | iex
```

### Linux / macOS

```bash
curl -fsSL https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.sh | bash
```

The bootstrap installs `uv` using its official standalone installer, installs a managed Python 3.12 runtime, and starts `installer.py`. `uv` and managed Python are user-level tools; the project dependencies are installed into a project-local `.venv`.

For users who want to inspect a script first, browse `install.ps1` or `install.sh` in the source repository and download/run it locally. Do not execute an installer from a repository you do not trust.

## What the Python installer configures

1. Detects OS and CPU architecture.
2. Creates or reuses `.venv` and installs the platform-specific requirements.
3. Downloads Tor Browser from official Tor Project update endpoints.
4. Downloads geckodriver from official Mozilla GitHub releases.
5. Creates `config.toml` with local paths and headless browser settings.
6. Detects Ollama, offers its official installer when missing, and starts the local service when possible.
7. On a fresh setup, offers the recommended Qwen GGUF model as the default. It checks SHA-256 before importing the GGUF using `ollama create`.
8. Allows selecting an already-installed Ollama model or pulling another model tag.
9. Creates OS-specific launchers, prints MCP client JSON, and registers the global `tor-mcp` command.

## Ollama and model selection

The recommended model's GGUF is downloaded from the original Hugging Face repository. It is not stored in GitHub or the project directory after a successful Ollama import. The project verifies the file size and SHA-256 before running `ollama create`.

The agent calls MCP tools directly in Python. Therefore, a model only needs to work with Ollama's standard `/api/chat` endpoint; native tool-calling support is not required.

If Ollama is installed after the first setup, run `tor-mcp --repair` to configure the model. The model weights are stored by Ollama outside the project folder.

## Locations

| OS | Application source (one-command install) | Command shim |
|---|---|---|
| Windows | `%LOCALAPPDATA%\Programs\Tor-Browser-MCP` | `%LOCALAPPDATA%\Programs\Tor-Browser-MCP\bin\tor-mcp.cmd` |
| Linux | `$XDG_DATA_HOME/tor-browser-mcp` or `~/.local/share/tor-browser-mcp` | `~/.local/bin/tor-mcp` |
| macOS | `~/Library/Application Support/Tor-Browser-MCP` | `~/.local/bin/tor-mcp` |

The installer adds the shim folder to the current user's PATH. On Linux/macOS it adds a PATH line to common shell profiles. Open a new terminal after installation.

## Maintenance

- `tor-mcp --doctor`: check config, virtual environment, Tor Browser, geckodriver, Ollama and the configured model.
- `tor-mcp --repair`: re-run the idempotent installer.
- `tor-mcp --update`: update the source and repair the environment. Git checkouts use `git pull --ff-only`; uncommitted changes prevent the update.
- `tor-mcp --uninstall`: remove the project and command shim. Ollama and Ollama's model store are not deleted.

## Linux runtime dependencies

Tor Browser may need distribution-provided libraries on minimal systems. These are deliberately not installed silently. Consult the package requirements for your distribution if the downloaded browser cannot launch.
