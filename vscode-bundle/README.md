# Ace Data Cloud MCP

Use one VS Code extension to choose the hosted Ace services available to Chat. [简体中文](README.zh-CN.md)

## Setup

1. Install [Ace Data Cloud MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-toolbox) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen). On **General application**, select **Create API Key** if needed, then **① Copy**. Use **② Manage Keys → Create** for a separate integration key.

   ![Masked application API key, with Copy and Manage Keys marked](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. Open the Command Palette and run **Ace Data Cloud: Choose MCP Services**. Select **Nano Banana** to try image tools. Run **Ace Data Cloud: Set Shared API Key** and paste the raw key; VS Code saves it in SecretStorage. **Set Service API Key** sets a key for just one service.
4. In **Chat → Agent**, select a tool-capable model and open **Configure Tools**. Enable `nanobanana_list_models` under Nano Banana and ask it to list the supported models. Generation and editing are separate requests and may be billed.

## Tools

Each selected service registers its own tools. Start with just the services needed for your workflow. Existing selections and service keys are retained when you upgrade.

<details>
<summary>Services and credential types</summary>

<!-- BEGIN GENERATED SERVICES -->
| Service | Credential |
| --- | --- |
| Ace Data Cloud Account | Platform token |
| ACE Music | API key |
| AI Chat | API key |
| Face Transform | API key |
| Fish Audio | API key |
| Flux | API key |
| GLM | API key |
| Grok Imagine | API key |
| Hailuo | API key |
| HappyHorse | API key |
| Kling | API key |
| Luma | API key |
| Maestro | API key |
| Midjourney | API key |
| MiniMax | API key |
| Nano Banana | API key |
| OpenAI | API key |
| Producer | API key |
| Qwen Image | API key |
| Seedance | API key |
| Seedream | API key |
| Google Search | API key |
| Short URL | API key |
| Suno | API key |
| Veo | API key |
| Wan | API key |
| Web Extractor | API key |
<!-- END GENERATED SERVICES -->

</details>

The optional **Ace Data Cloud Account** service uses its own [platform token](https://platform.acedata.cloud/console/platform-tokens?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen). Set it with **Ace Data Cloud: Set Account Platform Token**. Give access only to the tools required for your account task.

### Alternative: manual `mcp.json`

To use Nano Banana without enabling it in the extension, open **MCP: Open User Configuration** or edit the workspace's `.vscode/mcp.json`. VS Code prompts for the key.

```json
{
  "servers": {
    "nanobanana": {
      "type": "http",
      "url": "https://nanobanana.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:ace_api_key}"
      }
    }
  },
  "inputs": [
    {
      "id": "ace_api_key",
      "type": "promptString",
      "description": "Ace Data Cloud application API key",
      "password": true
    }
  ]
}
```
