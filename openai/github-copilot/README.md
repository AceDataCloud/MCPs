# GPT Image

![GPT Image](assets/icon.png)

Generate or edit images with GPT Image and retrieve results by the original task ID. [简体中文](README.zh-CN.md)

## Local repository workflow

Validate a UI icon before bundling it into a theme or icon set. The [runnable example](skills/gpt-image/SKILL.md#offline-repository-workflow) uses local files and works without an account or network.

## Install

```sh
copilot plugin marketplace add AceDataCloud/MCPs
copilot plugin install gpt-image@acedatacloud
```

Install Python 3.10+ and [uv](https://docs.astral.sh/uv/). Set your application key as `ACEDATACLOUD_GPT_IMAGE_API_TOKEN` in the shell that starts Copilot. The plugin runs the published `mcp-openai-pro==2026.12.6.6` MCP with a service-specific tool list. The metadata tool `openai_list_image_models` displays options. Requested processing sends the selected input to Ace Data Cloud and may spend credits. [Application keys](https://platform.acedata.cloud/console/applications) · [Pricing](https://platform.acedata.cloud/models) · [Privacy](https://platform.acedata.cloud/privacy)

## Use in Copilot

For an edit, start with the supplied image and describe the change. For a new image, select supported dimensions and quality from the tool schema. Return the image for the selected task. [Skill and tools](skills/gpt-image/SKILL.md)

## Existing installations

Run `copilot plugin uninstall gpt-image-by-ace-data-cloud@ace-data-cloud` before installing this version. The service-specific environment key remains the same. Check `copilot mcp list` for one `ace-gpt-image` connection.

Maintained by Ace Data Cloud. [Releases](https://github.com/AceDataCloud/OpenAIMCP/releases) · [Support](mailto:support@acedata.cloud)
