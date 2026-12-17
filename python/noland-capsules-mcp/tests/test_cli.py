"""Tests for CLI helpers (`--print-config`, `--clear-cache`, `--check`)."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
import tomllib
from contextlib import redirect_stdout
from pathlib import Path

from noland_capsules_mcp import DEFAULT_ENDPOINT, READONLY_ENDPOINT, __version__
from noland_capsules_mcp.cli import main, render_config


class TestCli(unittest.TestCase):
    def test_render_config_variants(self) -> None:
        cfg = render_config("ollmcp", endpoint=DEFAULT_ENDPOINT, mode="safe", allow_purchase=False)
        self.assertEqual(cfg["mcpServers"]["noland-context-capsules"]["command"], "uvx")
        self.assertEqual(cfg["mcpServers"]["noland-context-capsules"]["args"], ["noland-capsules-mcp"])

        cfg_full = render_config("generic", endpoint=DEFAULT_ENDPOINT, mode="full", allow_purchase=True)
        self.assertEqual(
            cfg_full["mcpServers"]["noland-context-capsules"]["args"],
            ["noland-capsules-mcp", "--mode", "full", "--allow-purchase"],
        )

        cfg_remote = render_config("mcp-remote", endpoint=DEFAULT_ENDPOINT, mode="safe", allow_purchase=False)
        self.assertEqual(cfg_remote["mcpServers"]["noland-context-capsules"]["command"], "npx")
        self.assertIn(DEFAULT_ENDPOINT, cfg_remote["mcpServers"]["noland-context-capsules"]["args"])

        cfg_ro = render_config("mcp-remote-readonly", endpoint=DEFAULT_ENDPOINT, mode="safe", allow_purchase=False)
        self.assertIn(READONLY_ENDPOINT, cfg_ro["mcpServers"]["noland-context-capsules"]["args"])

    def test_cli_print_config_and_clear_cache(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["--print-config", "ollmcp"])
        self.assertEqual(rc, 0)
        parsed = json.loads(buf.getvalue())
        self.assertIn("mcpServers", parsed)

        with tempfile.TemporaryDirectory() as tmp:
            dummy = Path(tmp) / "search_capsules_abc.json"
            dummy.write_text("{}", encoding="utf-8")
            buf2 = io.StringIO()
            with redirect_stdout(buf2):
                rc2 = main(["--cache-dir", tmp, "--clear-cache"])
            self.assertEqual(rc2, 0)
            self.assertFalse(dummy.exists())

    def test_pyproject_metadata_matches_version_and_repo_urls(self) -> None:
        pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        self.assertEqual(data["project"]["version"], "0.1.1")
        self.assertEqual(__version__, data["project"]["version"])
        self.assertEqual(data["project"]["urls"]["Homepage"], "https://github.com/brendancribbs/noland-capsules-plugins")
        self.assertEqual(data["project"]["urls"]["Repository"], "https://github.com/brendancribbs/noland-capsules-plugins")


if __name__ == "__main__":
    unittest.main()
