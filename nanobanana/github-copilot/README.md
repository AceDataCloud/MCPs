# Nano Banana

![Nano Banana](assets/icon.png)

Create Nano Banana images and edit them using reference images and text instructions. [简体中文](README.zh-CN.md)

## Local repository workflow

Review whether an image edit altered protected parts of a UI asset. The [runnable example](skills/nano-banana-image/SKILL.md#offline-repository-workflow) uses local files and works without an account or network.

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install nano-banana@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_NANO_BANANA_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-nanobanana-pro==2026.12.6.4` MCP with a service-specific tool list. The metadata tool `nanobanana_list_models` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Choose generation for a new image or editing when the user supplies references. Preserve reference ordering and identify which elements should change or remain fixed. [Skill and tools](skills/nano-banana-image/SKILL.md)

## Existing installations

Run `copilot plugin uninstall nano-banana-by-ace-data-cloud@ace-data-cloud` before installing this version. The service-specific environment key remains the same. Check `copilot mcp list` for one `ace-nano-banana` connection.

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/NanoBananaMCP/releases) · [Support](mailto:support@acedata.cloud)
