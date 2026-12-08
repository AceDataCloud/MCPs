# Qwen Image

![Qwen Image](assets/icon.png)

Generate and edit Qwen Image assets from text or image references. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install qwen-image@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_QWEN_IMAGE_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-qwen-image==2026.12.6.3` MCP with a service-specific tool list. The metadata tool `qwen_image_list_models` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Inspect the available models and use the edit action for a source image. Keep any requested text spelling and composition explicit in the prompt. [Skill and tools](skills/qwen-image/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/QwenImageMCP/releases) · [Support](mailto:support@acedata.cloud)
