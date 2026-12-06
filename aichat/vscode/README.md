# AiChat MCP

Use the hosted AiChat conversation tools in VS Code. This directory is a source candidate. To use the service today, register its hosted endpoint using the configuration below.

## Setup

1. Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen), open **General application** and create a key if necessary. Copy the raw application key.

   ![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

2. Register the server using the manual configuration below. In **Chat → Agent → Configure Tools**, select AiChat. VS Code prompts for the key.
3. Ask Chat to call `aichat_list_models` to see the supported models. Check account access and pricing before starting a conversation.

## Tools

| Tool | Purpose |
|---|---|
| `aichat_list_models` | List supported models. |
| `aichat_get_usage_guide` | Read usage guidance. |
| `aichat_create_conversation` | Start a chat conversation. |
| `aichat_create_conversation_v2` | Run a conversation using the v2 interface. |
| `aichat_create_message` | Send a request through the Messages interface. |

[Documentation](https://platform.acedata.cloud/documents/aichat-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

### Alternative: manual `mcp.json`

Open **MCP: Open User Configuration** or use your workspace’s `.vscode/mcp.json`.

```json
{
  "servers": {
    "aichat": {
      "type": "http",
      "url": "https://aichat.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:ace_api_key}"
      }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "ace_api_key",
      "description": "Ace Data Cloud application API key",
      "password": true
    }
  ]
}
```
