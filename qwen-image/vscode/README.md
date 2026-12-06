# Qwen Image

Qwen Image generation and editing through Ace Data Cloud in VS Code Chat.


[![PyPI](https://img.shields.io/pypi/v/mcp-qwen-image.svg?label=PyPI)](https://pypi.org/project/mcp-qwen-image/) [![Hosted MCP](https://img.shields.io/badge/hosted-mcp-blue)](https://qwen-image.mcp.acedata.cloud/mcp)

Generate images from text or edit one to three reference images with Qwen Image 3. List models and retrieve one or more existing task results from VS Code Chat.

This extension registers the **qwen-image** MCP server with VS Code so GitHub
Copilot and any other agent that speaks the [Model Context Protocol](https://modelcontextprotocol.io/)
can call it directly from chat.

---

## Quick Start

1. **Install the author candidate.** Run **Extensions: Install from VSIX...** and select the local package. VS Code registers the `qwen-image` MCP server automatically.
2. **Get an application API key** using the detailed steps below. Check service access and your current balance before the first request.
3. **Select a model with tool calling in VS Code Chat.** You can use your existing model, or install [Ace Data Cloud Chat Models](https://marketplace.visualstudio.com/items?itemName=acedatacloud.chat-models). For the Ace model, first follow its [setup guide](https://github.com/AceDataCloud/VSCodeModelProvider#4-show-the-model-in-chat), open **Chat: Manage Language Models**, make the model visible, and select it in Chat. BYOK Chat does not require GitHub sign-in or a Copilot plan; organization policies still apply.
4. **Enable this server's tools.** Open **Chat → Agent → Configure Tools** and select only the tools you need under **Qwen Image**. If the list is empty, choose **Update Tools**. The extension prompts for the API key on first use and saves it in VS Code's `SecretStorage`. Disable another copy of the same server from the Ace MCP bundle or manual `mcp.json` to avoid duplicate tools.
5. **Verify one result.** Check the Tool Reference below and current pricing before running a request. If you already have a task ID, enable its task-query tool and query that same ID first. An accepted generation is not a completed result: poll the original task until it reaches a successful terminal state, open the returned media, and match the task ID in [Usage](https://platform.acedata.cloud/console/usage?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen). Do not resubmit generation to poll. Model Chat and background utility calls can add separate charges to the service request.

You can rotate or remove the API key any time from the command palette:

- **Qwen Image: Set Ace Data Cloud API Key**
- **Qwen Image: Clear Ace Data Cloud API Key**

> The default config talks to the **hosted streamable-HTTP endpoint** at
> `https://qwen-image.mcp.acedata.cloud/mcp` — no Python, no `uvx`, no local install needed.

### Get your credential

<!-- BEGIN TOKEN ONBOARDING -->
1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find **General application**. A general key can use the services available to your account; a dedicated application's key is limited to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen).
3. Copy the **API Key** from the General application card, or open **Keys / Manage Keys** to copy an existing key. Paste only the raw token into the client's API Key / API Token field or environment variable, without quotation marks, spaces, or `Bearer `. Only a manually configured HTTP `Authorization` header needs the `Bearer ` prefix. A `platform-...` account-management token cannot replace a generation API key.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Confirm the application's balance can cover your first request; any trial allowance is whatever your account currently displays. Task lookup does not grant permission to submit a generation. Never put the key in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance.

**Optional — separate integration key:** After setup, use **Keys / Manage Keys → Create** if you need an independently revocable key. Review **Expiration Time**, **Set Usage Limitation**, and **Allowed APIs**, then copy the new token from the key list. See the [detailed credential guide](https://platform.acedata.cloud/documents/platform-credential-create?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen).
<!-- END TOKEN ONBOARDING -->

### Example prompts

- "List the Qwen Image models with qwen_image_list_models."
- "Check the existing Qwen Image task <id> and show the result when it is ready."

---

## Tool Reference

**5 tools** available via this server.

| Tool | Description |
| --- | --- |
| `qwen_image_generate` | Generate 1–6 images from text |
| `qwen_image_edit` | Edit with 1–3 reference images |
| `qwen_image_get_task` | Query one asynchronous task |
| `qwen_image_get_tasks_batch` | Query multiple tasks |
| `qwen_image_list_models` | Compare Standard and Pro |

## Supported Models

`qwen-image-3.0`, `qwen-image-3.0-pro`

## Pricing

Generation and editing use your Ace Data Cloud balance. Check current pricing before submitting a task. See [Documentation](https://platform.acedata.cloud/documents/qwen-image-mcp?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen).

---

## Configuration

This extension implements the `mcpServerDefinitionProviders` contribution point
and registers a single hosted server with VS Code:

```text
Provider id : acedatacloud.qwen-image
Server label: Qwen Image
Server URL  : https://qwen-image.mcp.acedata.cloud/mcp
Transport   : Streamable HTTP
Auth        : Bearer API key from VS Code SecretStorage (or $ACEDATACLOUD_API_TOKEN)
```

You don't need to edit `mcp.json` — the extension handles registration and
token handling automatically. If you'd rather configure things by hand, the
sections below show equivalent `mcp.json` snippets you can use **instead of**
this extension.

### Alternative: manual `mcp.json` (hosted)

```jsonc
{
  "servers": {
    "qwen-image": {
      "type": "http",
      "url": "https://qwen-image.mcp.acedata.cloud/mcp",
      "headers": { "Authorization": "Bearer ${input:acedatacloud_api_token}" }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "acedatacloud_api_token",
            "description": "Ace Data Cloud API key",
      "password": true
    }
  ]
}
```

### Alternative: local stdio (no network roundtrip)

For offline dev, air-gapped environments, or pinning to a specific PyPI
version, install [`uv`](https://docs.astral.sh/uv/) and use:

```jsonc
{
  "servers": {
    "qwen-image": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mcp-qwen-image"],
      "env": { "ACEDATACLOUD_API_TOKEN": "${input:acedatacloud_api_token}" }
    }
  }
}
```

`uvx` will download and run the latest [`mcp-qwen-image`](https://pypi.org/project/mcp-qwen-image/) on demand.

---

## Links

- **Hosted endpoint:** https://qwen-image.mcp.acedata.cloud/mcp
- **PyPI package:** [`mcp-qwen-image`](https://pypi.org/project/mcp-qwen-image/)
- **Source repository:** https://github.com/AceDataCloud/QwenImageMCP
- **Ace Data Cloud platform:** https://platform.acedata.cloud?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen
- **Documentation:** https://platform.acedata.cloud/documents/qwen-image-mcp?utm_source=vscode_marketplace&utm_medium=referral&utm_campaign=evergreen

## License

MIT — see [LICENSE](LICENSE).
