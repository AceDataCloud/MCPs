# Wan

![Wan](assets/icon.png)

Create Wan video and check original task results for media-pipeline fixtures. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install wan@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_WAN_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-wan==2026.12.6.4` MCP with a service-specific tool list. The metadata tool `wan_list_resolutions` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Choose a supported resolution before submitting a prompt or starting frame. For a pipeline fixture, use the completed video and verify media properties locally before adding assertions. [Skill and tools](skills/wan-fixture-review/SKILL.md)

## Existing installations

Run `copilot plugin uninstall wan-by-ace-data-cloud@ace-data-cloud` before installing this version. The service-specific environment key remains the same. Check `copilot mcp list` for one `ace-wan` connection.
The old fixture plugin exposed lookup and metadata only. The new package also exposes the generation tools listed in the skill.

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/WanMCP/releases) · [Support](mailto:support@acedata.cloud)
