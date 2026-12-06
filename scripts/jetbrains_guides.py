"""Render the customer guides and Marketplace description for each JetBrains UI."""

import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

from marketing_readmes import render, render_jetbrains_description
from mcp_catalog import documentation_target
from token_onboarding import token_guide

ROOT = Path(__file__).resolve().parents[1]
ASSISTANTS = json.loads(
    (ROOT / "scripts/jetbrains_templates/assistant_services.json").read_text()
)
MCP_HELP = (
    "https://www.jetbrains.com/help/ai-assistant/mcp.html#connect-to-an-mcp-server"
)
APPS = "https://platform.acedata.cloud/console/applications"
ACCOUNT = "https://platform.acedata.cloud/console/platform-tokens"
PRICE = "https://platform.acedata.cloud/models"
IMAGE = "https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png"

NATIVE_PROMPTS = {
    "image": "A blue ceramic cup on a white table in soft daylight.",
    "video": "A paper boat drifts across a pond as the camera pans slowly.",
    "music": "A gentle acoustic melody with fingerpicked guitar.",
}
MEDIA_EN = {"image": "images", "video": "videos", "music": "music"}
MEDIA_ZH = {"image": "图片", "video": "视频", "music": "音乐"}


def mcp_steps(settings, account, native, zh):
    """These steps are shared by the package README and its Marketplace card."""
    target = ACCOUNT if account else APPS
    if zh:
        key = (
            f"在 [Account Tokens]({target}) 创建或复制有相应读取权限的 `platform-` 账号管理令牌"
            if account
            else f"登录 [Applications]({target})，在 **General application** 复制有本服务权限的应用 Key。若尚无 Key，先创建"
        )
        tab = "，选择 **AI Assistant MCP (optional)** 页签" if native else ""
        return [
            f"打开 **Settings → Tools → {settings}**{tab}。{key}。",
            "把原始值粘到 **API Token**，点 **Apply** 保存，再点 **Copy HTTP Config**。复制的配置包含凭据，请仅在自己的 IDE 中使用。",
            "打开 **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**，点 **Add**，选 **HTTP**，粘贴配置并保存。确认服务器已连接，在 AI Assistant 聊天中调用下面的工具。",
        ]
    key = (
        f"Create or copy a `platform-` management token with the required read permissions in [Account Tokens]({target})."
        if account
        else f"Sign in to [Applications]({target}) and copy an application key with access to this service from **General application**. Create a key if the card has none."
    )
    tab = " and select the **AI Assistant MCP (optional)** tab" if native else ""
    return [
        f"Open **Settings → Tools → {settings}**{tab}. {key}",
        "Paste the raw value in **API Token**, click **Apply** to save it, then click **Copy HTTP Config**. The copied configuration contains your credential. Keep it in your personal IDE settings.",
        "Open **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**, click **Add**, select **HTTP**, paste the configuration and save. Check that the server connects, then call the tool below in AI Assistant chat.",
    ]


def numbered(steps):
    return "\n".join(f"{i}. {line}" for i, line in enumerate(steps, 1))


def inline_html(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\[([^\]]+)\]\((https://[^)]+)\)", r'<a href="\2">\1</a>', text)


def finish_task(tool, arg, zh):
    if zh:
        return f"如果只返回 `task_id` 或仍在处理，保存该值，调用 `{tool}`，将原值传给 `{arg}`。等待终态后打开结果。超时后继续查询原 ID。失败时保留错误和 ID。"
    return f"If the response contains only a `task_id` or is pending, save it and call `{tool}` with that value in `{arg}`. On timeout, query the original ID again. Open the final output on success and keep the error and ID on failure."


def assistant_example(item, account, zh):
    args = json.dumps(item["args"], ensure_ascii=False)
    read = item["discover"]
    if zh:
        lead = (
            f"先请 AI Assistant 调用 `{read}`，确认服务器能响应。此步不发起收费操作。"
        )
        action = (
            "使用自己的账号读取余额"
            if account
            else "确认服务权限和当前价格后，只提交一次"
        )
        example = (
            f"{action}。请用 `{item['tool']}`，参数为 `{args}`。{item['result_zh']}"
        )
    else:
        lead = f"First ask AI Assistant to call `{read}` to confirm the server responds without starting a billable operation."
        action = (
            "Read your own account balance"
            if account
            else "After checking service access and current pricing, submit once"
        )
        example = f"{action}. Ask AI Assistant to call `{item['tool']}` with `{args}`. {item['result']}"
    parts = [lead, example]
    if item.get("task"):
        parts.append(finish_task(item["task"], item["task_arg"], zh))
    return "\n\n".join(parts)


def native_steps(native, settings, zh):
    brand, kind = native["brand"], native["kind"]
    sample = NATIVE_PROMPTS[kind]
    if zh:
        return [
            f"打开 **Settings → Tools → {settings} → {brand}**。点 **Get API key**，将有本服务权限的应用 Key 粘到 **Application API Key**。这个页签关闭时会清除内存中的 Key。",
            "点 **List models** 查看支持的型号，点 **Current pricing** 核价，把所选型号填入 **Model (choose explicitly)**。",
            f"在 **Prompt** 输入 `{sample}`，点 **Generate {kind}**。确认接受一次请求的费用后点 **Submit once**。",
            f"成功后打开返回的{MEDIA_ZH[kind]}。如果返回任务 ID，保留该值，在 **Existing task ID** 输入或确认原值，再点 **Check existing task**。若仍在处理，继续查原 ID。",
        ]
    return [
        f"Open **Settings → Tools → {settings} → {brand}**. Click **Get API key** and paste your service-enabled application key into **Application API Key**. Closing this settings page clears the native panel’s key from memory.",
        "Click **List models** to see the available identifiers. Open **Current pricing**, then enter your chosen ID under **Model (choose explicitly)**.",
        f"Under **Prompt**, try `{sample}`. Click **Generate {kind}**, then **Submit once** when you accept the charge for one request.",
        "Open the finished result. If the service returns a task ID, keep it, enter or confirm it under **Existing task ID** and click **Check existing task**. For a pending result or timeout, check the same ID again.",
    ]


def local_setup(package, zh):
    if zh:
        return f"若需要本地运行，先安装 [uv](https://docs.astral.sh/uv/)，确认 IDE 能找到 `uvx`。在配置页保存凭据后，点 **Copy STDIO Config**。在 AI Assistant 的 **Add** 对话框选 **STDIO** 并粘贴。该配置启动 `{package}`。两种连接方式选一种即可。"
    return f"For a local server, install [uv](https://docs.astral.sh/uv/) and make `uvx` available to the IDE. After saving the credential, click **Copy STDIO Config**. In AI Assistant’s **Add** dialog select **STDIO** and paste the configuration to launch `{package}`. Choose one transport per server."


def render_plugin(directory, catalog, rules, native=None, descriptor_text=None):
    project = directory.parent
    repo_url = re.search(
        r"^pluginRepositoryUrl = (https://github\.com/[^\s]+)$",
        (directory / "gradle.properties").read_text(),
        re.M,
    )[1]
    alias = native["alias"] if native else project.name
    descriptor = directory / "src/main/resources/META-INF/plugin.xml"
    text = descriptor_text if descriptor_text is not None else descriptor.read_text()
    xml = ET.fromstring(text)
    title = xml.findtext("name")
    settings = xml.find(".//applicationConfigurable").attrib["displayName"]
    if catalog[alias]["status"] == "retired":
        yield from retired(directory, text)
        return
    account = alias == "acedatacloud"
    docs, _ = documentation_target(catalog[alias])
    package = (
        native["pypi"]
        if native
        else re.search(
            r'^name\s*=\s*"([^"]+)"', (project / "pyproject.toml").read_text(), re.M
        )[1]
    )
    entry = native if native else ASSISTANTS[alias]
    listing = (
        entry.get("listing")
        or entry.get("pending_listing")
        or "https://plugins.jetbrains.com/search?search=" + quote(title)
    )
    if native:
        brand = native["brand"]
        intro = f"Generate {MEDIA_EN[native['kind']]} with {brand} and retrieve the finished result in your JetBrains IDE."
        intro_zh = f"在 JetBrains IDE 中用 {brand} 生成{MEDIA_ZH[native['kind']]}并查询最终结果。"
        attribution = (
            f"Ace Data Cloud publishes and supports this plugin. {native['model_provider']} develops the {brand} models."
            if native.get("model_provider")
            else f"Published by Ace Data Cloud as an independent integration with {brand}."
        )
        intro_zh += (
            f" 插件由 Ace Data Cloud 发布和维护，{native['model_provider']} 开发 {brand} 模型。"
            if native.get("model_provider")
            else " 插件由 Ace Data Cloud 独立提供。"
        )
        steps = native_steps(native, settings, False)
        extra = "For AI Assistant, open the optional MCP tab, paste the raw key in <b>API Token</b>, click <b>Apply</b>, then <b>Copy HTTP Config</b>. In <b>Settings → Tools → AI Assistant → Model Context Protocol (MCP)</b>, click <b>Add</b>, select <b>HTTP</b> and paste the configuration."
    else:
        item = ASSISTANTS[alias]
        intro, intro_zh = item["en"], item["zh"]
        attribution = "Published by Ace Data Cloud."
        steps = mcp_steps(settings, account, False, False)
        extra = inline_html(assistant_example(item, account, False)).replace(
            "\n\n", "</p><p>"
        )

    instructions = "\n".join(f"<li>{inline_html(line)}</li>" for line in steps)
    desc = f'''<p>{html.escape(intro)}</p>
<ol>
{instructions}
</ol>
<p>{extra}</p>
<p>{html.escape(attribution)} <a href="{docs}">Service documentation</a></p>'''
    updated = re.sub(
        r"(<description>\s*<!\[CDATA\[).*?(\]\]>\s*</description>)",
        lambda m: m[1] + "\n" + desc + m[2],
        text,
        count=1,
        flags=re.S,
    )
    yield descriptor, render_jetbrains_description(updated, alias, rules)

    for zh in (False, True):
        lang = "[English](README.md)" if zh else "[中文上手](README.zh-CN.md)"
        if zh:
            install = f"在 **Settings → Plugins → Marketplace** 搜索 **{title}**，核对发布者 Ace Data Cloud。[市场查询]({listing})。若未显示当前兼容版本，可在齿轮菜单用 **Install Plugin from Disk** 安装从可信来源取得的该插件 ZIP。"
            helper = "连接 AI Assistant（HTTP）"
            token = (
                f"在 [Account Tokens]({ACCOUNT}) 创建或复制 `platform-` 管理令牌，按需授予读取权限，可在同一页面撤销。"
                if account
                else f"登录 [Applications]({APPS})，复制 **General application** 的应用 Key。如果还没有 Key，请先创建。通过 **Manage Keys → Create** 可以另建专用 Key，检查有效期、用量上限和 **Allowed APIs**，以及[当前价格]({PRICE})。\n\n![在应用卡片复制 Key 或管理凭据]({IMAGE})"
            )
            troubleshooting = "工具列表为空时，检查 AI Assistant 中服务器状态并刷新工具。401 时检查凭据和过期时间。403 时检查该凭据的服务权限。连接配置含凭据，请勿提交到项目或分享。"
        else:
            install = f"Search for **{title}** under **Settings → Plugins → Marketplace** and check the publisher, Ace Data Cloud. [Marketplace lookup]({listing}). If your IDE offers no compatible release, use the gear menu’s **Install Plugin from Disk** with a trusted ZIP for this plugin."
            helper = "Connect AI Assistant over HTTP"
            token = (
                "<!-- BEGIN TOKEN ONBOARDING -->\n"
                + token_guide(alias)
                + "<!-- END TOKEN ONBOARDING -->"
            )
            troubleshooting = "If tools are missing, check the server status in AI Assistant and refresh its tools. For a 401, check the credential and its expiry. For a 403, check service permissions. Keep configurations containing credentials out of shared projects and screenshots."
        components = [
            f"# {title}",
            lang,
            intro_zh if zh else intro + " " + attribution,
            "## 安装" if zh else "## Install",
            install,
        ]
        if native:
            components.extend(
                [
                    "## 用原生面板完成第一次请求"
                    if zh
                    else "## First request in the native panel",
                    "下面的操作使用服务页签。较旧的版本若只显示 MCP 配置，请使用下方 AI Assistant 步骤。"
                    if zh
                    else "Use the service tab for these steps. If an older installation only shows MCP configuration, follow the AI Assistant steps below.",
                    numbered(native_steps(native, settings, zh)),
                    f'`{native["generate_tool"]}` · `{native["task_tool"]}({native["task_arg"]}="TASK_ID")`',
                ]
            )
        components += [
            f"## {helper}",
            numbered(mcp_steps(settings, account, native, zh)),
        ]
        if native:
            model = native["model_tool"]
            if model.startswith("@schema:"):
                tool = model.removeprefix("@schema:")
                probe = (
                    f"在工具列表中查看 `{tool}` 的模型参数"
                    if zh
                    else f"Inspect the model parameter on `{tool}`"
                )
            else:
                probe = f"调用 `{model}`" if zh else f"Call `{model}`"
            components.append(
                probe + ("，查看支持的型号。" if zh else " to see supported models.")
            )
        else:
            components += [
                "## 第一次调用" if zh else "## First use in chat",
                assistant_example(item, account, zh),
            ]
        components += [
            "### 本地 STDIO 连接" if zh else "### Local STDIO connection",
            local_setup(package, zh),
            "## 凭据和排错" if zh else "## Credentials and troubleshooting",
            token,
            troubleshooting,
        ]
        if native:
            components += [
                (
                    "JetBrains 官方参考图（示例界面）"
                    if zh
                    else "JetBrains installation and MCP dialog examples"
                ),
                "![Marketplace](_assets/marketplace-official.png) · [JetBrains Plugins](https://www.jetbrains.com/help/idea/managing-plugins.html)\n\n![MCP](_assets/mcp-http-official.png) · [JetBrains MCP]("
                + MCP_HELP
                + ")",
            ]
        components += [
            f"[{'插件源码' if zh else 'Plugin source'}]({repo_url}) · [PyPI](https://pypi.org/project/{package}/)",
            f"[{'服务说明' if zh else 'Service documentation'}]({docs}) · [{'服务工具与配置' if zh else 'Server tools and configuration'}](../README.md) · [JetBrains MCP]({MCP_HELP})",
            "MIT",
        ]
        yield (
            directory / ("README.zh-CN.md" if zh else "README.md"),
            render(
                "\n\n".join(components) + "\n",
                alias,
                "jetbrains_marketplace",
                rules,
                catalog,
            ),
        )


def retired(directory, text):
    title = "Sora MCP"
    en = "Ace Data Cloud has retired this integration and its hosted endpoint. Keep any previously downloaded media. Existing task IDs belong to the original service. For a new video, choose a supported video service and check its inputs and pricing."
    zh = "Ace Data Cloud 已停用该集成及其托管端点。请保留已下载的作品。旧任务 ID 仅适用于原服务。新的视频任务可选择在用服务，请先核对所需输入及价格。"
    docs = "https://platform.acedata.cloud/documents/seedance-mcp"
    desc = f'<p>{en}</p><p><a href="{docs}">Seedance guide</a></p>'
    yield (
        directory / "src/main/resources/META-INF/plugin.xml",
        re.sub(
            r"(<description>\s*<!\[CDATA\[).*?(\]\]>\s*</description>)",
            lambda m: m[1] + desc + m[2],
            text,
            count=1,
            flags=re.S,
        ),
    )
    yield (
        directory / "README.md",
        f"# {title} (retired)\n\n[简体中文](README.zh-CN.md)\n\n{en}\n\n[Historical integration](../README.md) · [Seedance guide]({docs})\n",
    )
    yield (
        directory / "README.zh-CN.md",
        f"# {title}（已退役）\n\n[English](README.md)\n\n{zh}\n\n[历史集成](../README.md) · [Seedance 服务说明]({docs})\n",
    )
