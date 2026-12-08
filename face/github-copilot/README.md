# Face Transform

![Face Transform](assets/icon.png)

Analyze or transform a supplied face image with landmark detection, portrait effects, face swap and cartoon rendering. [简体中文](README.zh-CN.md)

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install face-transform@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_FACE_TRANSFORM_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-face-transform==2026.12.6.3` MCP with a service-specific tool list. The metadata tool `face_get_usage_guide` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

Inspect the guide, then choose the single operation requested. Confirm the input image URL and any reference image. Return the resulting image link or landmark data that the selected operation actually reports. [Skill and tools](skills/face-transform/SKILL.md)

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/FaceTransformMCP/releases) · [Support](mailto:support@acedata.cloud)
