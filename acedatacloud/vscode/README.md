# Ace Data Cloud Platform MCP

Manage your Ace Data Cloud account, applications and orders from VS Code.

## Setup

1. Install [Ace Data Cloud Platform MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-acedatacloud) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Sign in to [Account Tokens](https://platform.acedata.cloud/console/platform-tokens?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen). Choose **Create**, then copy the account token.

   ![Create and copy an account token](https://raw.githubusercontent.com/AceDataCloud/MCPs/053b120bf8575a45ffd954fc71503dd8cbb4aeb7/acedatacloud/vscode/assets/platform-tokens.png)

3. In the Command Palette, run **Ace Data Cloud Platform MCP: Set Ace Data Cloud Platform Token** and paste the raw platform token. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Ace Data Cloud Platform MCP**, and ask: “Call `acedatacloud_get_usage_guide`.” Get a guide for using the AceDataCloud platform management tools.

[Documentation](https://platform.acedata.cloud/documents/acedatacloud-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

These read-only examples are available with basic access. With the required account permissions, you can also read your profile (`acedatacloud_get_user_info`), list or create applications (`acedatacloud_list_applications`, `acedatacloud_create_application`), and look up orders (`acedatacloud_list_orders`). [Full registered tool list](https://github.com/AceDataCloud/AceDataCloudMCP/blob/main/tests/snapshots/tools_list.json).

| Tool | Purpose |
|---|---|
| `acedatacloud_get_usage_guide` | Get a guide for using the AceDataCloud platform management tools. |
| `acedatacloud_list_announcements` | List published platform announcements (newest first). |
| `acedatacloud_list_model_catalog` | List the model catalog with provider, modality and per-model credit pricing. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "acedatacloud": {
      "type": "http",
      "url": "https://mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:acedatacloud_platform_token}"
      }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "acedatacloud_platform_token",
      "description": "Ace Data Cloud Platform Token",
      "password": true
    }
  ]
}
```
