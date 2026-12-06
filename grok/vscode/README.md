# Grok MCP

Grok Imagine video generation — text-to-video and image-to-video.

## Setup

1. Install [Grok MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-grok) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Grok MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Grok MCP**, and ask: “Call `grok_list_models`.” List all available Grok models (chat + video) and their capabilities.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/grok-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `grok_chat_completions` | Create a Grok (xAI) chat completion via the AceDataCloud Grok API. |
| `grok_get_prompt_guide` | Get guidance on writing effective prompts for Grok Imagine video generation. |
| `grok_get_task` | Query the status and result of a video generation task. |
| `grok_get_tasks_batch` | Query multiple video generation tasks at once. |
| `grok_image_to_video` | Generate AI video from a reference image using Grok Imagine. |
| `grok_list_actions` | List all available Grok Imagine tools and workflows. |
| `grok_list_models` | List all available Grok models (chat + video) and their capabilities. |
| `grok_text_to_video` | Generate AI video from a text prompt using Grok Imagine. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "grok": {
      "type": "http",
      "url": "https://grok.mcp.acedata.cloud/mcp",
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
