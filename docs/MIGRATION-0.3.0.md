# Migrating an existing repository to 0.3.0

The 0.3.0 source package is intended to replace the older source files in the existing Git checkout while keeping its `.git` directory and local runtime data.

1. Back up the current folder.
2. Extract the `Tor-Browser-MCP-v0.3.0-source.zip` contents into the existing repository root and allow files to be replaced. Do not delete the `.git` directory.
3. Remove these obsolete root files if they remain from the earlier project layout:
   - `Start Bridge.bat` — use `tor-mcp` or `run-agent.bat` instead.
   - `UPDATE-NOTES.txt` — release history is now kept in `CHANGELOG.md`.
4. Check that the local repository does not track runtime folders/files such as `.venv/`, `components/`, `tor_data/`, `config.toml`, `.downloads/`, `.onion-session.json`, or any `.gguf` file. `.gitignore` prevents new additions but does not automatically untrack files that were committed earlier.
5. Run tests and inspect the resulting Git diff:

   ```powershell
   python -m compileall -q .
   python -m unittest discover -s tests -v
   git status --short
   git diff --stat
   ```

6. Commit and push the update. The GitHub Actions validation workflow should pass before creating the first release tag.

The local `.venv`, `components`, `config.toml`, and Tor runtime data are deliberately preserved by the archive extraction if you unpack over the existing folder. Do not remove your working `.git` directory.
