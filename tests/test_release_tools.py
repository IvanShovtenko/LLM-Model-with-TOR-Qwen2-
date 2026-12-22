import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import model_manager  # noqa: E402
import tor_mcp_cli  # noqa: E402


class ModelCatalogTests(unittest.TestCase):
    def test_catalog_matches_verified_download_constants(self):
        catalog = json.loads((ROOT / "model-catalog.json").read_text(encoding="utf-8"))
        recommended = catalog["recommended"]
        self.assertEqual(recommended["filename"], model_manager.MODEL_FILENAME)
        self.assertEqual(recommended["ollama_tag"], model_manager.MODEL_OLLAMA_TAG)
        self.assertEqual(recommended["sha256"], model_manager.MODEL_SHA256)
        self.assertEqual(recommended["size_bytes"], model_manager.MODEL_SIZE_BYTES)
        self.assertEqual(recommended["url"], model_manager.MODEL_URL)
        self.assertEqual(len(recommended["sha256"]), 64)

    def test_sha256_helper(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "payload.bin"
            path.write_bytes(b"tor-mcp-test")
            self.assertEqual(
                model_manager.sha256_file(path),
                "a11062eb9c7b6ff97920e06eeaa7c0d2f2e84d3d53929c148f78d74fbf823c20",
            )


class CliTests(unittest.TestCase):
    def test_maintenance_flags_parse(self):
        parser = tor_mcp_cli.build_parser()
        self.assertTrue(parser.parse_args(["--repair"]).repair)
        self.assertTrue(parser.parse_args(["--update"]).update)
        self.assertTrue(parser.parse_args(["--doctor"]).doctor)
        self.assertTrue(parser.parse_args(["--uninstall", "--yes"]).yes)

    def test_persistent_state_is_excluded_from_source_updates(self):
        expected = {".venv", "components", "config.toml", "tor_data", ".downloads", "models"}
        self.assertTrue(expected.issubset(tor_mcp_cli.PERSISTENT_NAMES))

    def test_repair_uses_bootstrap_python_not_project_venv(self):
        with patch.object(tor_mcp_cli.subprocess, "call", return_value=0) as call:
            with patch.object(tor_mcp_cli.sys, "executable", "/bootstrap/python"):
                self.assertEqual(tor_mcp_cli.run_installer(), 0)
        args = call.call_args.args[0]
        self.assertEqual(Path(args[0]), Path("/bootstrap/python"))
        self.assertEqual(args[1], str(ROOT / "installer.py"))


if __name__ == "__main__":
    unittest.main()
