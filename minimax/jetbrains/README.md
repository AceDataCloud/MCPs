# MiniMax H3 MCP — JetBrains Plugin

Configure MiniMax H3 multimodal video generation for JetBrains AI Assistant through MCP.

## Capabilities

- text-to-video
- one to nine reference images
- one to three audio references with required images
- asynchronous task tracking

## Setup

1. Install the plugin.
2. Open **Settings → Tools → MiniMax MCP**.
3. Enter your AceDataCloud API token.
4. Copy the STDIO or hosted HTTP configuration into AI Assistant MCP settings.

Hosted endpoint: `https://minimax.mcp.acedata.cloud/mcp`

Local command: `uvx mcp-minimax`

Get a token at https://platform.acedata.cloud/console/applications.?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen

### Get your API key

<!-- BEGIN TOKEN ONBOARDING -->
1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find **General application**. If it has not been created, choose **Initialize General Application**. A general key can use the services available to your account; a dedicated application's key is limited to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
3. Copy the **API Key** from the General application card, or open **Keys / Manage Keys** to copy an existing key. Paste only the raw token into the client's API Key / API Token field or environment variable, without quotation marks, spaces, or `Bearer `. Only a manually configured HTTP `Authorization` header needs the `Bearer ` prefix. A `platform-...` account-management token cannot replace a generation API key.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Confirm the application's balance can cover your first request; any trial allowance is whatever your account currently displays. Task lookup does not grant permission to submit a generation. Never put the key in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance.

**Optional — separate integration key:** After setup, use **Keys / Manage Keys → Create** if you need an independently revocable key. Review **Expiration Time**, **Set Usage Limitation**, and **Allowed APIs**, then copy the new token from the key list. See the [detailed credential guide](https://platform.acedata.cloud/documents/platform-credential-create?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen).
<!-- END TOKEN ONBOARDING -->

## Documentation

[Documentation](https://platform.acedata.cloud/documents/minimax-mcp?utm_source=jetbrains_marketplace&utm_medium=referral&utm_campaign=evergreen)

## License

MIT
