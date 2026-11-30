import json
import unittest
from urllib.parse import parse_qs, urlsplit

from scripts.mcp_catalog import load_catalog
from scripts.registry_metadata import listing_url, outputs


class RegistryMetadataTest(unittest.TestCase):
    def test_happyhorse_listing_links_to_its_platform_mcp_guide(self):
        catalog = load_catalog()
        url = listing_url(
            "happyhorse", catalog["happyhorse"], "https://github.com/AceDataCloud/HappyHorseMCP"
        )
        self.assertEqual(urlsplit(url).path, "/documents/happyhorse-mcp")
        self.assertEqual(parse_qs(urlsplit(url).query)["utm_source"], ["mcp_registry"])
        for guide in ("../README.md", "https://example.com/README.md", "missing.md"):
            entry = {**catalog["happyhorse"], "registry": {"guide": guide}}
            with self.subTest(guide=guide), self.assertRaises(ValueError):
                listing_url("happyhorse", entry, "https://github.com/AceDataCloud/HappyHorseMCP")

    def test_existing_entries_match_single_catalog_and_current_link_contract(self):
        catalog = load_catalog()
        for path, expected in outputs():
            with self.subTest(path=str(path)):
                actual = json.loads(path.read_text())
                self.assertEqual(actual, expected)
                self.assertNotEqual(path.parent.name, "sora")
                if path.name != "server.json":
                    profile = next(
                        item
                        for item in catalog[path.parent.name]["registry_profiles"]
                        if item["manifest"] == path.name
                    )
                    self.assertEqual(actual["title"], profile["title"])
                    self.assertEqual(actual.get("remotes", []), profile.get("remotes", []))
                    self.assertEqual(
                        actual["packages"][0]["packageArguments"],
                        profile["package_arguments"],
                    )
                    self.assertNotEqual(
                        actual["name"],
                        json.loads(path.with_name("server.json").read_text())["name"],
                    )
                    continue
                query = parse_qs(urlsplit(actual["websiteUrl"]).query)
                self.assertEqual(
                    set(query),
                    {"utm_source", "utm_medium", "utm_campaign"},
                )
                self.assertEqual(query["utm_source"], ["mcp_registry"])
                self.assertEqual(query["utm_medium"], ["referral"])
                if metadata := catalog[path.parent.name].get("registry"):
                    if "title" in metadata:
                        self.assertEqual(actual["title"], metadata["title"])
                        self.assertNotIn("by Ace Data Cloud", actual["title"])
                    self.assertLessEqual(len(actual["description"]), 100)
                    self.assertEqual(actual["icons"], [metadata["icon"]])
                    self.assertTrue(actual["icons"][0]["src"].startswith("https://"))

    def test_face_and_account_publish_their_brand_icons_under_existing_ids(self):
        servers = {
            path.parent.name: server for path, server in outputs() if path.name == "server.json"
        }
        for alias, package, repository in (
            ("face", "mcp-face-transform", "FaceTransformMCP"),
            ("acedatacloud", "mcp-acedatacloud", "AceDataCloudMCP"),
        ):
            with self.subTest(alias=alias):
                server = servers[alias]
                self.assertEqual(server["name"], f"io.github.AceDataCloud/{package}")
                self.assertEqual(server["packages"][0]["identifier"], package)
                self.assertEqual(len(server["icons"]), 1)
                icon = server["icons"][0]
                source = urlsplit(icon["src"])
                self.assertEqual(icon["mimeType"], "image/png")
                self.assertEqual(source.netloc, "raw.githubusercontent.com")
                self.assertTrue(source.path.startswith(f"/AceDataCloud/{repository}/"))
