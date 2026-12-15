# Wan MCP

Alibaba Wan video generation — text-to-video, image-to-video, reference video transfer.

## Setup

1. Install [Wan MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-wan) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Wan MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Wan MCP**, and ask: “Call `wan_list_models`.” List all available Wan video generation models.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/wan-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `wan_generate_video` | Generate AI video from a text prompt using Wan text-to-video model. |
| `wan_generate_video_2_7` | Generate from text, frames, or references, or edit a source video. Reference video and editing bill input and output time. |
| `wan_generate_video_all_in_one` | Generate Wan 3 or HappyWan from text, frames or reference media. HappyWan can edit and extend videos. |
| `wan_generate_video_from_image` | Generate AI video from a reference image using Wan image-to-video models. |
| `wan_get_task` | Query the status and result of a video generation task. |
| `wan_get_tasks_batch` | Query multiple video generation tasks at once. |
| `wan_list_actions` | List all available Wan API actions and corresponding tools. |
| `wan_list_models` | List all available Wan video generation models. |
| `wan_list_resolutions` | List all available resolutions for Wan video generation. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "wan": {
      "type": "http",
      "url": "https://wan.mcp.acedata.cloud/mcp",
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
