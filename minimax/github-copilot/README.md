# MiniMax

![MiniMax](assets/icon.png)

Generate MiniMax video from text, reference images or audio and retrieve the original task result. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install minimax@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_MINIMAX_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-minimax==2026.12.6.3` MCP with a service-specific tool list. The metadata tool `minimax_list_actions` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Choose the action for the available input. Keep image ordering or the supplied audio reference intact; inspect model options before setting the output properties. [Skill and tools](skills/minimax/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/MinimaxMCP/releases) · [Support](mailto:support@acedata.cloud)
