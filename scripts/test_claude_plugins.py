"""Check the public install names and remote connectors of the Claude plugins."""

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ClaudePluginsTest(unittest.TestCase):
    def test_install_names_and_connector(self):
        cases = (
            ("acemusic", "ace-music", "ACE Music", "ace-music"),
            ("face", "ace-face-transform", "Face Transform", "face-transform"),
            ("fish", "ace-fish-audio", "Fish Audio", "fish-audio"),
            ("flux", "ace-flux", "Flux", "flux"),
            ("grok", "ace-grok-video", "Grok Video", "grok-video"),
            ("happyhorse", "ace-happyhorse", "HappyHorse", "happyhorse"),
            ("kling", "ace-kling", "Kling", "kling"),
            ("midjourney", "ace-midjourney", "Midjourney", "midjourney"),
            ("minimax", "ace-minimax", "MiniMax", "minimax"),
            ("nanobanana", "ace-nano-banana", "Nano Banana", "nano-banana"),
            ("openai", "ace-gpt-image", "GPT Image", "gpt-image"),
            ("qwen-image", "ace-qwen-image", "Qwen Image", "qwen-image"),
            ("seedance", "ace-seedance", "Seedance", "seedance"),
            ("seedream", "ace-seedream", "Seedream", "seedream"),
            ("serp", "ace-google-serp", "Google Search", "google-search"),
            ("suno", "ace-suno", "Suno", "suno"),
            ("veo", "ace-veo", "Veo", "veo"),
            ("wan", "ace-wan", "Wan", "wan"),
        )
        plugins = {
            p.parents[2].name for p in ROOT.glob("*/claude/.claude-plugin/plugin.json")
        }
        self.assertEqual(plugins, {row[0] for row in cases})
        for service, slug, title, connector in cases:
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
                icon = (plugin / manifest["icon"]).read_bytes()
                if service == "acemusic":
                    brand = json.loads((root / "brand-assets.json").read_text())["icon"]
                    self.assertEqual(hashlib.sha256(icon).hexdigest(), brand["sha256"])
                else:
                    self.assertEqual(icon, (root / "vscode/icon.png").read_bytes())

                server = json.loads((root / "server.json").read_text())
                (remote,) = [
                    r for r in server["remotes"] if r["type"] == "streamable-http"
                ]
                url = remote["url"]
                if service in ("openai", "grok"):
                    profile = "gpt-image" if service == "openai" else "video"
                    url = url.removesuffix("/mcp") + f"/{profile}/mcp"
                self.assertEqual(
                    json.loads((plugin / ".mcp.json").read_text()),
                    {"mcpServers": {connector: {"type": "http", "url": url}}},
                )
