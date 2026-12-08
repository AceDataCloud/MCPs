"""Check the installable root manifests against their own MCP service."""

import ast
import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class GeminiServiceExtensionsTest(unittest.TestCase):
    def test_root_extensions_match_their_hosted_service(self):
        product_names = {
            "acemusic": "ace-music", "fish": "fish-audio", "grok": "grok-video",
            "nanobanana": "nano-banana", "openai": "gpt-image", "serp": "google-search",
        }
        names = set()
        for manifest in sorted(ROOT.glob("*/gemini-extension.json")):
            with self.subTest(service=manifest.parent.name):
                root = manifest.parent
                extension = json.loads(manifest.read_text())
                self.assertEqual(extension["name"], product_names.get(root.name, root.name))
                self.assertNotIn(extension["name"], names)
                names.add(extension["name"])
                server_name, = extension["mcpServers"]
                self.assertNotIn("-by-ace", server_name)
                server = extension["mcpServers"][server_name]
                registry = json.loads((root / "server.json").read_text())
                self.assertIn(server["httpUrl"], [remote["url"] for remote in registry["remotes"]])
                # Gemini discovers OAuth from the hosted server's 401 challenge.
                self.assertFalse(any(key.lower() == "authorization" for key in server.get("headers", {})))
                self.assertFalse(any(setting.get("sensitive") for setting in extension.get("settings", [])))
                self.assertIn(f"/mcp auth {server_name}", (root / "README.md").read_text())
                if "contextFileName" in extension:
                    self.assertTrue((root / extension["contextFileName"]).is_file())
                tools = set()
                for path in (root / "tools").glob("*.py"):
                    for node in ast.parse(path.read_text()).body:
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            for decorator in node.decorator_list:
                                if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute) and decorator.func.attr == "tool":
                                    name = next((arg.value.value for arg in decorator.keywords
                                                 if arg.arg == "name" and isinstance(arg.value, ast.Constant)), node.name)
                                    tools.add(name)
                allowed = set(server["includeTools"])
                self.assertTrue(allowed)
                self.assertFalse(allowed - tools, allowed - tools)
                for command in (root / "commands").glob("*.toml"):
                    prompt = tomllib.loads(command.read_text())["prompt"]
                    referenced = set(re.findall(r"\b" + re.escape(root.name.replace("-", "_")) + r"_[a-z][a-z0-9_]+", prompt))
                    self.assertFalse(referenced - allowed, referenced - allowed)
        self.assertTrue({"suno", "google-search"} <= names)
