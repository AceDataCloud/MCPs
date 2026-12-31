import json
import re
import tomllib
import unittest
from urllib.parse import parse_qs, urlsplit

from scripts.marketing_readmes import ROOT, contract, outputs, render, tagged_url
from scripts.mcp_catalog import load_catalog


class MarketingReadmeTest(unittest.TestCase):
    def test_all_active_packages_and_marketplaces_are_generated(self):
        paths = set()
        for path, expected in outputs():
            self.assertEqual(path.read_text(), expected, str(path))
            paths.add(path.relative_to(ROOT).as_posix())
        for alias, item in load_catalog().items():
            if item["status"] != "active":
                self.assertNotIn(f"{alias}/README.pypi.md", paths)
                continue
            self.assertIn(f"{alias}/README.pypi.md", paths)
            project = (ROOT / alias / "pyproject.toml").read_text()
            self.assertIn('readme = "README.pypi.md"', project)
            self.assertIn(
                "README.pypi.md",
                tomllib.loads(project)["tool"]["hatch"]["build"]["targets"]["sdist"][
                    "include"
                ],
            )
            for source, file in [
                ("github", "README.md"),
                ("pypi", "README.pypi.md"),
                ("vscode", "vscode/README.md"),
                ("jetbrains_marketplace", "jetbrains/README.md"),
            ]:
                path = ROOT / alias / file
                if not path.exists():
                    continue
                text = path.read_text()
                tagged = re.findall(
                    r"\]\((https://platform\.acedata\.cloud[^)]+)\)", text
                )
                self.assertTrue(tagged, str(path))
                for url in tagged:
                    query = parse_qs(urlsplit(url).query)
                    self.assertEqual(query["utm_source"], [source], url)
                    self.assertEqual(query["utm_medium"], ["referral"], url)
                    self.assertEqual(query["utm_campaign"], ["evergreen"], url)
                    if "lang" in query:
                        self.assertTrue(urlsplit(url).path.startswith("/documents/"), url)
                        self.assertEqual(query.pop("lang"), ["en"], url)
                    if "tab" in query:
                        self.assertTrue(urlsplit(url).path.startswith("/services/"), url)
                        self.assertEqual(query.pop("tab"), ["pricing"], url)
                    self.assertEqual(set(query), {"utm_source", "utm_medium", "utm_campaign"})

    def test_package_guide_link_uses_its_repository_path_and_anchor(self):
        text = "[Guide](goose/README.md#setup) and `[Guide](goose/README.md#setup)`"
        self.assertEqual(render(text, "suno", "github"), text)
        self.assertEqual(
            render(text, "suno", "pypi"),
            "[Guide](https://github.com/AceDataCloud/MCPs/blob/main/suno/goose/README.md#setup) "
            "and `[Guide](goose/README.md#setup)`",
        )

    def test_package_image_uses_raw_contents(self):
        self.assertEqual(
            render("![Suno](vscode/icon.png)", "suno", "pypi"),
            "![Suno](https://raw.githubusercontent.com/AceDataCloud/MCPs/main/suno/vscode/icon.png)",
        )

    def test_code_protocols_and_retired_packages_are_untouched(self):
        sample = '```json\n{"base_url": "https://platform.acedata.cloud"}\n```\n`[config](https://platform.acedata.cloud)`\n[mcp](https://suno.mcp.acedata.cloud/mcp)\n[API](https://platform.acedata.cloud/api/v1/users/)\n'
        self.assertEqual(render(sample, "suno", "github"), sample)
        self.assertEqual(
            render(
                "[setup](https://platform.acedata.cloud)",
                "example",
                "github",
                catalog={"example": {"status": "retired"}},
            ),
            "[setup](https://platform.acedata.cloud)",
        )

    def test_existing_parameters_and_fragments_survive_without_duplicate_tags(self):
        url = "https://platform.acedata.cloud/console/applications?tab=key&utm_source=old#new"
        result = tagged_url(url, "pypi", contract())
        self.assertEqual(
            parse_qs(urlsplit(result).query),
            {
                "tab": ["key"],
                "utm_source": ["pypi"],
                "utm_medium": ["referral"],
                "utm_campaign": ["evergreen"],
            },
        )
        self.assertEqual(urlsplit(result).fragment, "new")
        self.assertEqual(
            tagged_url(result, "pypi", contract()), result
        )

    def test_document_language_survives_channel_projection(self):
        url = "https://platform.acedata.cloud/documents/suno-audios-integration?lang=en"
        for source in ("github", "pypi"):
            with self.subTest(source=source):
                text = render(f"[guide]({url})", "suno", source)
                result = re.search(r"\]\(([^)]+)\)", text).group(1)
                query = parse_qs(urlsplit(result).query)
                self.assertEqual(query["lang"], ["en"])
                self.assertEqual(query["utm_source"], [source])
                self.assertEqual(render(text, "suno", source), text)

    def test_service_pricing_tab_survives_channel_projection(self):
        url = "https://platform.acedata.cloud/services/seedream?tab=pricing"
        for source in ("github", "pypi"):
            with self.subTest(source=source):
                text = render(f"[pricing]({url})", "seedream", source)
                result = re.search(r"\]\(([^)]+)\)", text).group(1)
                query = parse_qs(urlsplit(result).query)
                self.assertEqual(query["tab"], ["pricing"])
                self.assertEqual(query["utm_source"], [source])
                self.assertEqual(render(text, "seedream", source), text)

    def test_seedance_setup_anchor_and_protocol_stay_valid(self):
        text = (ROOT / "seedance/README.md").read_text()
        self.assertIn("(#verify-your-first-result)", text)
        self.assertIn("### Verify your first result", text)
        self.assertIn("https://seedance.mcp.acedata.cloud/mcp", text)
        self.assertNotIn("https://seedance.mcp.acedata.cloud/mcp?", text)

    def test_remote_client_setup_examples_use_safe_client_settings(self):
        for alias, item in load_catalog().items():
            if item["status"] != "active":
                continue
            text = (ROOT / alias / "README.md").read_text()
            for title, root_key, transport in [
                ("Claude Code", "mcpServers", "http"),
                ("Cline", "mcpServers", "streamableHttp"),
                ("VS Code (Copilot)", "servers", "http"),
            ]:
                marker = f"#### {title}\n"
                if alias == "suno":
                    # Suno documents OAuth URL-only setup and API-token setup
                    # in separate sections. Validate those paths below.
                    continue
                if marker not in text:
                    continue
                section = text.split(marker, 1)[1].split("\n#### ", 1)[0]
                snippets = re.findall(r"```json\n(.*?)\n```", section, re.DOTALL)
                with self.subTest(alias=alias, client=title):
                    self.assertEqual(len(snippets), 1)
                    server = json.loads(snippets[0])[root_key][alias]
                    self.assertEqual(server["type"], transport)
                    self.assertEqual(
                        server["url"], f"https://{alias}.mcp.acedata.cloud/mcp"
                    )
                    if title == "Claude Code":
                        self.assertEqual(
                            server["headers"]["Authorization"],
                            "Bearer ${ACEDATACLOUD_API_TOKEN}",
                        )
                        self.assertIn("--scope user", section)
                        self.assertIn(
                            "--header 'Authorization: Bearer ${ACEDATACLOUD_API_TOKEN}'",
                            section,
                        )
                        self.assertIn("$env:ACEDATACLOUD_API_TOKEN", section)
                        self.assertIn("Run `/mcp`", section)
                    elif title == "Cline":
                        self.assertIn("~/.cline/mcp.json", section)
                        self.assertNotIn(".cline/mcp_settings.json", section)
                        self.assertEqual(server["autoApprove"], [])
                        self.assertIs(server["disabled"], False)
                        self.assertIn("do not commit or share", section)
                    else:
                        self.assertIn("MCP: Open User Configuration", section)
                        self.assertIn("MCP: List Servers", section)
                        self.assertNotIn(".vscode/mcp.json", section)
                        self.assertIn("out of version control", section)

    def test_service_readme_puts_mcp_before_client_guides(self):
        for alias, item in load_catalog().items():
            if item["status"] != "active":
                continue
            service = ROOT / alias
            text = (service / "README.md").read_text()
            has_gemini_extension = (service / "gemini-extension.json").exists()
            if not has_gemini_extension and "\n## Client setup\n" not in text:
                continue
            with self.subTest(service=alias):
                intro, first_section = text.split("\n## ", 1)
                self.assertTrue(first_section.startswith("Connect"))
                self.assertFalse(intro.split("\n\n", 2)[1].startswith(("[", "<!--")))
                general, clients = first_section.split("\n## Client setup\n", 1)
                self.assertIn(".mcp.acedata.cloud/mcp", general)
                self.assertIn("OAuth", general)
                self.assertIn("stdio", general)
                if has_gemini_extension:
                    self.assertNotIn("gemini extensions install", intro + general)
                    self.assertIn("gemini extensions install", clients.split("\n## ", 1)[0])
                if (service / "fastgpt/README.md").exists():
                    self.assertNotIn("/fastgpt/README", intro + general)
                    self.assertIn("/fastgpt/README", clients.split("\n## ", 1)[0])

    def test_suno_auth_routes_and_client_configs(self):
        text = (ROOT / "suno/README.md").read_text()
        self.assertIn("DCR is client registration", text)
        self.assertIn(
            "Claude Desktop's `claude_desktop_config.json` is for **local**", text
        )
        self.assertIn("codex mcp login suno", text)
        self.assertIn("~/.cursor/mcp.json", text)
        self.assertIn("MCP: Open User Configuration", text)
        self.assertIn("~/.cline/data/settings/cline_mcp_settings.json", text)
        self.assertIn(
            "`suno_list_models` and `suno_list_actions` return static reference data",
            text,
        )

        client_setup = text.split("\n## Client setup\n", 1)[1].split("\n## ", 1)[0]
        remote, local = client_setup.split("\n### Local stdio server\n", 1)
        connection_text = remote + "\n" + local.split("\n### ", 1)[0]
        snippets = [
            json.loads(block)
            for block in re.findall(r"```json\n(.*?)\n```", connection_text, re.DOTALL)
        ]
        self.assertEqual(len(snippets), 6)
        url = "https://suno.mcp.acedata.cloud/mcp"
        cursor_oauth = snippets[0]["mcpServers"]["suno"]
        vscode_oauth = snippets[1]["servers"]["suno"]
        claude_key = snippets[2]["mcpServers"]["suno"]
        cursor_key = snippets[3]["mcpServers"]["suno"]
        vscode_key = snippets[4]["servers"]["suno"]
        local = snippets[5]["mcpServers"]["suno"]
        self.assertEqual(cursor_oauth, {"url": url})
        self.assertEqual(vscode_oauth, {"type": "http", "url": url})
        self.assertEqual(
            claude_key["headers"]["Authorization"], "Bearer ${ACEDATACLOUD_API_TOKEN}"
        )
        self.assertEqual(
            cursor_key["headers"]["Authorization"],
            "Bearer ${env:ACEDATACLOUD_API_TOKEN}",
        )
        self.assertEqual(
            vscode_key["headers"]["Authorization"], "Bearer ${input:acedata-suno-token}"
        )
        self.assertEqual(local["command"], "uvx")
        self.assertEqual(local["args"], ["mcp-suno"])

    def test_generation_is_idempotent(self):
        for alias, item in load_catalog().items():
            if item["status"] == "active":
                text = (ROOT / alias / "README.md").read_text()
                self.assertEqual(
                    render(render(text, alias, "github"), alias, "github"), text
                )


class CredentialGuideTest(unittest.TestCase):
    def test_account_and_service_guides_use_different_credential_pages(self):
        from scripts.token_onboarding import refresh_token_guide

        marked = "<!-- BEGIN TOKEN ONBOARDING -->stale<!-- END TOKEN ONBOARDING -->"
        account = render(marked, "acedatacloud", "vscode")
        service = render(marked, "suno", "pypi")
        self.assertIn("/console/platform-tokens?utm_source=vscode", account)
        self.assertNotIn("/console/applications", account)
        self.assertIn("/console/applications?utm_source=pypi", service)
        self.assertIn("General application", service)
        self.assertEqual(render(account, "acedatacloud", "vscode"), account)
        self.assertEqual(
            refresh_token_guide("no managed block", "suno"), "no managed block"
        )

    def test_service_key_steps_are_short_and_keep_only_the_copy_screenshot(self):
        from scripts.token_onboarding import API_GUIDE

        steps, rest = API_GUIDE.split("\n\n", 1)
        self.assertEqual(len(steps.splitlines()), 3)
        self.assertNotIn("→ Create", steps)
        self.assertIn("General application", steps)
        self.assertIn("Manage Keys", steps)
        self.assertTrue(rest.startswith("![Copy an application API key"))
        self.assertIn("get-api-key-en.png", rest)
        self.assertNotIn("create-api-key-en.png", API_GUIDE)
        self.assertIn("**Optional — separate integration key:**", rest)
        self.assertIn("/documents/platform-credential-create", rest)
        self.assertIn("/models", API_GUIDE)
        self.assertNotIn("docs.acedata.cloud", API_GUIDE)


class JetBrainsDescriptionTest(unittest.TestCase):
    def test_installed_settings_use_correct_credential_page_and_attribution(self):
        from scripts.marketing_readmes import render_jetbrains_settings

        for alias, entry in load_catalog().items():
            if entry["status"] != "active":
                continue
            for path in (ROOT / alias / "jetbrains/src/main/kotlin").glob(
                "**/*SettingsConfigurable.kt"
            ):
                with self.subTest(alias=alias):
                    text = path.read_text()
                    self.assertEqual(text.count("// BEGIN TOKEN ONBOARDING"), 1)
                    credential = (
                        "/console/platform-tokens"
                        if alias == "acedatacloud"
                        else "/console/applications"
                    )
                    self.assertIn(
                        credential + "?utm_source=jetbrains_marketplace", text
                    )
                    self.assertIn("Click Apply before copying", text)
                    for url in re.findall(
                        r'"(https://(?:platform|studio)\.acedata\.cloud[^"\\]*)"',
                        text,
                    ):
                        query = parse_qs(urlsplit(url).query)
                        self.assertEqual(query["utm_source"], ["jetbrains_marketplace"])
                        self.assertEqual(query["utm_medium"], ["referral"])
                    self.assertEqual(
                        render_jetbrains_settings(
                            text, alias, contract()
                        ),
                        text,
                    )

    def test_uploaded_descriptors_include_the_right_credential_guide(self):
        import html
        import xml.etree.ElementTree as ET

        for alias, entry in load_catalog().items():
            path = ROOT / alias / "jetbrains/src/main/resources/META-INF/plugin.xml"
            if entry["status"] != "active" or not path.exists():
                continue
            description = ET.parse(path).getroot().findtext("description")
            with self.subTest(alias=alias):
                self.assertEqual(
                    description.count("<!-- BEGIN TOKEN ONBOARDING -->"), 1
                )
                if alias == "acedatacloud":
                    self.assertIn("/console/platform-tokens?", description)
                    self.assertNotIn("/console/applications", description)
                else:
                    self.assertIn("General application", description)
                    self.assertIn("Manage Keys", description)
                    self.assertIn("<img ", description)
                for url in re.findall(
                    r'href="(https://(?:platform|studio)\.acedata\.cloud[^"]*)"',
                    description,
                ):
                    query = parse_qs(urlsplit(html.unescape(url)).query)
                    self.assertEqual(query["utm_source"], ["jetbrains_marketplace"])
                    self.assertEqual(query["utm_medium"], ["referral"])
                    self.assertEqual(set(query), {"utm_source", "utm_medium", "utm_campaign"})

    def test_description_update_preserves_identity_and_is_idempotent(self):
        from scripts.marketing_readmes import render_jetbrains_description

        path = ROOT / "suno/jetbrains/src/main/resources/META-INF/plugin.xml"
        text = path.read_text()
        rendered = render_jetbrains_description(
            text, "suno", contract()
        )
        self.assertEqual(rendered, text)
        self.assertIn("<id>com.acedatacloud.mcp.suno</id>", rendered)
        self.assertIn("<extensions", rendered)
        self.assertIn("<change-notes>", rendered)
