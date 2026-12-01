"""Native goose distribution contracts; no network or credentials required."""

import json
import re
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("acemusic", "suno", "seedance", "happyhorse", "openai", "nanobanana")


class GoosePluginContracts(unittest.TestCase):
    def test_every_plugin_is_independent_and_uses_private_skill_paths(self):
        names = set()
        for service in SERVICES:
            with self.subTest(service=service):
                root = ROOT / service
                manifest = json.loads((root / ".goose-plugin/plugin.json").read_text())
                name = manifest["name"]
                self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
                self.assertNotIn(name, names)
                names.add(name)
                self.assertEqual(
                    manifest["skills"], {"paths": ["./goose/skills"], "exclusive": True}
                )
                self.assertEqual(
                    manifest["mcpServers"],
                    {"paths": ["./.mcp.json"], "exclusive": True},
                )
                servers = json.loads((root / ".mcp.json").read_text())["mcpServers"]
                self.assertEqual(len(servers), 1)
                server = next(iter(servers.values()))
                self.assertNotIn(
                    "env", server
                )  # Inherit user environment; no literal token in Git.
                self.assertNotIn("ACEDATACLOUD_API_TOKEN", json.dumps(server))
                self.assertFalse((root / "goose/hooks").exists())
                self.assertEqual(
                    len(list((root / "goose/skills").glob("*/SKILL.md"))), 1
                )

    def test_skills_serialize_trial_requests_and_preserve_original_tasks(self):
        for service in SERVICES:
            with self.subTest(service=service):
                skill = next((ROOT / service / "goose/skills").glob("*/SKILL.md"))
                text = skill.read_text()
                self.assertIn("one billable request at a time", text)
                self.assertIn("across all API keys and services", text)
                self.assertIn("asynchronous acceptance does not free the slot", text)
                self.assertIn("HTTP 429 `too_many_requests`", text)
                self.assertIn("free task polling on the original task ID", text)
                self.assertIn("A disconnect or proxy timeout does not prove", text)
                self.assertIn("`trace_id`", text)

    def test_seedance_skill_and_readme_cover_public_20_choices(self):
        skill = (ROOT / "seedance/goose/skills/seedance-video/SKILL.md").read_text()
        readme = (ROOT / "seedance/README.md").read_text()
        for model in (
            "doubao-seedance-2-0-260128",
            "doubao-seedance-2-0-fast-260128",
            "doubao-seedance-2-0-mini-260615",
        ):
            self.assertIn(model, skill)
            self.assertRegex(readme, rf"\| `{model}`\s+\|")
        for text in (
            "1080p or 4k",
            "480p/720p",
            "4–15 seconds",
            "reference fields",
            "Confirm the user's choice",
        ):
            self.assertIn(text, skill)

    def test_gpt_image_uses_published_narrow_profile_without_another_adapter(self):
        servers = json.loads((ROOT / "openai/.mcp.json").read_text())["mcpServers"]
        server = servers["gpt-image"]
        self.assertEqual(server["command"], "uvx")
        self.assertEqual(
            server["args"][-3:], ["mcp-openai-pro", "--profile", "gpt-image"]
        )
        self.assertFalse((ROOT / "openai/goose/filtered_server.py").exists())

    def test_acquisition_links_have_four_existing_attribution_fields(self):
        for service in SERVICES:
            text = (ROOT / service / "goose/README.md").read_text()
            urls = re.findall(r"https://platform\.acedata\.cloud/[^)\s]+", text)
            self.assertTrue(urls, service)
            for url in urls:
                query = parse_qs(urlparse(url).query)
                self.assertEqual(query["utm_source"], ["opensource"])
                self.assertEqual(query["utm_medium"], ["referral"])
                self.assertEqual(query["utm_campaign"], ["evergreen"])
                self.assertEqual(set(query), {"utm_source", "utm_medium", "utm_campaign"})


if __name__ == "__main__":
    unittest.main()
