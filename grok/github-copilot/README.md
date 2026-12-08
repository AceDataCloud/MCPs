# Grok Video

![Grok Video](assets/icon.png)

Create Grok Video clips from text or a reference image and look up an existing video task. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install grok-video@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_GROK_VIDEO_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-grok==2026.12.6.4` MCP with a service-specific tool list. The metadata tool `grok_list_actions` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Choose text-to-video or image-to-video based on the input. Keep the image URL separate from the motion description. Check the original video task for the resulting clip. [Skill and tools](skills/grok-video/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/GrokMCP/releases) · [Support](mailto:support@acedata.cloud)
