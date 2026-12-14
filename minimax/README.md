# MiniMax MCP

Model Context Protocol server for MiniMax M4 chat and H3 multimodal video generation through AceDataCloud.

For chat, [copy your General application API key](#hosted-api-token), connect the server below and call `minimax_chat_completion` with `model: "MiniMax-M4"` and `messages: [{"role":"user","content":"Reply with just the word OK."}]`. Read the returned text from `choices[0].message.content`; chat does not create a video task. Review [current MiniMax pricing](https://platform.acedata.cloud/services/minimax?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and the [chat API guide](https://platform.acedata.cloud/documents/minimax-chat-completions-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) before a billable request.

<!-- mcp-name: io.github.AceDataCloud/mcp-minimax -->

[![PyPI](https://img.shields.io/pypi/v/mcp-minimax.svg)](https://pypi.org/project/mcp-minimax/)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

[Connect](#connect-hosted-oauth-api-token-or-local-stdio) · [Tools](#tools) · [Client setup](#client-setup)

## Connect: hosted OAuth, API token, or local stdio

The hosted endpoint is `https://minimax.mcp.acedata.cloud/mcp`. Choose one route for the MCP client:

| Route | When to use it | Credential setup |
|---|---|---|
| [Hosted OAuth](#hosted-oauth-examples) | The client supports remote MCP OAuth | Add only the URL, then sign in to AceDataCloud and approve access. No token needs to be pasted into client configuration. |
| [Hosted API token](#hosted-api-token) | The client cannot finish OAuth, or you need an explicit integration credential | Send an AceDataCloud API token in the `Authorization: Bearer …` header. Keep it in a local secret store or environment variable. |
| [Local stdio](#local-stdio) | The client runs a local MCP process | Install `mcp-minimax` and pass `ACEDATACLOUD_API_TOKEN` to that process. It still calls the AceDataCloud API. |

### Check before using the service

1. `https://minimax.mcp.acedata.cloud/health` returning `{"status":"ok"}` checks endpoint reachability only.
2. Confirm that the MCP client loads tools. `minimax_list_models` is a reference tool; it does not verify downstream API access or balance.
3. If you need a full API check, call `minimax_generate_video` with your own valid input after reviewing [current service documentation](https://platform.acedata.cloud/documents/minimax-videos?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing. If the result contains a task ID, call `minimax_get_task` on that same ID until terminal success or failure. Do not resubmit the operation just to check progress.

For **401**, check which auth route the client used and whether the token or OAuth session is valid. A **403** may mean an account permission or content moderation failure; read the returned error. Insufficient balance and downstream service failures need their own diagnosis. A listed tool or submitted task does not prove a successful result.

## Capabilities

- MiniMax M4 text, image and video understanding, reasoning and function tools
- Text-to-video
- Image-, video-, and audio-guided video generation
- 4–15 second output in 768P or 2K, with adaptive, landscape, portrait, and square ratios
- Optional asynchronous submission, task retrieval, batch retrieval, and deletion
- Hosted OAuth HTTP transport and local stdio transport

## Tools

| Tool | Purpose |
| --- | --- |
| `minimax_chat_completion` | Chat with MiniMax M4; returns complete JSON with choices and usage |
| `minimax_generate_video_from_text` | Generate from a detailed prompt |
| `minimax_generate_video_from_images` | Generate from one to nine image URLs |
| `minimax_generate_video_from_audio` | Generate with one to three audio URLs and required images |
| `minimax_generate_video` | Generate from the full documented content schema |
| `minimax_list_tasks` | List tasks with optional timestamp filters |
| `minimax_get_task` | Retrieve one task |
| `minimax_get_tasks_batch` | Retrieve several tasks |
| `minimax_delete_task` | Delete one task |
| `minimax_list_models` | Show model constraints |
| `minimax_list_actions` | Show available workflows |

## MiniMax M4 chat parameters

The case-sensitive model ID is `MiniMax-M4`. User message content may be text or an array of `text`, `image_url` and `video_url` parts. Use `max_completion_tokens` (or `max_tokens`) to cap reasoning plus final output at 1–262144 tokens. `reasoning_effort` accepts `low`, `medium`, `high`, `xhigh` or `max`.

Declare functions in `tools`. If the result contains `choices[0].message.tool_calls`, execute the requested functions in your application, retain the assistant message including `reasoning_content`, and append results as `tool` messages with matching `tool_call_id` values before continuing. The MCP tool returns the complete response, including `usage`; `stream: true` is rejected locally. Direct API clients can use `/minimax/chat/completions` or the OpenAI-compatible `/v1/chat/completions` with the same MiniMax-authorized key.

Input, cache reads and output are billed separately. `usage.prompt_tokens` includes cached input; `prompt_tokens_details.cached_tokens` identifies the cached portion, and `completion_tokens` already includes reasoning. See [current pricing](https://platform.acedata.cloud/services/minimax?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen).

## Client setup

[FastGPT](#fastgpt) · [Gemini CLI](#use-minimax-in-gemini-cli) · [Glama](#glama)

### Hosted OAuth examples

The hosted service advertises OAuth metadata and Dynamic Client Registration (DCR). **DCR registers the client application; it is not an API key.** After you approve access, the client sends the resulting Bearer token to the MCP server. Browser sign-in still requires an AceDataCloud account. The hosted service can be metered: review [current service documentation](https://platform.acedata.cloud/documents/minimax-videos?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing before a real operation. Do not configure both an OAuth login and a fixed `Authorization` header for the same server.

- **Claude and Claude Desktop chat:** Add a remote custom connector in `Customize → Connectors → Add custom connector`, enter `https://minimax.mcp.acedata.cloud/mcp`, select sign-in, and choose **Register automatically** if Claude asks how to register its OAuth client. Complete consent. Claude Desktop's local `claude_desktop_config.json` is a separate setup. [Claude connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).
- **Claude Code:** `claude mcp add --transport http --scope user minimax https://minimax.mcp.acedata.cloud/mcp`, then `claude mcp login minimax`. Check `/mcp`. [Claude Code MCP guide](https://code.claude.com/docs/en/mcp).
- **Cursor:** Add a remote server with only `https://minimax.mcp.acedata.cloud/mcp`. For a project, merge the entry below into `<project>/.cursor/mcp.json`; for personal use, use `~/.cursor/mcp.json`. [Cursor MCP guide](https://cursor.com/docs/mcp).
- **VS Code / Copilot:** Run **MCP: Add Server**, select HTTP, enter `https://minimax.mcp.acedata.cloud/mcp`, then finish the browser sign-in. New portable workspace configs use `<project>/.mcp.json`; the VS Code-specific format below uses `<project>/.vscode/mcp.json` or the user profile. Check **MCP: List Servers**. [VS Code MCP setup](https://code.visualstudio.com/docs/agent-customization/mcp-servers).
- **Codex:** `codex mcp add minimax --url https://minimax.mcp.acedata.cloud/mcp`, then `codex mcp login minimax`. Its user settings are in `~/.codex/config.toml`. [Official Codex MCP guide](https://developers.openai.com/codex/mcp/).

Cursor project config (OAuth):

```json
{
  "mcpServers": {
    "minimax": {"url": "https://minimax.mcp.acedata.cloud/mcp"}
  }
}
```

VS Code-specific workspace config (OAuth):

```json
{
  "servers": {
    "minimax": {"type": "http", "url": "https://minimax.mcp.acedata.cloud/mcp"}
  }
}
```

### Hosted API token

<!-- BEGIN TOKEN ONBOARDING -->
1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen). Sign in, or register an account first.
2. Find **General application**. A general key can use the services available to your account; a dedicated application's key is limited to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen).
3. Copy the **API Key** from the General application card, or open **Keys / Manage Keys** to copy an existing key. Paste only the raw token into the client's API Key / API Token field or environment variable, without quotation marks, spaces, or `Bearer `. Only a manually configured HTTP `Authorization` header needs the `Bearer ` prefix. A `platform-...` account-management token cannot replace a generation API key.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Confirm the application's balance can cover your first request; any trial allowance is whatever your account currently displays. Task lookup does not grant permission to submit a generation. Never put the key in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance.

**Optional — separate integration key:** After setup, use **Keys / Manage Keys → Create** if you need an independently revocable key. Review **Expiration Time**, **Set Usage Limitation**, and **Allowed APIs**, then copy the new token from the key list. See the [detailed credential guide](https://platform.acedata.cloud/documents/platform-credential-create?utm_source=github&utm_medium=referral&utm_campaign=evergreen).
<!-- END TOKEN ONBOARDING -->

A fixed Bearer header bypasses OAuth. If the header is invalid, remove it before trying browser sign-in; keep the saved credential private.

For Claude Code, the shell expands the token when you add the server; treat the saved user MCP config as a secret:

```bash
export ACEDATACLOUD_API_TOKEN='YOUR_API_TOKEN'
claude mcp add --transport http --scope user minimax https://minimax.mcp.acedata.cloud/mcp \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN"
```

For a Claude Code project config, put a variable reference in `<project>/.mcp.json` and set that variable in the environment that launches Claude Code:

```json
{
  "mcpServers": {
    "minimax": {
      "type": "http",
      "url": "https://minimax.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

Cursor uses a different environment-variable syntax in `~/.cursor/mcp.json` or an uncommitted project config:

```json
{
  "mcpServers": {
    "minimax": {
      "url": "https://minimax.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${env:ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

In VS Code, run **MCP: Open User Configuration** and merge this server plus its masked input; `${input:...}` is for VS Code's user/workspace format and is not portable to the Agent Host `.mcp.json` format:

```json
{
  "inputs": [
    {"id": "acedata-minimax-token", "type": "promptString", "description": "AceDataCloud API token", "password": true}
  ],
  "servers": {
    "minimax": {
      "type": "http",
      "url": "https://minimax.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${input:acedata-minimax-token}"}
    }
  }
}
```

For **Cline**, use its MCP configuration UI or CLI file `~/.cline/data/settings/cline_mcp_settings.json`; its remote transport value is `streamableHttp`. For **JetBrains AI Assistant**, add a remote URL from **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**. For **Zed**, use a `context_servers` entry with the URL only for OAuth or add a local Bearer header. These clients have different configuration schemas; follow their current UI rather than copying another client's JSON. [Cline](https://docs.cline.bot/mcp/mcp-overview) · [JetBrains](https://www.jetbrains.com/help/ai-assistant/mcp.html) · [Zed](https://zed.dev/docs/ai/mcp).

### Local stdio

Install the package and give the local process an API token:

```bash
python -m pip install mcp-minimax
export ACEDATACLOUD_API_TOKEN='YOUR_API_TOKEN'
mcp-minimax
```

For Claude Desktop local MCP, merge this entry into the file opened by its developer settings (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS). `uvx` requires [uv](https://docs.astral.sh/uv/) on `PATH`:

```json
{
  "mcpServers": {
    "minimax": {
      "command": "uvx",
      "args": ["mcp-minimax"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_API_TOKEN"}
    }
  }
}
```

Keep this user-level file private. Self-hosted HTTP uses `mcp-minimax --transport http --port 8000`; expose it only with suitable network and TLS controls. Local execution still calls the AceDataCloud API.

### FastGPT

[Install MiniMax and run your first workflow](https://github.com/AceDataCloud/MCPs/blob/main/minimax/fastgpt/README.md) · [中文图文教程](https://github.com/AceDataCloud/MCPs/blob/main/minimax/fastgpt/README_zh_CN.md)

### Use MiniMax in Gemini CLI

Install the extension with `gemini extensions install https://github.com/AceDataCloud/MinimaxMCP`. In an interactive Gemini CLI session, run `/mcp auth minimax`. Sign in to Ace Data Cloud in your browser and approve access. Return to the session and run `/mcp list` to confirm the connection.

Ask Gemini to call the reference tool `minimax_list_models`. Generation uses your application’s Credits. Submit once, save the task ID and retrieve the original task for the result.

To upgrade an existing installation, run `gemini extensions list`, find the installed name for this repository, then run `gemini extensions update <installed-name>` and start a new session.

### Glama

[![MiniMax H3 MCP remote MCP on Glama](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-minimax/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-minimax)

[![MiniMax H3 MCP MCP on Glama](https://glama.ai/mcp/servers/AceDataCloud/MinimaxMCP/badges/score.svg)](https://glama.ai/mcp/servers/AceDataCloud/MinimaxMCP)

## Documentation

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/minimax-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Development

```bash
pip install -e ".[dev,test]"
ruff check .
pytest --cov=core --cov=tools
mypy core tools
```

## License

MIT
