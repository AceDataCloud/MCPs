"""Keep the Claude distribution pointed at the published SerpMCP connector."""

import json
import unittest
from pathlib import Path


SERP = Path(__file__).resolve().parents[1] / "serp"


class SerpClaudePluginTest(unittest.TestCase):
    def test_marketplace_plugin_uses_the_hosted_oauth_connector(self):
        market = json.loads((SERP / ".claude-plugin/marketplace.json").read_text())
        (entry,) = market["plugins"]
        plugin = SERP / entry["source"]
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(entry["name"], manifest["name"])
        self.assertEqual(plugin.resolve(), SERP / "claude")
        self.assertNotIn("mcpServers", manifest)
        self.assertNotIn("userConfig", manifest)
        self.assertFalse((plugin / "skills").exists())
        self.assertEqual(
            (plugin / manifest["icon"]).read_bytes(),
            (SERP / "vscode/icon.png").read_bytes(),
        )

        server = json.loads((SERP / "server.json").read_text())
        (remote,) = [r for r in server["remotes"] if r["type"] == "streamable-http"]
        config = json.loads((plugin / ".mcp.json").read_text())
        self.assertEqual(
            config,
            {"mcpServers": {"google-search": {"type": "http", "url": remote["url"]}}},
        )
