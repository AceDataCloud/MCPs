# Face Transform MCP

Face analysis and transforms — keypoints, beautify, age/gender, swap, cartoon, liveness. (Alpha)

## Setup

1. Install [Face Transform MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-face-transform) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Face Transform MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Face Transform MCP**, and ask: “Call `face_get_usage_guide`.” Return a concise usage guide for the Face Transform tools.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Service details](https://platform.acedata.cloud/services/8efa1d83-9b75-4562-b44a-af95ce563d05?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `face_beautify` | Apply beauty effects (smoothing / whitening / slimming / eye enlarging). |
| `face_cartoonize` | Convert a portrait to an animated / cartoon style. |
| `face_change_age` | Age or de-age one or more faces using explicit target age information. |
| `face_change_gender` | Swap perceived facial gender characteristics in a portrait. |
| `face_detect_keypoints` | Detect faces in an image and return 90+ keypoints per face. |
| `face_detect_liveness` | Decide whether a face image is from a live person versus a printed / screen photo. |
| `face_get_usage_guide` | Return a concise usage guide for the Face Transform tools. |
| `face_swap` | Replace the face in `target_image_url` with the face from `source_image_url`. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "face": {
      "type": "http",
      "url": "https://face.mcp.acedata.cloud/mcp",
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
