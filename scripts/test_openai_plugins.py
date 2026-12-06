"""Distribution contracts shared by the OpenAI service packages."""

import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]


def packager(service):
    spec = importlib.util.spec_from_file_location(
        "openai_package", service / "openai/ci/build.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class OpenAIPluginTests(unittest.TestCase):
    def test_packages_identify_their_mirror_and_include_review_cases(self):
        mappings = yaml.safe_load((ROOT / "sync.yaml").read_text())["mappings"]
        packages = sorted(ROOT.glob("*/openai/plugin.json"))
        self.assertEqual(
            {p.parents[1].name for p in packages},
            {
                "acemusic",
                "face",
                "fish",
                "flux",
                "grok",
                "happyhorse",
                "kling",
                "midjourney",
                "minimax",
                "nanobanana",
                "openai",
                "qwen-image",
                "seedance",
                "seedream",
                "serp",
                "suno",
                "veo",
                "wan",
            },
        )
        for path in packages:
            service = path.parents[1]
            with self.subTest(service=service.name):
                manifest = json.loads(path.read_text())
                self.assertEqual(
                    manifest["repository"],
                    "https://github.com/" + mappings[service.name]["repo"],
                )
                claude = json.loads(
                    (service / "claude/.claude-plugin/plugin.json").read_text()
                )
                self.assertEqual(manifest["name"], claude["name"])
                self.assertEqual(
                    manifest["extensions"]["com.openai"]["interface"]["displayName"],
                    claude["displayName"],
                )
                (target,) = json.loads((path.parent / "mcp.json").read_text())[
                    "mcpServers"
                ].values()
                (expected,) = json.loads((service / "claude/.mcp.json").read_text())[
                    "mcpServers"
                ].values()
                self.assertEqual(target["url"], expected["url"])
                review = manifest["extensions"]["com.openai"]["review"]["test_cases"]
                self.assertEqual(len(review["positive"]), 5)
                self.assertEqual(len(review["negative"]), 3)
                for case in review["positive"]:
                    for field in (
                        "description",
                        "prompt",
                        "tools_triggered",
                        "expected_behavior",
                    ):
                        self.assertTrue(case[field].strip(), field)
                for case in review["negative"]:
                    self.assertTrue(case["description"].strip())
                    self.assertTrue(case["prompt"].strip())

    def test_overlong_store_subtitle_and_private_urls_are_rejected(self):
        for path in sorted(ROOT.glob("*/openai/plugin.json")):
            service = path.parents[1]
            manifest = json.loads(path.read_text())
            interface = manifest["extensions"]["com.openai"]["interface"]
            icon = (service / "claude/assets/icon.png").read_bytes()
            validate = packager(service).validate_listing
            for key, invalid in (
                ("shortDescription", "x" * 31),
                ("supportURL", "https://user@example.org"),
            ):
                with (
                    self.subTest(service=service.name, field=key),
                    patch.dict(interface, {key: invalid}),
                ):
                    with self.assertRaisesRegex(ValueError, key):
                        validate(manifest, icon)
