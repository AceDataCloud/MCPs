<img src="https://raw.githubusercontent.com/AceDataCloud/GPTImageDify/main/_assets/icon.png" alt="GPT Image" width="64" height="64" />

## GPT Image

Generate or edit images with GPT Image models, retrieve the original task, and inspect supported models.

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) and open **General Application**. Copy its API key and check that it allows the image generation or editing operation you need and the image task API.
2. In LangBot, open **Plugin Management → MCP Management → Add → Add MCP Server**. Select **Remote**, enter `https://gpt-image.mcp.acedata.cloud/mcp` and add a header named `Authorization` with the value `Bearer YOUR_ACE_APPLICATION_KEY`. If installing through Space, enter the raw key in the private Authorization field. LangBot supplies the Bearer prefix for that field.
3. Use **Test**, save the connection and bind it to a built-in Agent pipeline with tool use enabled.
4. Start with `gpt_image_list_models`. The server also exposes `gpt_image_generate`, `gpt_image_edit`, `gpt_image_get_task` and `gpt_image_list_tasks`. Generation and editing use credits. Check [current service pricing](https://platform.acedata.cloud/models?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) first. Save the original task ID and use `gpt_image_get_task` to check progress and get the result.

The [GPT Image MCP Registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.AceDataCloud%2Fmcp-gpt-image/versions/latest) lists the dedicated HTTPS endpoint and its stdio configuration.

[Source and usage](https://github.com/AceDataCloud/OpenAIMCP/blob/main/GPT_IMAGE.md) · [Support](https://github.com/AceDataCloud/OpenAIMCP/issues) · [Privacy](https://platform.acedata.cloud/privacy)
