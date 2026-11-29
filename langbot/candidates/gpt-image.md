<img src="https://raw.githubusercontent.com/AceDataCloud/GPTImageDify/main/_assets/icon.png" alt="GPT Image" width="64" height="64" />

## GPT Image

Generate or edit images with GPT Image models, retrieve the original task, and inspect supported models.

1. Open [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) and copy an application key with access to GPT Image. If you use a General application, initialize it first if needed. Allow the image generation or editing operation you need and the image task API for looking up results.
2. In a self-hosted LangBot workspace with stdio MCP and Box Runtime available, open **Plugin Management → MCP Management → Add → Add MCP Server**. Select **Local (stdio)**. Use `uvx` as the command and add the three arguments `mcp-openai-pro==2026.11.28.2`, `--profile` and `gpt-image` in order. The Box environment needs the command on its PATH and package access for the first run.
3. Set `ACEDATACLOUD_API_TOKEN` to the raw key in the private environment field. Use **Test**, save the connection and bind it to a built-in Agent pipeline with tool use enabled.
4. Start with `gpt_image_list_models`. The server also exposes `gpt_image_generate`, `gpt_image_edit`, `gpt_image_get_task` and `gpt_image_list_tasks`. Generation and editing use credits. Check [current service pricing](https://platform.acedata.cloud/models?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) first. Save the original task ID and use `gpt_image_get_task` to check progress and get the result.

The published [GPT Image Registry identity](https://registry.modelcontextprotocol.io/?q=io.github.AceDataCloud%2Fmcp-gpt-image) provides this stdio profile. LangBot Space requires a public HTTPS MCP server for creator submissions. A Space entry for this profile depends on a hosted endpoint exposing the same five tools.

[Source and usage](https://github.com/AceDataCloud/OpenAIMCP/blob/main/GPT_IMAGE.md) · [Support](https://github.com/AceDataCloud/OpenAIMCP/issues) · [Privacy](https://platform.acedata.cloud/privacy)
