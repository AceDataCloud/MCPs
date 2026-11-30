# Changelog

## Dedicated GPT Image endpoint

- Uses the dedicated GPT Image server and its five `gpt_image_*` tools.
- Reuses the existing application key saved in VS Code. After updating, refresh the tool list and select the GPT Image tools you use.
- To check a previous image task, pass the same ID to `gpt_image_get_task` as `id`.

## 0.1.0

- Initial release of OpenAI MCP VS Code extension.
- Defaults to the hosted streamable-HTTP endpoint at `https://openai.mcp.acedata.cloud/mcp`.
- Prompts for your Ace Data Cloud API token on first use; stored in the OS secret store.
