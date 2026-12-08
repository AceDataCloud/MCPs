# Fish Audio

![Fish Audio](assets/icon.png)

Synthesize narration with Fish Audio and retrieve the result of an existing speech task. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install fish-audio@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_FISH_AUDIO_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-fish==2026.12.6.4` MCP with a service-specific tool list. The metadata tool `fish_get_usage_guide` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Check which voice and output format the narration needs. Use the saved voice ID where supplied and keep the transcript unchanged. Look up an existing task when the user needs its audio again. [Skill and tools](skills/fish-audio/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/FishMCP/releases) · [Support](mailto:support@acedata.cloud)
