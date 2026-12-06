# OpenAI MCP

[中文上手](README.zh-CN.md)

Use OpenAI chat, image, embedding and audio tools through Ace Data Cloud. Published by Ace Data Cloud.

## Install

Search for **OpenAI MCP** under **Settings → Plugins → Marketplace** and check the publisher, Ace Data Cloud. [Marketplace lookup](https://plugins.jetbrains.com/search?search=OpenAI%20MCP). If your IDE offers no compatible release, use the gear menu’s **Install Plugin from Disk** with a trusted ZIP for this plugin.

## Connect AI Assistant over HTTP

1. Open **Settings → Tools → OpenAI MCP**. Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) and copy an application key with access to this service from **General application**. Create a key if the card has none.
2. Paste the raw value in **API Token**, click **Apply** to save it, then click **Copy HTTP Config**. The copied configuration contains your credential. Keep it in your personal IDE settings.
3. Open **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**, click **Add**, select **HTTP**, paste the configuration and save. Check that the server connects, then call the tool below in AI Assistant chat.

## First use in chat

First ask AI Assistant to call `openai_list_chat_models` to confirm the server responds without starting a billable operation.

After checking service access and current pricing, submit once. Ask AI Assistant to call `openai_chat_completion` with `{"messages": [{"role": "user", "content": "Explain an API in one sentence."}]}`. Read the assistant’s reply.

### Local STDIO connection

For a local server, install [uv](https://docs.astral.sh/uv/) and make `uvx` available to the IDE. After saving the credential, click **Copy STDIO Config**. In AI Assistant’s **Add** dialog select **STDIO** and paste the configuration to launch `mcp-openai-pro`. Choose one transport per server.

## Credentials and troubleshooting

<!-- BEGIN TOKEN ONBOARDING -->
1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find **General application**. A general key can use the services available to your account; a dedicated application's key is limited to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
3. Copy the **API Key** from the General application card, or open **Keys / Manage Keys** to copy an existing key. Paste only the raw token into the client's API Key / API Token field or environment variable, without quotation marks, spaces, or `Bearer `. Only a manually configured HTTP `Authorization` header needs the `Bearer ` prefix. A `platform-...` account-management token cannot replace a generation API key.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Confirm the application's balance can cover your first request; any trial allowance is whatever your account currently displays. Task lookup does not grant permission to submit a generation. Never put the key in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance.

**Optional — separate integration key:** After setup, use **Keys / Manage Keys → Create** if you need an independently revocable key. Review **Expiration Time**, **Set Usage Limitation**, and **Allowed APIs**, then copy the new token from the key list. See the [detailed credential guide](https://platform.acedata.cloud/documents/platform-credential-create?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
<!-- END TOKEN ONBOARDING -->

If tools are missing, check the server status in AI Assistant and refresh its tools. For a 401, check the credential and its expiry. For a 403, check service permissions. Keep configurations containing credentials out of shared projects and screenshots.

[Plugin source](https://github.com/AceDataCloud/OpenAIMCP) · [PyPI](https://pypi.org/project/mcp-openai-pro/)

[Service documentation](https://platform.acedata.cloud/documents/openai-mcp?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) · [Server tools and configuration](../README.md) · [JetBrains MCP](https://www.jetbrains.com/help/ai-assistant/mcp.html#connect-to-an-mcp-server)

MIT
