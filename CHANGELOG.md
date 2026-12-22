# Changelog

## 0.3.0 — One-command cross-platform release

- Added Windows PowerShell and Linux/macOS bootstrap installers that fetch the latest GitHub Release (or `main` before the first Release).
- Added `uv` bootstrap and a managed Python 3.12 runtime, removing the requirement for a pre-installed system Python.
- Added automatic download, SHA-256 verification and Ollama import of the recommended Qwen2.5-Coder-3B GGUF model from Hugging Face.
- Kept alternative model selection: existing Ollama models can be selected and other Ollama Library tags can be pulled.
- Added a small Ollama chat API smoke test before saving the model selection.
- Added the global `tor-mcp` command and `--doctor`, `--repair`, `--update`, `--version` and `--uninstall` maintenance actions.
- Added source-preserving update and uninstall behavior for Git checkouts.
- Added release documentation and a GitHub Actions workflow that validates and packages tagged releases.
- Updated Russian and English installation guides for Windows, Linux and macOS.

## 0.2.1 — Search quality update

- Added pre-fetch filtering for repetitive, promotional and keyword-stuffed Ahmia results.
- Added relevance checks so onion results matching only generic terms such as `tor` or `onion` are rejected when the query contains more specific terms.
- Added a second search-query attempt when the first query returns only low-quality results.
- Added a page-content quality check to skip pages dominated by repeated keywords.
- Kept substantial, non-repetitive search snippets as a fallback when an onion page cannot be opened.
- Tightened answer instructions: factual claims must be supported by retrieved fragments, with uncertainty stated explicitly.
- Added offline unit tests for the search-quality filters.

## 0.2.0

- Initial cross-platform installer and portable project layout.
