"""Check the public install names and remote connectors of the Claude plugins."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ClaudePluginsTest(unittest.TestCase):
    def test_install_names_and_connector(self):
        for service, slug, title, connector in (
            ("serp", "ace-google-serp", "Google Search", "google-search"),
            ("suno", "ace-suno", "Suno", "suno"),
        ):
            with self.subTest(service=service):
                root = ROOT / service
                marketplace = json.loads(
                    (root / ".claude-plugin/marketplace.json").read_text()
                )
                self.assertEqual(marketplace["name"], f"acedatacloud-{service}")
                (entry,) = marketplace["plugins"]
                self.assertEqual((entry["name"], entry["source"]), (slug, "./claude"))
                plugin = root / entry["source"]
                manifest = json.loads(
                    (plugin / ".claude-plugin/plugin.json").read_text()
                )
                self.assertEqual(
                    (manifest["name"], manifest["displayName"]), (slug, title)
                )
                self.assertNotIn("mcpServers", manifest)
                self.assertNotIn("userConfig", manifest)
                self.assertFalse((plugin / "skills").exists())
                self.assertEqual(
                    (plugin / manifest["icon"]).read_bytes(),
                    (root / "vscode/icon.png").read_bytes(),
                )

                server = json.loads((root / "server.json").read_text())
                (remote,) = [
                    r for r in server["remotes"] if r["type"] == "streamable-http"
                ]
                self.assertEqual(
                    json.loads((plugin / ".mcp.json").read_text()),
                    {"mcpServers": {connector: {"type": "http", "url": remote["url"]}}},
                )
