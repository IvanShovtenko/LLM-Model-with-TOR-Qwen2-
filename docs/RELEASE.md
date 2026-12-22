# Publishing a GitHub Release

This repository uses semantic version tags (`vMAJOR.MINOR.PATCH`). The release workflow validates the source and attaches a clean source ZIP; runtime downloads such as Tor Browser, geckodriver and the model are fetched separately by the installer.

## First release

1. Commit and push the contents of this repository to `IvanShovtenko/LLM-Model-with-TOR-Qwen2-` on the `main` branch.
2. Confirm that GitHub Actions' **Validate source** workflow passes.
3. Update `VERSION` and `CHANGELOG.md` for the intended version.
4. Create and push a tag, for example:

   ```bash
   git add .
   git commit -m "Prepare Tor-Browser-MCP 0.3.0 release"
   git push origin main
   git tag v0.3.0
   git push origin v0.3.0
   ```

5. GitHub Actions runs `.github/workflows/release.yml`, creates the GitHub Release and attaches the clean source ZIP plus its `.sha256` checksum file.
6. Verify that the release is public and both assets can be downloaded.

The bootstrap scripts prefer the latest published Release. If no Release exists yet, they download the `main` branch source archive.

## Release checklist

- [ ] `VERSION` matches the tag without the leading `v`.
- [ ] `CHANGELOG.md` contains the release notes.
- [ ] Tests pass locally and in GitHub Actions.
- [ ] No `.venv/`, `components/`, `tor_data/`, `config.toml`, `.downloads/`, `.gguf`, local model data, credentials or personal config files are tracked.
- [ ] `model-catalog.json` URL and SHA-256 match the upstream model asset.
- [ ] `install.ps1` and `install.sh` contain the correct public GitHub repository path.
- [ ] A real installation smoke test has been done on each supported OS before calling the release stable.

## Important

Do not upload the 2.2 GB GGUF model to GitHub Releases. GitHub limits each individual Release asset to less than 2 GiB. The model remains on Hugging Face and is verified by SHA-256 when downloaded. See [GitHub's Release documentation](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).
