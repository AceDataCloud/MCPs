# MiniMax H3 MCP

Generate MiniMax H3 videos and retrieve video tasks.

## Setup

1. Install [MiniMax H3 MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-minimax) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **MiniMax H3 MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **MiniMax H3 MCP**, and ask: “Call `minimax_list_models`.” Describe MiniMax M4 chat and H3 video models and supported inputs.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/minimax-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `minimax_chat_completion` | Chat with MiniMax M4 and return the complete response, including tool calls and usage. |
| `minimax_delete_task` | Delete a MiniMax video generation task. |
| `minimax_generate_video` | Generate a video from the full MiniMax content schema. |
| `minimax_generate_video_from_audio` | Generate a MiniMax H3 video guided by audio and reference images. |
| `minimax_generate_video_from_images` | Generate from one first-frame image or multiple reference images. |
| `minimax_generate_video_from_text` | Generate a MiniMax H3 video from a text prompt. |
| `minimax_get_task` | Query the status and result of a video generation task. |
| `minimax_get_tasks_batch` | Query multiple video generation tasks at once. |
| `minimax_list_actions` | List MiniMax chat, video generation and task tools. |
| `minimax_list_models` | Describe MiniMax M4 chat and H3 video models and supported inputs. |
| `minimax_list_tasks` | List video generation tasks, optionally filtered by creation timestamp. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "minimax": {
      "type": "http",
      "url": "https://minimax.mcp.acedata.cloud/mcp",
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
