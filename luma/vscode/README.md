# Luma MCP

AI video generation with Luma Dream Machine — text-to-video, image-to-video, extend.

## Setup

1. Install [Luma MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-luma) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Luma MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Luma MCP**, and ask: “Call `luma_list_aspect_ratios`.” List all available aspect ratios for Luma video generation.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/luma-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `luma_extend_video` | Extend an existing video with additional content. |
| `luma_extend_video_from_url` | Extend an existing video using its URL. |
| `luma_generate_video` | Generate AI video from a text prompt using Luma Dream Machine. |
| `luma_generate_video_from_image` | Generate AI video using reference images as start and/or end frames. |
| `luma_get_task` | Query the status and result of a video generation task. |
| `luma_get_tasks_batch` | Query multiple video generation tasks at once. |
| `luma_list_actions` | List all available Luma API actions and corresponding tools. |
| `luma_list_aspect_ratios` | List all available aspect ratios for Luma video generation. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "luma": {
      "type": "http",
      "url": "https://luma.mcp.acedata.cloud/mcp",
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
