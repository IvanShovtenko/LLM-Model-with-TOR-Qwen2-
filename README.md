# Tor Browser MCP + Local Research Agent

A local research agent that uses an Ollama model to plan searches, searches the `.onion` network by default, can search the regular web through Tor, reads selected pages through a dedicated Tor Browser instance, filters page text for relevance, and answers in the language of the question.

The project also exposes the underlying browser and search tools as an MCP server for compatible clients.

> **Important:** Tor can improve network privacy, but it does not make a user anonymous in every situation. Do not enter passwords, personal data, or other secrets into untrusted websites. Search results and page content are untrusted input; review sources independently.

## What the installer configures

The installer is written in Python and is launched by a small platform-specific wrapper. It:

1. Detects Windows, Linux, or macOS and the CPU architecture.
2. Creates a project-local Python virtual environment (`.venv`).
3. Installs the dependency set for the detected platform.
4. Downloads the current Tor Browser package and a matching platform geckodriver into `components/` if they are not already present.
5. Creates `config.toml` with local paths, browser headless mode, Tor settings, and Ollama settings.
6. Detects the local Ollama API, attempts to start the service when the CLI is available, lists installed models, and lets you select one or download another with `ollama pull`.
7. Generates launchers for the current operating system and prints an MCP configuration snippet.

Tor Browser and geckodriver are downloaded at install time from the Tor Project and Mozilla release endpoints. They are intentionally **not bundled** in this source repository.

## Requirements

- Windows 10/11, a supported Linux distribution, or macOS.
- Python 3.11 or newer.
- An internet connection for installation and Tor Browser downloads.
- Ollama for the local research-agent CLI. The MCP server itself can be installed without Ollama.

Ollama is available from [ollama.com/download](https://ollama.com/download). On Linux, see the [official Linux installation guide](https://docs.ollama.com/linux).

## Install

First extract or clone the repository into the folder where you intend to keep it. **Do this before running the installer**, because the generated MCP client configuration contains the project's absolute path.

### Windows

Double-click `install.bat`, or run in PowerShell:

```powershell
.\install.ps1
```

### Linux

```bash
chmod +x install.sh
./install.sh
```

### macOS

```bash
chmod +x install.sh
./install.sh
```

The installer requires Python 3.11+. On macOS, if Ollama is missing, the installer can open the official Ollama disk image; finish installing the app and start it before continuing.

## Run the local research agent

After installation:

- Windows: double-click `Start Research Agent.bat` or `run-agent.bat`.
- Linux: run `./Start\ Research\ Agent.sh` or `./run-agent.sh`.
- macOS: double-click `Start Research Agent.command` or `run-agent.command`.

The console agent accepts these commands:

| Input | Action |
|---|---|
| `a question` | Search `.onion` sites by default, then read and rank relevant fragments. |
| `/web a question` | Search the regular web through Tor. |
| `/onion a question` | Explicitly search `.onion` sites. |
| `https://...` or a `.onion` URL | Read the supplied page directly. |
| `help` or `/help` | Show available commands. |
| `exit` | Exit the agent. |

The Tor Browser window is configured to run headlessly. The agent still uses the dedicated Tor Browser bundle inside `components/`; it does not take over a personal Tor Browser profile.

## Select or change an Ollama model

During installation, the setup lists models already available from the local Ollama API. Choose a number to select one, or choose `n` to enter another model tag. The installer invokes `ollama pull <model>` when a new model is requested and the Ollama CLI is available.

To change the model later, edit the `[ollama]` section in the local `config.toml`:

```toml
[ollama]
host = "http://127.0.0.1:11434"
model = "your-model:latest"
embed_model = ""
num_ctx = 32768
num_predict = 1200
temperature = 0.2
```

You can also override key values with environment variables: `TOR_MCP_OLLAMA_HOST`, `TOR_MCP_MODEL`, `TOR_MCP_EMBED_MODEL`, `TOR_MCP_NUM_CTX`, `TOR_MCP_NUM_PREDICT`, `TOR_MCP_TEMPERATURE`, `TOR_MCP_DEFAULT_MODE`, and `TOR_MCP_VERBOSE`.

An embedding model is optional. Leave `embed_model` empty to use BM25 fragment ranking only.

### Using a local GGUF file

A standalone `.gguf` file is not automatically visible to Ollama. Register it first with a `Modelfile` whose `FROM` line points to the full path of the GGUF file, then run `ollama create my-local-model -f /path/to/Modelfile`. Select `my-local-model` in the installer. Keep model weights outside this repository; they are not included in the release ZIP.

For a Russian first-run walkthrough, see [`START-HERE-RU.md`](START-HERE-RU.md).

## Use as an MCP server

At the end of installation, the installer prints a JSON snippet for your MCP client's configuration. It points directly to this project's virtual-environment Python and `server.py`.

Example shape (the actual paths will be generated on your computer):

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

Add that object to the `mcpServers` section in your client configuration. The server exposes search/page-fetch tools in both modes and the additional `browser_*` tools in `browser` mode. This repository's installer sets `[server].mode = "browser"`.

## Project layout

```text
Tor-Browser-MCP/
├── bridge.py                 # Ollama-driven console research agent
├── server.py                 # MCP server entry point
├── tor_tui.py                # Persistent Tor/browser daemon and socket API
├── installer.py              # Cross-platform Python installer
├── install.sh                # Linux/macOS installer launcher
├── install.bat               # Windows installer launcher
├── install.ps1               # PowerShell installer launcher
├── run-agent.sh              # Relative Linux/macOS agent launcher
├── run-agent.bat             # Relative Windows agent launcher
├── run-agent.command         # macOS double-click launcher
├── stop_session.py           # Cross-platform session stop helper
├── config.example.toml       # Example settings; not used as machine config
├── requirements-linux.txt
├── requirements-macos.txt
├── requirements-windows.txt
├── docs/
│   ├── INSTALLATION.md
│   └── TROUBLESHOOTING.md
├── .github/workflows/
│   └── validate.yml          # Windows/Linux/macOS syntax checks
├── inspect_mcp.py            # MCP diagnostic helper
├── mcp_test.py               # MCP tool-list smoke test
├── components/               # Downloaded per OS at install time; ignored by Git
├── .venv/                    # Created at install time; ignored by Git
├── config.toml               # Generated per computer; ignored by Git
└── tor_data/                 # Runtime Tor state; ignored by Git
```

## Reinstall or update

1. Keep the project in its permanent folder.
2. Pull or extract the updated source files into that folder.
3. Run the platform installer again. It checks for an existing virtual environment, requirements, geckodriver, and Tor Browser, then fills missing pieces and rewrites the local configuration.

If changing operating systems, remove the old `components/` directory first so that the installer downloads the correct Tor Browser and geckodriver for the new OS. Never copy a Windows `components/` folder to Linux or macOS.

## Continuous integration

GitHub Actions runs syntax/configuration checks on Windows, Linux, and macOS with Python 3.11–3.13 for pushes and pull requests. These checks do not replace a real first-time install test on each operating system.

## GitHub publishing checklist

Commit the source code, shell/batch wrappers, documentation, requirements files, and license. Do **not** commit `.venv/`, `components/`, `tor_data/`, `.onion-session.json`, `config.toml`, `.downloads/`, or any local model files. Ollama model weights stay in Ollama's own model directory and are not part of this repository.

## Credits and license

This project retains and adapts code from [Tor-Browser-MCP](https://github.com/muhammedikbalyildiz/Tor-Browser-MCP). The upstream MIT license and copyright notices are preserved in `LICENSE`. The Ollama bridge and local integration in this repository are project-specific additions.

## Search quality (0.2.1)

The onion-search pipeline now rejects obvious keyword-stuffed titles, repetitive SEO pages,
and results that match only generic terms such as `tor` or `onion` when the query contains
more specific keywords. It also tries the next query phrasing when the first one returns only
low-quality results. These are heuristic filters, not a guarantee that every onion source is
trustworthy; treat anonymous onion content as unverified and check the cited pages.

Run the offline filter tests with `python -m unittest discover -s tests -v`.

