# Installation guide

## Before installation

1. Install Python 3.11 or newer.
2. Put the repository in its final location. The MCP client configuration contains absolute paths.
3. Install Ollama from <https://ollama.com/download> if you want to use the local console research agent. The MCP server can be installed without Ollama.

## Install by operating system

### Windows

Double-click `install.bat`, or run `./install.ps1` in PowerShell. The installer uses the Python Launcher (`py -3`) when available.

### Linux

Run `chmod +x install.sh && ./install.sh`. The Tor Browser and geckodriver downloads are placed in `components/`. On systems missing shared graphical libraries, install the packages required by the Tor Browser runtime for your distribution.

### macOS

Run `chmod +x install.sh && ./install.sh`. If Ollama is not installed, the installer can open its official DMG so you can move Ollama.app to Applications and start it.

## Installer prompts

- DuckDuckGo region: chooses search locale.
- Ollama: the installer checks the API at `http://127.0.0.1:11434`, attempts to start `ollama serve` when the CLI exists, and displays available models.
- Model selection: choose an installed model or enter another model tag to download it. If Ollama is unavailable, the rest of the MCP installation can still complete; install/start Ollama and rerun the installer to configure the bridge.

## First launch

Start the console agent with `Start Research Agent` (generated for your OS) or the `run-agent` wrapper. The first Tor startup may take several minutes while the circuit is established and the browser is initialized.

## MCP client setup

Copy the JSON printed at the end of installation into your MCP client's configuration. Restart the MCP client after changing the config or switching the MCP server mode.
