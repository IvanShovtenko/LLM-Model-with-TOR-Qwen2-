# Tor-Browser-MCP — Local Research Agent

A local research agent that searches `.onion` sources by default, can search the regular web through Tor, reads selected pages through an isolated Tor Browser instance, filters page text for relevance, and answers in the language of the question. The project also exposes browser/search operations as an MCP server.

> **Safety and privacy:** Tor does not guarantee anonymity. Do not enter passwords, personal information, or secrets into untrusted websites. Search results and page content are untrusted input; verify important claims independently.

## One-command installation

The installer bootstraps `uv` and a managed Python 3.12 runtime, downloads the current project source, creates an isolated virtual environment, installs Python dependencies, downloads Tor Browser and the matching geckodriver for the current OS, configures Ollama/model settings, and registers the `tor-mcp` command for the current user.

### Windows 10/11 — PowerShell

```powershell
irm https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.ps1 | iex
```

### Linux — bash

```bash
curl -fsSL https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.sh | bash
```

### macOS — Terminal

```bash
curl -fsSL https://raw.githubusercontent.com/IvanShovtenko/LLM-Model-with-TOR-Qwen2-/main/install.sh | bash
```

The bootstrap uses the latest GitHub Release when one exists. Before the first Release, it uses the repository's `main` branch. For users who prefer to inspect the script before running it, open `install.ps1` or `install.sh` in the repository first and then run the downloaded copy locally.

The installer works in the current user's account. Installing Ollama on Linux may request `sudo` because the official Linux installation process may install system components. Ollama installation is offered separately and is not performed without user confirmation.

## After installation

Open a new terminal if needed so the updated user `PATH` is loaded, then run:

```text
tor-mcp
```

The first run may take several minutes while Tor Browser starts and establishes a circuit.

### CLI maintenance commands

| Command | Action |
|---|---|
| `tor-mcp` | Start the interactive research agent. |
| `tor-mcp --doctor` | Check the local installation and configured model. |
| `tor-mcp --repair` | Re-check dependencies, browser files, Ollama and configuration. |
| `tor-mcp --update` | Update source from the latest Release (or `main` before the first Release), then repair the installation. |
| `tor-mcp --version` | Print the installed version. |
| `tor-mcp --uninstall` | Remove Tor-Browser-MCP. Ollama and its shared model store are preserved. |

For a Git checkout, `tor-mcp --update` uses `git pull --ff-only` and refuses to overwrite uncommitted changes. For a one-command installation, it downloads the latest public GitHub source archive and preserves local configuration, model cache, Tor Browser, geckodriver and the virtual environment.

## Model setup

Ollama is used for chat completion. The agent itself calls the MCP browser/search tools directly, so the selected model does **not** need native tool-calling support; it must respond correctly through Ollama's `/api/chat` endpoint.

On a fresh installation, the recommended default is:

- **Qwen2.5-Coder-3B-Instruct-abliterated Q5_K_M**
- GGUF source: [bartowski/Qwen2.5-Coder-3B-Instruct-abliterated-GGUF](https://huggingface.co/bartowski/Qwen2.5-Coder-3B-Instruct-abliterated-GGUF)
- Ollama tag created by the installer: `tor-mcp-qwen2.5-coder:3b-q5`
- The installer verifies the downloaded file with SHA-256 before importing it into Ollama.

The installer downloads the model from Hugging Face, creates a temporary `Modelfile`, runs `ollama create`, verifies that Ollama registered the model, and removes the temporary GGUF copy to avoid keeping two copies of the weights. Ollama retains its own model data in its normal model store.

You can instead keep a model already installed in Ollama, select another installed model, or enter a model tag from the Ollama library (for example `qwen2.5-coder:3b`). The installer performs a JSON query-planning smoke test before saving the selected model.

The model repository declares the `qwen-research` license. Review the upstream model card and applicable license terms before using or redistributing model weights. This project downloads the model from its upstream host; it does not redistribute the weights.

## Requirements and platform notes

- Windows 10/11 x64, supported Linux x86_64/ARM64, or macOS x86_64/Apple Silicon.
- Internet access for the source, Python runtime, Python packages, Tor Browser, geckodriver, Ollama and model downloads.
- Several gigabytes of free disk space for Tor Browser, the Python environment and the local model. The recommended GGUF file is about 2.2 GB; Ollama also stores its imported model.
- Ollama for the console research agent. The MCP server can still be launched independently by an MCP client.

`uv` is installed using its official standalone installer and installs a managed Python 3.12 runtime, so a separate system Python installation is not required. See the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/) and [Python management guide](https://docs.astral.sh/uv/guides/install-python/).

Tor Browser and geckodriver are downloaded at install time from official Tor Project and Mozilla endpoints. They are intentionally not bundled in the source repository.

### Linux runtime dependencies

Some minimal Linux distributions may need additional system libraries for Firefox/Tor Browser and display integration. The installer does not silently install distribution packages. If Tor Browser fails to start, see [Troubleshooting](docs/TROUBLESHOOTING.md).

## Agent commands

| Input | Action |
|---|---|
| `a question` | Search `.onion` sources by default. |
| `/web a question` | Search the regular web through Tor. |
| `/onion a question` | Search `.onion` sources explicitly. |
| `https://...` or a `.onion` URL | Read the supplied page directly. |
| `help` or `/help` | Show available commands. |
| `exit` | Quit. |

## Use as an MCP server

The installer prints an MCP JSON snippet with the absolute path to the project's virtual-environment Python and `server.py`. Add that object to your MCP client's `mcpServers` section.

Example shape (the installer prints the actual local paths):

```json
{
  "mcpServers": {
    "tor-browser-mcp": {
      "command": "/absolute/path/to/Tor-Browser-MCP/.venv/bin/python",
      "args": ["/absolute/path/to/Tor-Browser-MCP/server.py"]
    }
  }
}
```

The repository installer configures `[server].mode = "browser"`. The server exposes search and page-reading operations plus the `browser_*` operations used by the local agent.

## Configuration

The installer creates a machine-specific `config.toml`. `config.example.toml` documents the settings. Common environment overrides include:

- `TOR_MCP_OLLAMA_HOST`
- `TOR_MCP_MODEL`
- `TOR_MCP_EMBED_MODEL`
- `TOR_MCP_NUM_CTX`
- `TOR_MCP_NUM_PREDICT`
- `TOR_MCP_TEMPERATURE`
- `TOR_MCP_DEFAULT_MODE`
- `TOR_MCP_VERBOSE`

An embedding model is optional. Leave `embed_model` empty to use BM25 fragment ranking.

## Project layout

```text
Tor-Browser-MCP/
├── bridge.py                 # Ollama-driven interactive research agent
├── server.py                 # MCP server entry point
├── tor_tui.py                # Tor Browser daemon and browser/socket API
├── installer.py              # cross-platform Python setup
├── model_manager.py          # verified GGUF download and Ollama import
├── model-catalog.json        # recommended model source/checksum manifest
├── tor_mcp_cli.py            # tor-mcp run/repair/update/uninstall commands
├── install.ps1               # Windows bootstrap and local installer
├── install.sh                # Linux/macOS bootstrap and local installer
├── install.bat               # Windows convenience wrapper
├── requirements-*.txt        # per-platform Python dependencies
├── docs/                     # installation, troubleshooting, release guide
├── tests/                    # offline unit tests
└── .github/workflows/        # CI validation and tagged release packaging
```

## Development and tests

```bash
python -m compileall -q .
python -m unittest discover -s tests -v
bash -n install.sh run-agent.sh run-agent.command
```

GitHub Actions validates Python syntax, tests, TOML/JSON configuration, shell syntax and PowerShell parsing on Windows, Linux and macOS. These automated checks do not replace a real first-time install test on each operating system.

## GitHub Releases

See [docs/RELEASE.md](docs/RELEASE.md). Existing clones can follow [the 0.3.0 migration note](docs/MIGRATION-0.3.0.md). Release tags use the `vMAJOR.MINOR.PATCH` format. A GitHub Actions workflow runs tests and attaches a clean source ZIP. Large runtime dependencies and model weights are downloaded separately during installation.

## Repository contents and data policy

Do not commit `.venv/`, `components/`, `tor_data/`, `config.toml`, `.onion-session.json`, `.downloads/`, local GGUF/model files, personal MCP client configuration or secrets. These files are local state and are ignored by `.gitignore`.

## Credits and licensing

This repository retains and adapts code from [Tor-Browser-MCP](https://github.com/muhammedikbalyildiz/Tor-Browser-MCP); upstream MIT notices are preserved in `LICENSE` and `NOTICE.md`. Tor Browser, Mozilla geckodriver, Ollama, uv, and the Qwen-derived model are third-party projects; see their respective websites and licenses for details.
