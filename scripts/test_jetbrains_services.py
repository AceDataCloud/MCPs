"""Native service entries must be discoverable, isolated and tied to real MCP tools."""

import ast
import json
from pathlib import Path
import subprocess
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SERVICES = json.loads((ROOT / "scripts/jetbrains_services.json").read_text())[
    "services"
]


class JetBrainsServiceTest(unittest.TestCase):
    def test_all_settings_guides_and_plugin_descriptions_match_the_ui(self):
        assistant = json.loads(
            (ROOT / "scripts/jetbrains_templates/assistant_services.json").read_text()
        )
        expected_dirs = {s["directory"] for s in SERVICES}
        expected_dirs.update(f"{alias}/jetbrains" for alias in assistant)
        expected_dirs.add("sora/jetbrains")
        descriptors = list(
            ROOT.glob("*/jetbrains*/src/main/resources/META-INF/plugin.xml")
        )
        self.assertEqual(
            {str(p.parents[4].relative_to(ROOT)) for p in descriptors}, expected_dirs
        )
        for descriptor in descriptors:
            directory = descriptor.parents[4]
            xml = ET.parse(descriptor).getroot()
            description = xml.findtext("description")
            docs = [
                (directory / name).read_text()
                for name in ("README.md", "README.zh-CN.md")
            ]
            with self.subTest(plugin=xml.findtext("id")):
                if directory.parent.name == "sora":
                    self.assertIn("retired", description)
                    self.assertIn("已退役", docs[1])
                    for text in (*docs, description):
                        self.assertNotIn("Copy HTTP Config", text)
                    continue
                configurable = next(
                    (directory / "src/main/kotlin").rglob("*SettingsConfigurable.kt")
                ).read_text()
                self.assertIn("myPanel?.isModified()", configurable)
                apply_body = configurable.split("override fun apply()", 1)[1].split(
                    "override fun reset()", 1
                )[0]
                self.assertLess(
                    apply_body.index("myPanel?.apply()"),
                    apply_body.index("settings.state.apiToken ="),
                )
                for text in (*docs, description):
                    self.assertIn(
                        xml.find(".//applicationConfigurable").get("displayName"), text
                    )
                    self.assertLess(text.index("Apply"), text.index("Copy HTTP Config"))
                    self.assertNotIn("applications.?", text)
                for text in docs:
                    self.assertIn("Copy STDIO Config", text)
                if directory.parent.name == "acedatacloud":
                    for text in (*docs, description):
                        self.assertIn("/console/platform-tokens?", text)
                        self.assertNotIn("/console/applications", text)

    def test_assistant_first_use_matches_registered_tool_parameters(self):
        examples = json.loads(
            (ROOT / "scripts/jetbrains_templates/assistant_services.json").read_text()
        )
        for alias, example in examples.items():
            source = ROOT / alias
            tools = {
                node.name: node.args
                for path in (source / "tools").glob("*.py")
                for node in ast.walk(ast.parse(path.read_text()))
                if isinstance(node, ast.AsyncFunctionDef)
                and any(
                    ast.unparse(d).startswith("mcp.tool(") for d in node.decorator_list
                )
            }
            calls = [(example["discover"], {}), (example["tool"], example["args"])]
            if "task" in example:
                calls.append(
                    (example["task"], {example["task_arg"]: "EXISTING_TASK_ID"})
                )
            for name, params in calls:
                with self.subTest(alias=alias, tool=name):
                    signature = tools[name]
                    args = [arg.arg for arg in signature.args]
                    self.assertTrue(set(params) <= set(args))
                    self.assertTrue(
                        set(args[: len(args) - len(signature.defaults)]) <= set(params)
                    )
                    for file in ("README.md", "README.zh-CN.md"):
                        self.assertIn(name, (source / "jetbrains" / file).read_text())

    def test_generated_service_artifacts_are_current(self):
        subprocess.run(
            ["python3", "scripts/build_jetbrains_services.py", "--check"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )

    def test_service_plugins_keep_service_first_names_and_independent_ids(self):
        self.assertEqual(
            {s["alias"] for s in SERVICES},
            {
                "acemusic",
                "suno",
                "seedance",
                "nanobanana",
                "happyhorse",
                "gpt-image",
                "qwen-image",
            },
        )
        identities = set()
        for service in SERVICES:
            root = ET.parse(
                ROOT / service["directory"] / "src/main/resources/META-INF/plugin.xml"
            ).getroot()
            self.assertEqual(root.findtext("name"), service["title"])
            self.assertLessEqual(len(service["title"]), 30)
            self.assertEqual(root.findtext("id"), service["package"])
            self.assertNotIn(root.findtext("id"), identities)
            identities.add(root.findtext("id"))
            if provider := service.get("model_provider"):
                self.assertNotIn(service["brand"], root.findtext("name"))
                self.assertIn(
                    f"{provider} develops the {service['brand']} models.",
                    root.findtext("description"),
                )
                self.assertIn(
                    "Ace Data Cloud publishes and supports this plugin.",
                    root.findtext("description"),
                )
            else:
                self.assertEqual(service["title"], service["brand"])
                self.assertIn(
                    "Published by Ace Data Cloud as an independent integration",
                    root.findtext("description"),
                )

    def test_native_buttons_call_existing_service_tools_and_task_argument(self):
        for service in SERVICES:
            source = ROOT / service["directory"].split("/")[0]
            functions = {}
            for path in (source / "tools").glob("*.py"):
                for node in ast.walk(ast.parse(path.read_text())):
                    if isinstance(node, ast.AsyncFunctionDef):
                        functions[node.name] = node
            for key in ["model_tool", "generate_tool", "task_tool"]:
                name = service[key].removeprefix("@schema:")
                self.assertIn(name, functions, (service["alias"], key))
            task = functions[service["task_tool"]]
            self.assertIn(service["task_arg"], [a.arg for a in task.args.args])
            generate = functions[service["generate_tool"]]
            self.assertIn("prompt", [a.arg for a in generate.args.args])
            self.assertIn("model", [a.arg for a in generate.args.args])

    def test_native_keys_do_not_persist_and_generation_has_an_explicit_gate(self):
        for service in SERVICES:
            directory = (
                ROOT
                / service["directory"]
                / "src/main/kotlin"
                / service["package"].replace(".", "/")
            )
            panel = (directory / "AceServicePanel.kt").read_text()
            self.assertIn("JPasswordField", panel)
            self.assertIn('apiKey.text = ""', panel)
            self.assertNotIn("PersistentStateComponent", panel)
            self.assertIn("billable = true", panel)
            self.assertIn("Submit once", panel)
            self.assertIn("model.text.isNotBlank()", panel)
            self.assertIn("No retry sent", panel)
            self.assertIn('"Existing task ID"', panel)
            configurable = (directory / (service["configurable"] + ".kt")).read_text()
            self.assertIn("AceServicePanel()", configurable)
            self.assertIn("nativePanel?.dispose()", configurable)
            self.assertNotIn("model_prefix", service)
            self.assertNotIn("model.text.trim().startsWith", panel)

    def test_package_guides_have_real_sourced_images_key_flow_and_channel_tags(self):
        for service in SERVICES:
            directory = ROOT / service["directory"]
            guide = (directory / "README.md").read_text()
            for text in [
                "General application",
                "Allowed APIs",
                "current pricing",
                "Existing task ID",
                "中文上手",
                "JetBrains installation and MCP dialog examples",
                "utm_source=jetbrains_marketplace",
            ]:
                self.assertIn(text, guide, (service["alias"], text))
            for image in ["marketplace-official.png", "mcp-http-official.png"]:
                self.assertTrue(
                    (directory / "_assets" / image)
                    .read_bytes()
                    .startswith(b"\x89PNG\r\n\x1a\n")
                )
            self.assertIn("If your IDE offers no compatible release", guide)
            self.assertIn("Install Plugin from Disk", guide)
            self.assertNotIn("Free trial credit", guide)

    def test_missing_top_five_entries_have_release_jobs_with_approval_readback(self):
        for alias, directory, job in [
            ("happyhorse", "jetbrains", "publish-jetbrains"),
            ("openai", "jetbrains-gpt-image", "publish-gpt-image-jetbrains"),
        ]:
            workflow = (ROOT / alias / ".github/workflows/publish.yml").read_text()
            self.assertIn(job + ":", workflow)
            self.assertIn("working-directory: " + directory, workflow)
            self.assertIn(
                "Verify uploaded version and report approval status", workflow
            )
            self.assertIn("isBlocked", workflow)


if __name__ == "__main__":
    unittest.main()
