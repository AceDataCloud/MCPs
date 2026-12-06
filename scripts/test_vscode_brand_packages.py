"""The five independent service cards must remain installable from one source."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location(
    "vscode_codegen", ROOT / "scripts/build_vscode_extensions.py"
)
codegen = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = codegen
spec.loader.exec_module(codegen)


class BrandPackagesTest(unittest.TestCase):
    def test_each_service_readme_matches_its_extension_registration(self):
        import re

        for svc in codegen.load_services():
            directory = ROOT / svc.alias / "vscode"
            pkg = json.loads((directory / "package.json").read_text())
            with self.subTest(service=svc.alias):
                self.assertEqual(pkg["name"], svc.ext_name)
                self.assertEqual(pkg["displayName"], svc.display_name)
                self.assertTrue(svc.display_name.endswith(" MCP"))
                self.assertEqual(
                    pkg["contributes"]["mcpServerDefinitionProviders"],
                    [{"id": svc.provider_id, "label": svc.display_name}],
                )
                self.assertEqual(
                    pkg["contributes"]["commands"][0]["command"], svc.set_token_cmd
                )
                for chinese in (
                    [False, True] if svc.alias in codegen.LOCALIZED else [False]
                ):
                    text = (
                        directory / ("README.zh-CN.md" if chinese else "README.md")
                    ).read_text()
                    self.assertEqual(text, codegen.render_readme(svc, chinese=chinese))
                    if svc.status == "retired":
                        self.assertNotIn("Create API Key", text)
                        continue
                    credential = (
                        "Platform Token" if svc.alias == "acedatacloud" else "API Key"
                    )
                    self.assertIn(
                        f"{svc.display_name}: Set Ace Data Cloud {credential}", text
                    )
                    platform_links = re.findall(r"https://platform\.acedata\.cloud/[^)\s]+", text)
                    self.assertTrue(platform_links)
                    for url in platform_links:
                        self.assertEqual(parse_qs(urlsplit(url).query).get("utm_source"), ["vscode"])
                    self.assertIn("![", text)
                    config = json.loads(
                        re.search(r"```json\n(.*?)\n```", text, re.S)[1]
                    )
                    server = config["servers"][svc.alias]
                    self.assertEqual(server["url"], svc.hosted_url)
                    self.assertTrue(config["inputs"][0]["password"])
                    self.assertEqual(
                        server["headers"]["Authorization"],
                        "Bearer ${input:" + config["inputs"][0]["id"] + "}",
                    )
                    listed = set(re.findall(r"^\| `([^`]+)` \|", text, re.M))
                    self.assertEqual(listed, set(codegen.registered_tools(svc)))

    def test_profile_and_updated_tools(self):
        services = {s.alias: s for s in codegen.load_services()}
        self.assertEqual(
            set(codegen.registered_tools(services["openai"])),
            {
                "gpt_image_get_task",
                "gpt_image_list_tasks",
                "gpt_image_generate",
                "gpt_image_edit",
                "gpt_image_list_models",
            },
        )
        for alias, tool in [
            ("seedream", "seedream_decompose_image"),
            ("flux", "flux_generate_video"),
            ("grok", "grok_chat_completions"),
            ("fish", "fish_create_model"),
            ("minimax", "minimax_generate_video"),
            ("wan", "wan_generate_video_all_in_one"),
        ]:
            self.assertIn(tool, codegen.registered_tools(services[alias]))
        self.assertNotIn("grok_upsample", codegen.registered_tools(services["grok"]))
        self.assertIn(
            "nanobanana_list_models",
            codegen.render_readme(services["nanobanana"]).split("## Tools")[0],
        )

    def test_workflow_has_no_duplicate_yaml_keys(self):
        import yaml

        class UniqueLoader(yaml.SafeLoader):
            pass

        def unique_mapping(loader, node, deep=False):
            result = {}
            for key, value in node.value:
                name = loader.construct_object(key, deep=deep)
                if name in result:
                    raise ValueError("Duplicate YAML key: " + str(name))
                result[name] = loader.construct_object(value, deep=deep)
            return result

        UniqueLoader.add_constructor(
            yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
        )
        for filename in [
            ".github/workflows/ci.yaml",
            ".github/workflows/publish-service-extensions.yml",
        ]:
            yaml.load((ROOT / filename).read_text(), Loader=UniqueLoader)

    def test_publisher_checks_out_main_and_reuses_existing_credential(self):
        workflow = (
            ROOT / ".github/workflows/publish-service-extensions.yml"
        ).read_text()
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("ref: main", workflow)
        self.assertNotIn("VSCodeMCP", workflow)
        self.assertIn("secrets.VSCE_PAT", workflow)
        self.assertNotIn("inputs.repository", workflow)
        self.assertNotIn("inputs.ref", workflow)
        self.assertIn("inputs.confirm_marketplace_requirements", workflow)
        self.assertIn("verify-mirror", workflow)
        self.assertIn("repository: ${{ matrix.mirror }}", workflow)

    def test_new_marketplace_gates_remain_opt_in_and_independent(self):
        import yaml

        for alias, job in [
            ("happyhorse", "publish-jetbrains"),
            ("openai", "publish-gpt-image-jetbrains"),
            ("fish", "publish-jetbrains"),
            ("wan", "publish-jetbrains"),
        ]:
            config = yaml.safe_load(
                (ROOT / alias / ".github/workflows/publish.yml").read_text()
            )
            events = config.get("on", config.get(True))
            self.assertIs(
                events["workflow_dispatch"]["inputs"]["publish_service_plugin"][
                    "default"
                ],
                False,
            )
            self.assertEqual(
                config["jobs"][job]["if"],
                "github.event_name == 'workflow_dispatch' && inputs.publish_service_plugin",
            )
        config = yaml.safe_load(
            (
                ROOT / ".github/workflows/publish-service-extensions.yml"
            ).read_text()
        )
        events = config.get("on", config.get(True))
        self.assertEqual(
            config["jobs"]["select"]["if"],
            "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main' && inputs.confirm_marketplace_requirements",
        )
        self.assertEqual(config["jobs"]["verify-publisher"]["if"], "github.event_name == 'push'")
        self.assertEqual(config["jobs"]["publish"]["needs"], "select")
        self.assertIs(
            events["workflow_dispatch"]["inputs"]["confirm_marketplace_requirements"][
                "default"
            ],
            False,
        )


if __name__ == "__main__":
    unittest.main()
