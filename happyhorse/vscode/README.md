# HappyHorse MCP

HappyHorse video generation by Ace Data Cloud — text, image, references, editing and task results in VS Code Chat.

[简体中文](https://github.com/AceDataCloud/HappyHorseMCP/blob/main/vscode/README.zh-CN.md)

## Setup

1. Install [HappyHorse MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-happyhorse) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **HappyHorse MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **HappyHorse MCP**, and ask: “Call `happyhorse_list_models`.” List Happy Horse actions, compatible models, and defaults.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/happyhorse-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `happyhorse_edit_video` | Edit a source video using text and optional reference images. |
| `happyhorse_generate_video` | Generate a video from a text prompt with Happy Horse. |
| `happyhorse_generate_video_from_image` | Animate a first-frame image with Happy Horse. |
| `happyhorse_generate_video_from_references` | Generate a video guided by one or more reference images. |
| `happyhorse_get_task` | Get the status and final video URL for one Happy Horse task. |
| `happyhorse_get_tasks_batch` | Get multiple Happy Horse tasks in one request. |
| `happyhorse_list_models` | List Happy Horse actions, compatible models, and defaults. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "happyhorse": {
      "type": "http",
      "url": "https://happyhorse.mcp.acedata.cloud/mcp",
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
