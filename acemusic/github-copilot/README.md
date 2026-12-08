# ACE Music

![ACE Music](assets/icon.png)

Generate ACE Music songs and lyrics, create covers or mashups, manage reference assets and retrieve original tasks. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install ace-music@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_ACEMUSIC_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-acemusic==2026.12.6.3` MCP with a service-specific tool list. The metadata tool `acemusic_get_capabilities` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Inspect the available actions before choosing a song, lyrics, cover or mashup workflow. Carry the original reference asset and task IDs between steps. When another result is already in progress, use its original task instead of resubmitting. [Skill and tools](skills/ace-music/SKILL.md)

## Existing installations

Run `copilot plugin uninstall ace-music-by-ace-data-cloud@ace-data-cloud` before installing this version. The service-specific environment key remains the same. Check `copilot mcp list` for one `ace-acemusic` connection.

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/AceMusicMCP/releases) · [Support](mailto:support@acedata.cloud)
