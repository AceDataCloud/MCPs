# HappyHorse

![HappyHorse](assets/icon.png)

Create HappyHorse video from a prompt or source image and retrieve the original clip. [简体中文](README.zh-CN.md)

## Looping video regression check

Measure first/last frame color differences in a short local loop fixture. [Run the two local examples](skills/happyhorse-video/SKILL.md). Python and FFmpeg are sufficient for the fixture workflow.

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install happyhorse@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_HAPPYHORSE_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-happyhorse==2026.12.6.5` MCP with a service-specific tool list. The metadata tool `happyhorse_list_models` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Select the image workflow for an existing still frame. Describe subject motion and camera movement, then keep the returned video task ID for delivery. [Skill and tools](skills/happyhorse-video/SKILL.md)

## Existing installations

Run `copilot plugin uninstall happyhorse-by-ace-data-cloud@ace-data-cloud` before installing this version. The service-specific environment key remains the same. Check `copilot mcp list` for one `ace-happyhorse` connection.

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/HappyHorseMCP/releases) · [Support](mailto:support@acedata.cloud)
