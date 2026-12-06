# Qwen Image MCP

Qwen Image generation and editing through Ace Data Cloud in VS Code Chat.

## Setup

1. In VS Code 1.101 or later, use **Extensions: Install from VSIX…** with the author package.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Qwen Image MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Qwen Image MCP**, and ask: “Call `qwen_image_list_models`.” List Qwen Image 3 models and their intended use.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/qwen-image-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `qwen_image_edit` | Edit images with one to three references and a text instruction. |
| `qwen_image_generate` | Generate one to six images from text with Qwen Image 3. |
| `qwen_image_get_task` | Query the status and result of a Qwen Image image generation or edit task. |
| `qwen_image_get_tasks_batch` | Query multiple Qwen Image image tasks at once. |
| `qwen_image_list_models` | List Qwen Image 3 models and their intended use. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "qwen-image": {
      "type": "http",
      "url": "https://qwen-image.mcp.acedata.cloud/mcp",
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
