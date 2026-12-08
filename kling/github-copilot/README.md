# Kling

![Kling](assets/icon.png)

Generate Kling video from text, images or storyboards, extend an existing clip and check its task. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install kling@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_KLING_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-kling==2026.12.6.3` MCP with a service-specific tool list. The metadata tool `kling_list_actions` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Select the action for one clip, an extension or a storyboard. Keep shot order for storyboards and the original clip reference for extensions. Retrieve the returned clip using its task ID. [Skill and tools](skills/kling/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/KlingMCP/releases) · [Support](mailto:support@acedata.cloud)
