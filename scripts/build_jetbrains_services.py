"""Generate service-first JetBrains artifacts; reuse existing MCP servers and IDs."""

import argparse
import json
import re
import shutil
from pathlib import Path

from jetbrains_guides import render_plugin
from marketing_readmes import contract, tagged_url
from mcp_catalog import load_catalog

ROOT = Path(__file__).resolve().parents[1]
SERVICES = json.loads((ROOT / "scripts/jetbrains_services.json").read_text())[
    "services"
]


def scaffold(service):
    destination = ROOT / service["directory"]
    if destination.exists():
        return
    original = ROOT / "seedance/jetbrains"
    shutil.copytree(
        original,
        destination,
        ignore=shutil.ignore_patterns("build", ".gradle", ".intellijPlatform"),
    )
    old_package = destination / "src/main/kotlin/com/acedatacloud/mcp/seedance"
    package_path = (
        destination / "src/main/kotlin" / service["package"].replace(".", "/")
    )
    package_path.parent.mkdir(parents=True, exist_ok=True)
    old_package.rename(package_path)
    for path in destination.rglob("*"):
        if path.suffix not in {".kt", ".kts", ".xml", ".properties", ".md"}:
            continue
        text = path.read_text()
        text = text.replace("com.acedatacloud.mcp.seedance", service["package"])
        text = text.replace("Seedance", service["brand"]).replace(
            "seedance", service["alias"]
        )
        path.write_text(text)
    settings = package_path / "McpSettings.kt"
    text = settings.read_text().replace(
        service["alias"] + ".mcp.acedata.cloud", service["endpoint"].split("/")[2]
    )
    text = text.replace('"mcp-' + service["alias"] + '"', '"' + service["pypi"] + '"')
    settings.write_text(text)
    properties = destination / "gradle.properties"
    text = properties.read_text()
    text = re.sub(
        r"pluginRepositoryUrl = .*",
        "pluginRepositoryUrl = https://github.com/AceDataCloud/" + service["repo"],
        text,
    )
    properties.write_text(text)


def generate():
    rules, catalog = contract(), load_catalog()
    catalog["gpt-image"] = catalog["openai"]
    for service in SERVICES:
        alias = service["alias"]
        destination = ROOT / service["directory"]
        package_path = (
            destination / "src/main/kotlin" / service["package"].replace(".", "/")
        )

        def url(target):
            return tagged_url(target, "jetbrains_marketplace", rules)

        substitutions = {
            "__PACKAGE__": service["package"],
            "__ALIAS__": alias,
            "__TITLE__": service["title"],
            "__BRAND__": service["brand"],
            "__KIND__": service["kind"],
            "__MODEL_TOOL__": service["model_tool"],
            "__GENERATE_TOOL__": service["generate_tool"],
            "__TASK_TOOL__": service["task_tool"],
            "__TASK_ARG__": service["task_arg"],
            "__ENDPOINT__": service["endpoint"],
            "__KEY_URL__": url("https://platform.acedata.cloud/console/applications"),
            "__PRICE_URL__": url("https://platform.acedata.cloud/models"),
        }
        for name in ["AceServiceClient.kt", "AceServicePanel.kt"]:
            text = (ROOT / "scripts/jetbrains_templates" / name).read_text()
            for key, value in substitutions.items():
                text = text.replace(key, value)
            yield package_path / name, text

        settings_name = f"{service['title']} MCP"
        configurable = package_path / (service["configurable"] + ".kt")
        text = configurable.read_text()
        text = re.sub(
            r'override fun getDisplayName\(\): String = "[^"]+"',
            f'override fun getDisplayName(): String = "{settings_name}"',
            text,
        )
        text = re.sub(
            r'browserLink\("Documentation", "https://platform\.acedata\.cloud[^"]*"\)',
            'browserLink("Documentation", "' + url(service["docs"]) + '")',
            text,
        )
        # Transform the existing settings page without changing its registered ID/class.
        if "private var nativePanel:" not in text:
            text = text.replace(
                '    private var apiToken: String = ""',
                '    private var nativePanel: AceServicePanel? = null\n    private var apiToken: String = ""',
            )
            text = text.replace(
                "        return myPanel!!",
                """        nativePanel = AceServicePanel()
        return javax.swing.JTabbedPane().apply {
            addTab("__BRAND__", nativePanel)
            addTab("AI Assistant MCP (optional)", myPanel)
        }""".replace("__BRAND__", service["brand"]),
            )
            text = text.replace(
                "    override fun disposeUIResources() {",
                "    override fun disposeUIResources() {\n        nativePanel?.dispose()\n        nativePanel = null",
            )
        yield configurable, text

        properties = destination / "gradle.properties"
        yield (
            properties,
            re.sub(
                r"pluginName = .*",
                "pluginName = " + service["title"],
                properties.read_text(),
            ),
        )
        descriptor = destination / "src/main/resources/META-INF/plugin.xml"
        text = descriptor.read_text()
        text = re.sub(
            r"<name>.*?</name>", "<name>" + service["title"] + "</name>", text, count=1
        )
        text = re.sub(
            r'(displayName=")[^"]+("\s+parentId="tools")',
            lambda match: match[1] + settings_name + match[2],
            text,
        )
        yield from render_plugin(
            destination, catalog, rules, native=service, descriptor_text=text
        )

    native_dirs = {ROOT / service["directory"] for service in SERVICES}
    for descriptor in sorted(
        ROOT.glob("*/jetbrains*/src/main/resources/META-INF/plugin.xml")
    ):
        directory = descriptor.parents[4]
        if directory not in native_dirs:
            yield from render_plugin(directory, catalog, rules)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check:
        for service in SERVICES:
            scaffold(service)
    stale = []
    for service in SERVICES:
        for name in ("marketplace-official.png", "mcp-http-official.png"):
            source = ROOT / "scripts/jetbrains_templates/assets" / name
            destination = ROOT / service["directory"] / "_assets" / name
            if (
                not destination.exists()
                or source.read_bytes() != destination.read_bytes()
            ):
                if args.check:
                    stale.append(str(destination.relative_to(ROOT)))
                else:
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, destination)
    for path, expected in generate():
        if not path.exists() or path.read_text() != expected:
            if args.check:
                stale.append(str(path.relative_to(ROOT)))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(expected)
    if stale:
        raise SystemExit("Stale JetBrains artifacts: " + ", ".join(stale))
    print(
        "JetBrains service artifacts verified"
        if args.check
        else "JetBrains service artifacts generated"
    )


if __name__ == "__main__":
    main()
