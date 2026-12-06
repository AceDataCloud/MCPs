# Fish Audio MCP

Fish Audio TTS — generate natural speech and browse the Fish voice library.

## Setup

1. Install [Fish Audio MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-fish) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Fish Audio MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Fish Audio MCP**, and ask: “Call `fish_list_models`.” List Fish voices; has_more is boolean for self=true, otherwise possibly null.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/fish-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `fish_create_model` | Save a cloned voice long-term and publicly; other users may discover and use it. |
| `fish_generate_audio` | Generate speech audio from text using Fish TTS. |
| `fish_get_model` | Get a Fish voice model by ID. |
| `fish_get_task` | Query the status and result of a Fish audio generation task. |
| `fish_get_tasks_batch` | Query the status of multiple Fish tasks at once. |
| `fish_get_usage_guide` | Get a comprehensive guide for using the Fish TTS tools. |
| `fish_list_models` | List Fish voices; has_more is boolean for self=true, otherwise possibly null. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "fish": {
      "type": "http",
      "url": "https://fish.mcp.acedata.cloud/mcp",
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
