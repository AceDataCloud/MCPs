# GPT Image MCP

GPT Image generation and editing by Ace Data Cloud — GPT Image 2, image tasks and results in VS Code Chat.

[简体中文](https://github.com/AceDataCloud/OpenAIMCP/blob/main/vscode/README.zh-CN.md)

## Setup

1. Install [GPT Image MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-gpt-image) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **GPT Image MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **GPT Image MCP**, and ask: “Call `gpt_image_list_models`.” List supported image models.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/openai-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `gpt_image_edit` | Edit a reference image. |
| `gpt_image_generate` | Start an image generation task. |
| `gpt_image_get_task` | Check a task by ID or trace ID. |
| `gpt_image_list_models` | List supported image models. |
| `gpt_image_list_tasks` | List existing image tasks. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "openai": {
      "type": "http",
      "url": "https://gpt-image.mcp.acedata.cloud/mcp",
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
