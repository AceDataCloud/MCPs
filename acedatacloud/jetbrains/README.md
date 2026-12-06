# Ace Data Cloud MCP

[中文上手](README.zh-CN.md)

Check your Ace account balance, usage and applications in AI Assistant. Published by Ace Data Cloud.

## Install

Search for **Ace Data Cloud MCP** under **Settings → Plugins → Marketplace** and check the publisher, Ace Data Cloud. [Marketplace lookup](https://plugins.jetbrains.com/plugin/32618). If your IDE offers no compatible release, use the gear menu’s **Install Plugin from Disk** with a trusted ZIP for this plugin.

## Connect AI Assistant over HTTP

1. Open **Settings → Tools → Ace Data Cloud MCP**. Create or copy a `platform-` management token with the required read permissions in [Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
2. Paste the raw value in **API Token**, click **Apply** to save it, then click **Copy HTTP Config**. The copied configuration contains your credential. Keep it in your personal IDE settings.
3. Open **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**, click **Add**, select **HTTP**, paste the configuration and save. Check that the server connects, then call the tool below in AI Assistant chat.

## First use in chat

First ask AI Assistant to call `acedatacloud_get_usage_guide` to confirm the server responds without starting a billable operation.

Read your own account balance. Ask AI Assistant to call `acedatacloud_get_balance` with `{}`. Show the remaining Credits for my applications.

### Local STDIO connection

For a local server, install [uv](https://docs.astral.sh/uv/) and make `uvx` available to the IDE. After saving the credential, click **Copy STDIO Config**. In AI Assistant’s **Add** dialog select **STDIO** and paste the configuration to launch `mcp-acedatacloud`. Choose one transport per server.

## Credentials and troubleshooting

<!-- BEGIN TOKEN ONBOARDING -->
1. Sign in or register at [Ace Data Cloud → Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
2. Click **Create** and copy the token with the copy button. It starts with `platform-`; it is an account-management credential, separate from an application's generation API key.
3. Paste only the token into this account MCP's credential field, or set `ACEDATACLOUD_PLATFORM_TOKEN` for local stdio. Add `Bearer ` only when configuring an HTTP `Authorization` header yourself.
4. Keep it private and remove it from **Account Tokens** to revoke access when no longer needed. For a client that supports hosted OAuth, you can instead use the browser sign-in flow described in this guide.
<!-- END TOKEN ONBOARDING -->

If tools are missing, check the server status in AI Assistant and refresh its tools. For a 401, check the credential and its expiry. For a 403, check service permissions. Keep configurations containing credentials out of shared projects and screenshots.

[Plugin source](https://github.com/AceDataCloud/AceDataCloudMCP) · [PyPI](https://pypi.org/project/mcp-acedatacloud/)

[Service documentation](https://platform.acedata.cloud/documents/acedatacloud-mcp?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen) · [Server tools and configuration](../README.md) · [JetBrains MCP](https://www.jetbrains.com/help/ai-assistant/mcp.html#connect-to-an-mcp-server)

MIT
