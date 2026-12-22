#!/usr/bin/env python3
"""Download and register the recommended GGUF model with Ollama.

The model weights are fetched from the original Hugging Face repository and
are never stored in the Git repository. The SHA-256 digest is checked before
Ollama imports the file.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

MODEL_REPOSITORY = "bartowski/Qwen2.5-Coder-3B-Instruct-abliterated-GGUF"
MODEL_FILENAME = "Qwen2.5-Coder-3B-Instruct-abliterated-Q5_K_M.gguf"
MODEL_URL = (
    "https://huggingface.co/"
    f"{MODEL_REPOSITORY}/resolve/main/{MODEL_FILENAME}"
)
MODEL_SHA256 = "d30cd85c9d20d40ae5252a6da05c00d6639369ad66228495ef62be769f03c77c"
MODEL_SIZE_BYTES = 2_224_815_623
MODEL_OLLAMA_TAG = "tor-mcp-qwen2.5-coder:3b-q5"
MODEL_LICENSE = "qwen-research"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_recommended_model(destination_dir: Path, ca_bundle: str | None = None) -> Path:
    """Download the pinned model payload and verify size and SHA-256."""
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / MODEL_FILENAME
    partial = destination.with_suffix(destination.suffix + ".part")

    if destination.is_file():
        if destination.stat().st_size == MODEL_SIZE_BYTES and sha256_file(destination) == MODEL_SHA256:
            print(f"Verified model cache: {destination}")
            return destination
        destination.unlink(missing_ok=True)

    partial.unlink(missing_ok=True)
    request = urllib.request.Request(
        MODEL_URL,
        headers={"User-Agent": "Tor-Browser-MCP-installer/0.3.0"},
    )
    downloaded = 0
    digest = hashlib.sha256()
    last_reported = -1
    context = ssl.create_default_context()
    if ca_bundle:
        context.load_verify_locations(cafile=ca_bundle)

    print("\nDownloading the recommended Qwen GGUF model from Hugging Face.")
    print("The file is approximately 2.2 GB; keep this terminal open.")
    try:
        with urllib.request.urlopen(request, timeout=120, context=context) as response, partial.open("wb") as handle:
            announced_size = response.headers.get("Content-Length")
            if announced_size and int(announced_size) != MODEL_SIZE_BYTES:
                raise RuntimeError(
                    "The model server reported an unexpected file size "
                    f"({announced_size} bytes); refusing to continue."
                )
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
                digest.update(chunk)
                downloaded += len(chunk)
                percent = int(downloaded * 100 / MODEL_SIZE_BYTES)
                if percent != last_reported:
                    mib_done = downloaded / (1024 * 1024)
                    mib_total = MODEL_SIZE_BYTES / (1024 * 1024)
                    print(f"\r  {percent:3d}%  {mib_done:,.0f} / {mib_total:,.0f} MiB", end="", flush=True)
                    last_reported = percent
        print()

        if downloaded != MODEL_SIZE_BYTES:
            raise RuntimeError(
                f"Downloaded {downloaded} bytes, expected {MODEL_SIZE_BYTES}; "
                "the partial file will not be imported."
            )
        actual_hash = digest.hexdigest()
        if actual_hash.lower() != MODEL_SHA256:
            raise RuntimeError(
                "SHA-256 verification failed. The downloaded file does not "
                "match the published model checksum."
            )
        os.replace(partial, destination)
        print("SHA-256 verified successfully.")
        return destination
    except Exception as exc:
        partial.unlink(missing_ok=True)
        raise RuntimeError(f"Could not download/verify the recommended model: {exc}") from exc


def create_ollama_model(ollama_executable: str, gguf_path: Path, work_dir: Path) -> str:
    """Import a verified GGUF into Ollama using a generated Modelfile."""
    work_dir.mkdir(parents=True, exist_ok=True)
    modelfile = work_dir / "Modelfile.tor-mcp"
    model_path = gguf_path.resolve().as_posix().replace('"', '\\"')
    modelfile.write_text(
        f'FROM "{model_path}"\n'
        "PARAMETER num_ctx 32768\n"
        "PARAMETER temperature 0.2\n",
        encoding="utf-8",
    )
    print(f"\nRegistering model in Ollama as {MODEL_OLLAMA_TAG}...")
    try:
        subprocess.run(
            [ollama_executable, "create", MODEL_OLLAMA_TAG, "-f", str(modelfile)],
            cwd=str(work_dir),
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"Ollama could not import the GGUF model: {exc}") from exc
    finally:
        modelfile.unlink(missing_ok=True)

    # Ollama has imported the weights into its own model store. Remove the
    # temporary download to avoid retaining a second 2.2 GB copy.
    gguf_path.unlink(missing_ok=True)
    print("Model imported. The temporary GGUF download was removed to save disk space.")
    return MODEL_OLLAMA_TAG
