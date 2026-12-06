#!/usr/bin/env python3
"""
Regenerate `<service>/vscode/{package.json, extension.js, README.md, .vscodeignore}`
for every MCP listed in `scripts/vscode_extensions.yaml`.

The extension registers an HTTP MCP server via the proper VS Code API
(`contributes.mcpServerDefinitionProviders` + `vscode.lm.registerMcp\
ServerDefinitionProvider`). On first use it prompts for an Ace Data Cloud
API key via `vscode.window.showInputBox` and persists it through
`SecretStorage`. Two commands (`<svc>: Set/Clear API Key`) let users
rotate or remove the key from the command palette.

Usage:
  python3 scripts/build_vscode_extensions.py                 # all services
  python3 scripts/build_vscode_extensions.py --only suno     # one service
  python3 scripts/build_vscode_extensions.py --dry-run       # diff only
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import tomllib
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlencode, urlsplit, urlunsplit

import yaml
from marketing_readmes import contract as attribution_contract
from marketing_readmes import render as render_marketing_readme
from mcp_catalog import documentation_target, load_catalog

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "scripts" / "vscode_extensions.yaml"


@dataclass(frozen=True)
class Service:
    alias: str
    display_name: str
    repo: str
    tagline: str
    description: str
    keywords: list[str]
    examples: list[str]
    models: list[str]
    pricing_note: str
    domain: str
    pypi_pkg: str
    ext_name: str
    publisher: str
    signup_url: str
    docs_url: str | None
    docs_label: str | None
    status: str
    vscode_engine: str
    common_categories: list[str]
    common_keywords: list[str]
    hosted_url_override: str | None
    token_env: str
    marketplace_listed: bool

    @property
    def hosted_url(self) -> str:
        return self.hosted_url_override or f"https://{self.alias}.mcp.acedata.cloud/mcp"

    @property
    def credential_label(self) -> str:
        return (
            "Platform Token"
            if self.token_env == "ACEDATACLOUD_PLATFORM_TOKEN"
            else "API Key"
        )

    @property
    def credential_url(self) -> str:
        rules = attribution_contract()
        account = self.token_env == "ACEDATACLOUD_PLATFORM_TOKEN"
        parts = urlsplit(self.signup_url)
        path = "/console/platform-tokens" if account else "/console/applications"
        tags = {
            "utm_source": "vscode",
            "utm_medium": rules["sources"]["vscode"],
            "utm_campaign": rules["link_defaults"]["campaign"],
        }
        if any(
            len(value) > rules["max_tag_length"]
            or not re.fullmatch(rules["tag_pattern"], value)
            for value in tags.values()
        ):
            raise ValueError("Invalid VS Code credential attribution")
        return urlunsplit((parts.scheme, parts.netloc, path, urlencode(tags), ""))

    @property
    def provider_id(self) -> str:
        # ID exposed to VS Code's MCP machinery. Keep it stable per service so
        # bookmarks / Configure-Tools state survive reinstalls.
        return f"acedatacloud.{self.alias}"

    @property
    def set_token_cmd(self) -> str:
        return f"acedatacloud.{self.alias}.setApiToken"

    @property
    def clear_token_cmd(self) -> str:
        return f"acedatacloud.{self.alias}.clearApiToken"

    @property
    def repo_url(self) -> str:
        return f"https://github.com/AceDataCloud/{self.repo}"

    @property
    def pypi_url(self) -> str:
        return f"https://pypi.org/project/{self.pypi_pkg}/"

    @property
    def categories(self) -> list[str]:
        return list(self.common_categories)

    @property
    def all_keywords(self) -> list[str]:
        seen: set[str] = set()
        out: list[str] = []
        for k in [*self.common_keywords, *self.keywords]:
            if k not in seen:
                seen.add(k)
                out.append(k)
        return out


def load_services() -> list[Service]:
    with CONFIG.open() as fh:
        raw = yaml.safe_load(fh)
    catalog = load_catalog()
    defaults = raw["defaults"]
    services: list[Service] = []
    for alias, cfg in raw["services"].items():
        repo = cfg["repo"]
        pypi_override = cfg.get("pypi_override")
        if pypi_override:
            pypi_pkg = pypi_override
        else:
            pyproject = ROOT / alias / "pyproject.toml"
            with pyproject.open("rb") as fh:
                pkg_data = tomllib.load(fh)
            pypi_pkg = pkg_data["project"]["name"]
        # VS Code extension id namespace is independent of PyPI. Default to
        # `mcp-<alias>` to match the marketplace IDs we already own; allow an
        # explicit override for future services whose alias diverges.
        ext_name = cfg.get("ext_name") or f"mcp-{alias}"
        docs_url, docs_label = documentation_target(catalog[alias])
        services.append(
            Service(
                alias=alias,
                display_name=cfg["display_name"],
                repo=repo,
                tagline=cfg["tagline"].strip(),
                description=" ".join(cfg["description"].split()),
                keywords=list(cfg.get("keywords", [])),
                examples=list(cfg.get("examples", [])),
                models=list(cfg.get("models", [])),
                pricing_note=cfg.get("pricing_note", "").strip(),
                domain=cfg.get("domain", "general"),
                pypi_pkg=pypi_pkg,
                ext_name=ext_name,
                publisher=defaults["publisher"],
                signup_url=defaults["signup_url"],
                docs_url=docs_url,
                docs_label=docs_label,
                status=catalog[alias]["status"],
                vscode_engine=defaults["vscode_engine"],
                common_categories=list(defaults["common_categories"]),
                common_keywords=list(defaults["common_keywords"]),
                hosted_url_override=cfg.get("hosted_url"),
                token_env=cfg.get("token_env") or "ACEDATACLOUD_API_TOKEN",
                marketplace_listed=cfg.get("marketplace_listed", True),
            )
        )
    return services


def render_package_json(svc: Service) -> str:
    pkg: dict[str, object] = {
        "name": svc.ext_name,
        "displayName": svc.display_name,
        "description": svc.tagline,
        "version": "0.3.0",
        "publisher": svc.publisher,
        "icon": "icon.png",
        "license": "MIT",
        "engines": {"vscode": svc.vscode_engine},
        "categories": svc.categories,
        "keywords": svc.all_keywords,
        "galleryBanner": {"color": "#0E1117", "theme": "dark"},
        "homepage": svc.repo_url,
        "repository": {"type": "git", "url": svc.repo_url},
        "bugs": {"url": f"{svc.repo_url}/issues"},
        "activationEvents": [],
        "main": "./extension.js",
        "contributes": {
            "mcpServerDefinitionProviders": [
                {
                    "id": svc.provider_id,
                    "label": svc.display_name,
                },
            ],
            "commands": [
                {
                    "command": svc.set_token_cmd,
                    "title": f"{svc.display_name}: Set Ace Data Cloud {svc.credential_label}",
                    "category": "MCP",
                },
                {
                    "command": svc.clear_token_cmd,
                    "title": f"{svc.display_name}: Clear Ace Data Cloud {svc.credential_label}",
                    "category": "MCP",
                },
            ],
        },
    }
    if svc.alias == "acemusic":
        pkg["scripts"] = {
            "vscode:prepublish": "python3 ../scripts/fetch_brand_assets.py --target vscode"
        }
    # Pretty + trailing newline.
    return json.dumps(pkg, indent=2, ensure_ascii=False) + "\n"


def render_extension_js(svc: Service) -> str:
    return f"""// Auto-generated by scripts/build_vscode_extensions.py — DO NOT EDIT BY HAND.
//
// Registers the hosted Ace Data Cloud "{svc.alias}" MCP server with VS Code
// via the stable `vscode.lm.registerMcpServerDefinitionProvider` API. The
// Bearer API key is read from (in order):
//   1. process.env.{svc.token_env}
//   2. VS Code SecretStorage (key "{svc.alias}.apiToken")
//   3. An interactive showInputBox prompt on first use
//
// Two commands are exposed for managing the API key from the command palette:
//   - {svc.set_token_cmd}
//   - {svc.clear_token_cmd}

const vscode = require("vscode");

const PROVIDER_ID = "{svc.provider_id}";
const SERVER_LABEL = "{svc.display_name}";
const SERVER_URL = "{svc.hosted_url}";
const SET_TOKEN_CMD = "{svc.set_token_cmd}";
const CLEAR_TOKEN_CMD = "{svc.clear_token_cmd}";
// Per-extension SecretStorage namespace; we keep one key per service so
// rotating one API key doesn't affect siblings.
const SECRET_KEY = "{svc.alias}.apiToken";
const CREDENTIAL_URL = "{svc.credential_url}";

async function readToken(context) {{
  const env = process.env.{svc.token_env};
  if (env && env.trim()) return env.trim();
  const stored = await context.secrets.get(SECRET_KEY);
  return stored ? stored.trim() : undefined;
}}

async function promptForToken(context) {{
  const token = await vscode.window.showInputBox({{
    title: `${{SERVER_LABEL}} — Ace Data Cloud {svc.credential_label.lower()}`,
        prompt: `Paste an Ace Data Cloud {svc.credential_label.lower()} from ${{CREDENTIAL_URL}}. Stored in VS Code SecretStorage.`,
        placeHolder: "{svc.credential_label} from {urlsplit(svc.credential_url).path}",
    password: true,
    ignoreFocusOut: true,
  }});
  if (!token) return undefined;
  const trimmed = token.trim();
  if (!trimmed) return undefined;
  await context.secrets.store(SECRET_KEY, trimmed);
  return trimmed;
}}

function activate(context) {{
  const onDidChange = new vscode.EventEmitter();

  context.subscriptions.push(
    onDidChange,
    vscode.commands.registerCommand(SET_TOKEN_CMD, async () => {{
      const t = await promptForToken(context);
      if (t) {{
        vscode.window.showInformationMessage(`${{SERVER_LABEL}}: {svc.credential_label.lower()} saved.`);
        onDidChange.fire();
      }}
    }}),
    vscode.commands.registerCommand(CLEAR_TOKEN_CMD, async () => {{
      await context.secrets.delete(SECRET_KEY);
    vscode.window.showInformationMessage(`${{SERVER_LABEL}}: {svc.credential_label.lower()} cleared.`);
      onDidChange.fire();
    }}),
    context.secrets.onDidChange((e) => {{
      if (e.key === SECRET_KEY) onDidChange.fire();
    }}),
    vscode.lm.registerMcpServerDefinitionProvider(PROVIDER_ID, {{
      onDidChangeMcpServerDefinitions: onDidChange.event,
      provideMcpServerDefinitions: () => [
        new vscode.McpHttpServerDefinition(SERVER_LABEL, vscode.Uri.parse(SERVER_URL)),
      ],
      resolveMcpServerDefinition: async (server) => {{
        if (!server?.uri || server.uri.toString() !== SERVER_URL) {{
          throw new Error("Unexpected MCP server endpoint.");
        }}
        let token = await readToken(context);
        if (!token) token = await promptForToken(context);
        if (!token) {{
          throw new Error(
                        `${{SERVER_LABEL}} needs an Ace Data Cloud {svc.credential_label.lower()}. ` +
                            `Run "${{SERVER_LABEL}}: Set Ace Data Cloud {svc.credential_label}" from the command palette.`
          );
        }}
        return new vscode.McpHttpServerDefinition(server.label, server.uri, {{
          Authorization: `Bearer ${{token}}`,
        }});
      }},
    }})
  );
}}

function deactivate() {{}}

module.exports = {{ activate, deactivate }};
"""


LOCALIZED = {"suno", "seedance", "happyhorse", "openai", "nanobanana"}
APPLICATION_IMAGE = "https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png"
FIRST_TOOL = {
    "acedatacloud": "acedatacloud_get_usage_guide",
    "face": "face_get_usage_guide",
    "midjourney": "midjourney_list_actions",
    "luma": "luma_list_aspect_ratios",
    "serp": "serp_list_search_types",
    "shorturl": "shorturl_get_usage_guide",
    "openai": "gpt_image_list_models",
    "qwen-image": "qwen_image_list_models",
}
GPT_IMAGE_REFERENCE = {
    "gpt_image_generate": "Start an image generation task.",
    "gpt_image_edit": "Edit a reference image.",
    "gpt_image_get_task": "Check a task by ID or trace ID.",
    "gpt_image_list_tasks": "List existing image tasks.",
    "gpt_image_list_models": "List supported image models.",
}


def registered_tools(svc: Service) -> dict[str, str]:
    if svc.alias == "openai":
        return GPT_IMAGE_REFERENCE.copy()
    account_examples = {
        "acedatacloud_get_usage_guide",
        "acedatacloud_list_model_catalog",
        "acedatacloud_list_announcements",
    }
    result = {}
    for path in sorted((ROOT / svc.alias / "tools").rglob("*.py")):
        for node in ast.parse(path.read_text()).body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if not any(
                isinstance(d, ast.Call) and ast.unparse(d.func) == "mcp.tool"
                for d in node.decorator_list
            ):
                continue
            if svc.alias == "acedatacloud" and node.name not in account_examples:
                continue
            description = (ast.get_docstring(node) or "").split("\n", 1)[0].strip()
            if not description:
                raise ValueError(f"Missing tool description: {svc.alias}/{node.name}")
            result[node.name] = description.replace("|", r"\|")
    if svc.alias == "acedatacloud":
        # The full account snapshot includes permission-scoped and dynamically registered tools.
        if result.keys() != account_examples:
            raise ValueError("Account setup tool is no longer registered")
    if not result:
        raise ValueError(f"No tool registrations for {svc.alias}")
    return result


def manual_config(svc: Service) -> str:
    account = svc.token_env == "ACEDATACLOUD_PLATFORM_TOKEN"
    input_id = "acedatacloud_platform_token" if account else "acedatacloud_api_token"
    config = {
        "servers": {
            svc.alias: {
                "type": "http",
                "url": svc.hosted_url,
                "headers": {"Authorization": "Bearer ${input:" + input_id + "}"},
            }
        },
        "inputs": [
            {
                "type": "promptString",
                "id": input_id,
                "description": "Ace Data Cloud " + svc.credential_label,
                "password": True,
            }
        ],
    }
    return json.dumps(config, indent=2)


def render_readme(svc: Service, *, chinese: bool = False) -> str:
    if svc.status == "retired":
        return (
            f"# {svc.display_name}\n\nThis service is retired. Disable the extension in VS Code and remove its "
            "entry from any manual MCP configuration. For new video workflows, choose "
            "[Veo MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-veo) or "
            "[Seedance MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-seedance).\n"
        )
    account = svc.token_env == "ACEDATACLOUD_PLATFORM_TOKEN"
    tools = registered_tools(svc)
    first = FIRST_TOOL.get(svc.alias, svc.alias + "_list_models")
    if first not in tools:
        raise ValueError(f"First-use tool absent in {svc.alias}: {first}")
    listing = f"https://marketplace.visualstudio.com/items?itemName={svc.publisher}.{svc.ext_name}"
    label = svc.credential_label
    screen = (
        "https://raw.githubusercontent.com/AceDataCloud/MCPs/053b120bf8575a45ffd954fc71503dd8cbb4aeb7/acedatacloud/vscode/assets/platform-tokens.png"
        if account
        else APPLICATION_IMAGE
    )
    install = f"Install [{svc.display_name}]({listing}) from publisher **{svc.publisher}** in VS Code 1.101 or later."
    if not svc.marketplace_listed:
        install = "In VS Code 1.101 or later, use **Extensions: Install from VSIX…** with the author package."
    get_key = (
        f"Sign in to [Account Tokens]({svc.credential_url}). Choose **Create**, then copy the account token."
        if account
        else f"Open [Applications]({svc.credential_url}) and sign in. On **General application**, "
        "choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**."
    )
    first_use = (
        f"In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **{svc.display_name}**, "
        f"and ask: “Call `{first}`.” " + tools[first]
    )
    if chinese:
        translations = json.loads(
            (ROOT / "scripts/vscode_tool_descriptions.zh-CN.json").read_text()
        )
        tools = {name: translations[name] for name in tools}
        install = f"在 VS Code 1.101 或更高版本中，从发布者 **{svc.publisher}** 安装 [{svc.display_name}]({listing})。"
        get_key = (
            f"登录[我的应用]({svc.credential_url})，打开通用应用。没有密钥时先创建 API Key，再点图中 **① 复制**。"
            "如需独立密钥，点 **② 管理密钥 → 创建**。"
        )
        first_use = f"在 **Chat → Agent** 中选择支持工具的模型，打开 **Configure Tools**，启用 **{svc.display_name}**，请它只调用 `{first}` 查看支持的模型。"
    localized_intro = {
        "suno": "在 VS Code Chat 中生成歌曲、处理音轨并查询已有任务。",
        "seedance": "从文字或参考素材生成视频，并查询原任务的结果。",
        "happyhorse": "在 VS Code 中生成、编辑视频并查询已有任务。",
        "openai": "使用 GPT Image 生成和编辑图像，并查询原任务。",
        "nanobanana": "在 VS Code Chat 中生成和编辑图像。",
    }
    lines = [
        f"# {svc.display_name}",
        "",
        localized_intro[svc.alias] if chinese else svc.tagline,
        "",
    ]
    if svc.alias in LOCALIZED:
        other = ("English", "README.md") if chinese else ("简体中文", "README.zh-CN.md")
        lines += [f"[{other[0]}]({svc.repo_url}/blob/main/vscode/{other[1]})", ""]
    lines += [
        "## 安装与使用" if chinese else "## Setup",
        "",
        "1. " + install,
        "2. " + get_key,
        "",
        f"   ![{'Create and copy an account token' if account else 'Copy the masked application key or open Manage Keys'}]({screen})",
        "",
    ]
    command = f"{svc.display_name}: Set Ace Data Cloud {label}"
    lines += [
        f"3. 从命令面板运行 **{command}**，粘贴裸 Key；VS Code 使用 SecretStorage 保存。"
        if chinese
        else f"3. In the Command Palette, run **{command}** and paste the raw {label.lower()}. VS Code stores it in SecretStorage.",
        "4. " + first_use,
        "",
    ]
    if svc.domain in {"image", "video", "music", "audio"}:
        lines += [
            "生成前核对价格。提交一次后保存原任务 ID，用它查询结果。"
            if chinese
            else "Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.",
            "",
        ]
    if svc.docs_url:
        lines += [
            f"[{'服务指南与用量说明' if chinese else svc.docs_label}]({svc.docs_url})",
            "",
        ]
    lines += ["## 工具" if chinese else "## Tools", ""]
    if account:
        lines += [
            "These read-only examples are available with basic access. With the required account permissions, "
            "you can also read your profile (`acedatacloud_get_user_info`), list or create applications "
            "(`acedatacloud_list_applications`, `acedatacloud_create_application`), and look up orders "
            "(`acedatacloud_list_orders`). "
            f"[Full registered tool list]({svc.repo_url}/blob/main/tests/snapshots/tools_list.json).",
            "",
        ]
    long = len(tools) > 18
    if long:
        lines += [
            (f"先使用 `{first}`。" if chinese else f"Start with `{first}`."),
            "",
            "<details>",
            (
                f"<summary>全部 {len(tools)} 个工具</summary>"
                if chinese
                else f"<summary>All {len(tools)} tools</summary>"
            ),
            "",
        ]
    lines += ["| 工具 | 用途 |" if chinese else "| Tool | Purpose |", "|---|---|"]
    lines += [f"| `{name}` | {tools[name]} |" for name in sorted(tools)]
    if long:
        lines += ["", "</details>"]
    lines += [
        "",
        "### 手动配置 `mcp.json`" if chinese else "### Alternative: manual `mcp.json`",
        "",
        "使用 **MCP: Open User Configuration** 或工作区中的 `.vscode/mcp.json`。同一服务只注册一次。"
        if chinese
        else "Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.",
        "",
        "```json",
        manual_config(svc),
        "```",
        "",
    ]
    return render_marketing_readme("\n".join(lines), svc.alias, "vscode")


VSCODEIGNORE = """.vscode/**
.vscode-test/**
node_modules/**
*.vsix
.git/**
.gitignore
.eslintrc.json
.prettierrc
**/*.map
**/tsconfig.json
**/.editorconfig
"""


def write_if_changed(path: Path, content: str, *, dry_run: bool) -> bool:
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    if existing == content:
        return False
    if not dry_run:
        path.write_text(content, encoding="utf-8")
    return True


def process(svc: Service, *, dry_run: bool) -> list[str]:
    changes: list[str] = []
    vscode_dir = ROOT / svc.alias / "vscode"
    vscode_dir.mkdir(parents=True, exist_ok=True)

    if svc.status == "retired":
        readme = vscode_dir / "README.md"
        return (
            [str(readme.relative_to(ROOT))]
            if write_if_changed(readme, render_readme(svc), dry_run=dry_run)
            else []
        )
    pkg_text = render_package_json(svc)
    ext_text = render_extension_js(svc)
    readme_text = render_readme(svc)

    if write_if_changed(vscode_dir / "package.json", pkg_text, dry_run=dry_run):
        changes.append(f"  {svc.alias}/vscode/package.json")
    if write_if_changed(vscode_dir / "extension.js", ext_text, dry_run=dry_run):
        changes.append(f"  {svc.alias}/vscode/extension.js")
    if write_if_changed(vscode_dir / "README.md", readme_text, dry_run=dry_run):
        changes.append(f"  {svc.alias}/vscode/README.md")
    if svc.alias in LOCALIZED and write_if_changed(
        vscode_dir / "README.zh-CN.md",
        render_readme(svc, chinese=True),
        dry_run=dry_run,
    ):
        changes.append(f"  {svc.alias}/vscode/README.zh-CN.md")
    if write_if_changed(vscode_dir / ".vscodeignore", VSCODEIGNORE, dry_run=dry_run):
        changes.append(f"  {svc.alias}/vscode/.vscodeignore")
    return changes


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", help="Comma-separated service aliases to regenerate.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run", action="store_true", help="Don't write; just list changes."
    )
    mode.add_argument(
        "--check",
        action="store_true",
        help="Fail if VS Code README documentation links differ from the catalog.",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    selected: set[str] | None = None
    if args.only:
        selected = {s.strip() for s in args.only.split(",") if s.strip()}

    services = load_services()
    if args.check:
        stale = [
            change
            for svc in services
            if not selected or svc.alias in selected
            for change in process(svc, dry_run=True)
        ]
        if stale:
            print("Stale VS Code files:\n" + "\n".join(stale), file=sys.stderr)
        return int(bool(stale))

    total_changes = 0
    for svc in services:
        if selected and svc.alias not in selected:
            continue
        changes = process(svc, dry_run=args.dry_run)
        if changes:
            total_changes += len(changes)
            print(
                f"[{svc.alias}] {len(changes)} file(s) {'would change' if args.dry_run else 'updated'}:"
            )
            for c in changes:
                print(c)
        else:
            print(f"[{svc.alias}] up-to-date")

    print()
    verb = "would change" if args.dry_run else "changed"
    print(
        f"{total_changes} file(s) {verb} across {len(services) if selected is None else len(selected)} service(s)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
