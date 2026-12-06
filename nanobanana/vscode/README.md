# Nano Banana MCP

Nano Banana image generation and editing by Ace Data Cloud — create images and retrieve task results in VS Code Chat.

[简体中文](https://github.com/AceDataCloud/NanoBananaMCP/blob/main/vscode/README.zh-CN.md)

## Setup

1. Install [Nano Banana MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-nanobanana) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Nano Banana MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Nano Banana MCP**, and ask: “Call `nanobanana_list_models`.” List accepted model identifiers without an API request or image generation.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/nano-banana-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `nanobanana_edit_image` | Edit or combine images using AI based on a text prompt. |
| `nanobanana_generate_image` | Generate an AI image from a text prompt using Google's Nano Banana model. |
| `nanobanana_get_task` | Query the status and result of an image generation or edit task. |
| `nanobanana_get_tasks_batch` | Query multiple image generation/edit tasks at once. |
| `nanobanana_list_models` | List accepted model identifiers without an API request or image generation. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "nanobanana": {
      "type": "http",
      "url": "https://nanobanana.mcp.acedata.cloud/mcp",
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
