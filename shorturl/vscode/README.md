# Short URL MCP

Create short URLs (surl.id) — single or batch, with custom slugs and expiration.

## Setup

1. Install [Short URL MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-shorturl) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Short URL MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Short URL MCP**, and ask: “Call `shorturl_get_usage_guide`.” Get a comprehensive guide for using the ShortURL tools.

[Documentation](https://platform.acedata.cloud/documents/short-url-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `shorturl_batch_create` | Create short URLs for multiple long URLs in a single batch. |
| `shorturl_create` | Create a short URL from a long URL. |
| `shorturl_get_api_info` | Get information about the ShortURL API service. |
| `shorturl_get_usage_guide` | Get a comprehensive guide for using the ShortURL tools. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "shorturl": {
      "type": "http",
      "url": "https://shorturl.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:acedatacloud_api_token}"
      }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "acedatacloud_api_token",
      "description": "Ace Data Cloud API Key",
      "password": true
    }
  ]
}
```
