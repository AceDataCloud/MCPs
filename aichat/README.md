# MCP AiChat Server

A Model Context Protocol (MCP) server for AI dialogue via the AceDataCloud platform.
Supports the published AiChat and native Messages models, including GPT, Claude, Gemini, DeepSeek, Grok, Kimi, and GLM.

<!-- mcp-name: io.github.AceDataCloud/mcp-aichat -->

[Connect](#connect-hosted-oauth-api-token-or-local-stdio) · [Tools](#available-tools) · [Client setup](#client-setup)

## Connect: hosted OAuth, API token, or local stdio

The hosted endpoint is `https://aichat.mcp.acedata.cloud/mcp`. Choose one route for the MCP client:

| Route | When to use it | Credential setup |
|---|---|---|
| [Hosted OAuth](#hosted-oauth-examples) | The client supports remote MCP OAuth | Add only the URL, then sign in to AceDataCloud and approve access. No token needs to be pasted into client configuration. |
| [Hosted API token](#hosted-api-token) | The client cannot finish OAuth, or you need an explicit integration credential | Send an AceDataCloud API token in the `Authorization: Bearer …` header. Keep it in a local secret store or environment variable. |
| [Local stdio](#local-stdio) | The client runs a local MCP process | Install `mcp-aichat` and pass `ACEDATACLOUD_API_TOKEN` to that process. It still calls the AceDataCloud API. |

### Check before using the service

1. `https://aichat.mcp.acedata.cloud/health` returning `{"status":"ok"}` checks endpoint reachability only.
2. Confirm that the MCP client loads tools. `aichat_list_models` is a reference tool; it does not verify downstream API access or balance.
3. If you need a full API check, call `aichat_create_conversation` with your own valid input after reviewing [current service documentation](https://platform.acedata.cloud/documents/aichat?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing.

For **401**, check which auth route the client used and whether the token or OAuth session is valid. A **403** may mean an account permission or content moderation failure; read the returned error. Insufficient balance and downstream service failures need their own diagnosis. A listed tool or submitted task does not prove a successful result.

## Native Messages, including Claude 5.5

Use `aichat_create_message` for models listed under native Messages by `aichat_list_models`, including `claude-opus-5-5` and `claude-sonnet-5-5`. This tool calls the actual `/v1/messages` endpoint. Models keep their exact public identifiers.

Use the API token of your **General application** with access to the **Claude Messages API**. A token limited to AiChat conversation services does not automatically authorize Messages. Hosted HTTP uses `Authorization: Bearer`; the existing OAuth and local stdio configuration remain available.

The tool requires `model`, a nonempty `messages` history, and a positive `max_tokens` output budget. The budget is a caller-selected request limit, not a claim about the model's context capacity. Native system content, tools, thinking and other optional Messages fields are forwarded without converting them to AiChat conversation fields. Capability availability and pricing follow the selected model and your application. The call uses the application's balance and does not automatically retry.

```json
{
  "model": "claude-sonnet-5-5",
  "messages": [{"role": "user", "content": "Summarize this design."}],
  "max_tokens": 1024
}
```

For contract updates, the existing PlatformBackend bundle maps `claude` to `aichat`. Generate this tool's model choices with `python scripts/sync_messages_models.py --bundle-dir /path/to/verified-bundle` from the `aichat/` directory, then run the normal tests. `--check` verifies that the committed choices still match that bundle.

## Features

- **Multi-model support**: GPT-6.3 Astra, GPT-5.5, GPT-4.1, GPT-4o, DeepSeek, Grok, GLM, and public reasoning aliases
- **Multi-turn conversations**: Continue conversations using conversation IDs
- **Stateful mode**: Optional server-side conversation state management
- **Reference sources**: Include external references for context-aware responses

## Available Tools

| Tool | Description |
|------|-------------|
| `aichat_create_conversation` | Chat or manage saved conversations via `/aichat/conversations` |
| `aichat_create_conversation_v2` | Create/manage conversations via `/aichat2/conversations` |
| `aichat_list_models` | List all available AI models |
| `aichat_get_usage_guide` | Get API usage guide |

### Conversation management and billing

Start with a chat using `question`, `model` (for example `gpt-4.1`) and
`stateful=true`. Retain the returned `id`; manage it through the same endpoint
version. Omit `action` or use `chat` for generation, which follows the selected
model's pricing. The MCP still defaults chat to `gpt-4.1`.

The exact lowercase actions `retrieve`, `retrieve_batch`, `update` and `delete`
cost **0 Credits** on both endpoints, with no `question` or `model` required.
Authentication, application access and ownership checks still apply. v2 also
supports free `share` and `unshare`; v1 does not.

| Operation | `aichat_create_conversation` (v1) | `aichat_create_conversation_v2` |
|---|---|---|
| Retrieve | `action="retrieve", conversation_id=…` | `action="retrieve", id=…` |
| Batch retrieve | `action="retrieve_batch", ids=[…]`; alternatively filter by `user_id` or `application_id` | `action="retrieve_batch"`; optional user/application/model filters, `offset` and `limit` |
| Update | `action="update", conversation_id=…`, with `title` and/or `messages` | `action="update", id=…`, with `title` and/or `messages` |
| Delete | `action="delete", conversation_id=…` | `action="delete", id=…` |
| Share / revoke | Not supported | `action="share"` or `action="unshare"`, with `id=…` |

Replace `…` with your own saved conversation ID or value. The v1 MCP argument
`conversation_id` maps to the API's `id`. Batch retrieval in v1 requires at least
one of `ids`, `user_id` or `application_id`. Omit the v2 `model` filter to list
across models; it no longer inserts the chat default into management requests.

Retrieve the existing conversation before replacing `messages`: update replaces
the entire history rather than appending. Confirm before deleting a conversation.
Only share after approving publication of a **public read-only snapshot**; sharing
again creates or refreshes that snapshot, and `unshare` revokes it.

Response fields differ by version: v1 batch retrieval returns `items` and `count`,
update returns `id`, `title` and `messages`, and delete returns `id` and `deleted`.
v2 batch retrieval returns `items` and `total`, share returns `id`, `share_id` and
`shared_at`, and update/delete/unshare return `id` and `success`. Retrieval returns
the saved conversation. The tools preserve these fields without renaming them.

See the [v1 API guide](https://platform.acedata.cloud/documents/aichat-conversations?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
and [v2 API guide](https://platform.acedata.cloud/documents/aichat2-conversations-integration?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
for the detailed schemas; check [current model pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
before generation. Native Gemini Generate Content pricing does not define the
price of Gemini models called through this AiChat wrapper.

### AiChat v2 agent iterations

`aichat_create_conversation_v2` accepts `max_turns` from 1 to 500. Omit it to use
the Backend default of 500. This limits agent iterations for one request, not
conversation-history length; `max_turns=1` prevents tool calls. Each model call
is billed by actual usage, and execution may end earlier due to timeouts,
authorization or other execution conditions.

## Supported Models

### OpenAI
- GPT-6.3 Astra: `gpt-6.3-astra`, available in both conversation tools and `aichat_create_message`. Keep the tool's own input format: conversations use `question`; native Messages requires `messages` and `max_tokens`. Existing defaults are unchanged. See [current model pricing](https://platform.acedata.cloud/services/openai?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen).
- GPT-5.6 Sol Fast: `gpt-5.6-sol-fast`, supported by both `aichat_create_conversation` and `aichat_create_conversation_v2`. Existing defaults are unchanged.
- GPT-5 series: gpt-5.5, gpt-5.4, gpt-5.2, gpt-5.1
- GPT-4.1 series: gpt-4.1, gpt-4.1-mini
- GPT-4o series: gpt-4o, gpt-4o-mini
- Public reasoning aliases such as `o3-all` and `o4-mini-all` require the v1 conversation tool. Use `aichat_list_models` for the exact choices per endpoint; do not strip alias suffixes.

### DeepSeek
- deepseek-v4.1-flash-1017, deepseek-v4.1-flash, deepseek-v4-flash, deepseek-flash, deepseek-v4-pro, deepseek-v3.2

### xAI
- grok-3

### Zhipu AI
- glm-5.4, glm-5.3-flash, glm-5.3-flashx, glm-5.3, glm-5.2, glm-5, glm-5-turbo, glm-5.1, glm-4.7, glm-4.6, glm-4.5, glm-4.5v, glm-3-turbo
- The three newest IDs work in both conversation tools and `aichat_create_message`; keep each tool's own input format and check account access.

### Google Gemini

`gemini-3.8-flash` is available through both conversation tools.
Use `aichat_create_conversation_v2` with `gemini-4-argon`, `gemini-4-carbon`,
`gemini-4-neon` or `gemini-4-hydrogen` in the `model` field.

```json
{"model":"gemini-4-argon","question":"Review this code and identify its key risks."}
```

Pass these arguments to `aichat_create_conversation_v2`. This uses
`/aichat2/conversations`, not native Gemini Generate Content or Google
Interactions. The MCP tool does not expose `max_tokens`, thinking-level or
explicit-cache controls; native endpoint capabilities do not imply those controls
are available through this conversation wrapper.

### Kimi (AiChat v2 only)

Use `aichat_create_conversation_v2` with `model="kimi-k3.1-pro"` to use Kimi
K3.1 Pro. `kimi-k3`, `kimi-k2.6`, and `kimi-k2.7-code` are also available; the default
model is still `gpt-4.1`. These models are not available through the v1 tool.

```json
{"model":"kimi-k3.1-pro","question":"Review this code and identify its key risks."}
```

Pass these arguments to `aichat_create_conversation_v2`. The tool calls
`/aichat2/conversations`, not `/kimi/chat/completions`, and does not expose the
latter endpoint's `reasoning_effort` control.

## MiMo integration status

The typed inputs include `mimo-v2.6-pro`, `mimo-v2.6-flash` and the v2 `mimo` group. Check the current model catalog, service status and account access before calling them. Initial scope is text, reasoning and function tools; built-in web search and multimodal inputs are not enabled.

## Client setup

[Glama](#glama) · [goose](#ace-data-cloud-in-goose)

### Hosted OAuth examples

The hosted service advertises OAuth metadata and Dynamic Client Registration (DCR). **DCR registers the client application; it is not an API key.** After you approve access, the client sends the resulting Bearer token to the MCP server. Browser sign-in still requires an AceDataCloud account. The hosted service can be metered: review [current service documentation](https://platform.acedata.cloud/documents/aichat?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing before a real operation. Do not configure both an OAuth login and a fixed `Authorization` header for the same server.

- **Claude and Claude Desktop chat:** Add a remote custom connector in `Customize → Connectors → Add custom connector`, enter `https://aichat.mcp.acedata.cloud/mcp`, select sign-in, and choose **Register automatically** if Claude asks how to register its OAuth client. Complete consent. Claude Desktop's local `claude_desktop_config.json` is a separate setup. [Claude connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).
- **Claude Code:** `claude mcp add --transport http --scope user aichat https://aichat.mcp.acedata.cloud/mcp`, then `claude mcp login aichat`. Check `/mcp`. [Claude Code MCP guide](https://code.claude.com/docs/en/mcp).
- **Cursor:** Add a remote server with only `https://aichat.mcp.acedata.cloud/mcp`. For a project, merge the entry below into `<project>/.cursor/mcp.json`; for personal use, use `~/.cursor/mcp.json`. [Cursor MCP guide](https://cursor.com/docs/mcp).
- **VS Code / Copilot:** Run **MCP: Add Server**, select HTTP, enter `https://aichat.mcp.acedata.cloud/mcp`, then finish the browser sign-in. New portable workspace configs use `<project>/.mcp.json`; the VS Code-specific format below uses `<project>/.vscode/mcp.json` or the user profile. Check **MCP: List Servers**. [VS Code MCP setup](https://code.visualstudio.com/docs/agent-customization/mcp-servers).
- **Codex:** `codex mcp add aichat --url https://aichat.mcp.acedata.cloud/mcp`, then `codex mcp login aichat`. Its user settings are in `~/.codex/config.toml`. [Official Codex MCP guide](https://developers.openai.com/codex/mcp/).

Cursor project config (OAuth):

```json
{
  "mcpServers": {
    "aichat": {"url": "https://aichat.mcp.acedata.cloud/mcp"}
  }
}
```

VS Code-specific workspace config (OAuth):

```json
{
  "servers": {
    "aichat": {"type": "http", "url": "https://aichat.mcp.acedata.cloud/mcp"}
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
claude mcp add --transport http --scope user aichat https://aichat.mcp.acedata.cloud/mcp \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN"
```

For a Claude Code project config, put a variable reference in `<project>/.mcp.json` and set that variable in the environment that launches Claude Code:

```json
{
  "mcpServers": {
    "aichat": {
      "type": "http",
      "url": "https://aichat.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

Cursor uses a different environment-variable syntax in `~/.cursor/mcp.json` or an uncommitted project config:

```json
{
  "mcpServers": {
    "aichat": {
      "url": "https://aichat.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${env:ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

In VS Code, run **MCP: Open User Configuration** and merge this server plus its masked input; `${input:...}` is for VS Code's user/workspace format and is not portable to the Agent Host `.mcp.json` format:

```json
{
  "inputs": [
    {"id": "acedata-aichat-token", "type": "promptString", "description": "AceDataCloud API token", "password": true}
  ],
  "servers": {
    "aichat": {
      "type": "http",
      "url": "https://aichat.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${input:acedata-aichat-token}"}
    }
  }
}
```

For **Cline**, use its MCP configuration UI or CLI file `~/.cline/data/settings/cline_mcp_settings.json`; its remote transport value is `streamableHttp`. For **JetBrains AI Assistant**, add a remote URL from **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**. For **Zed**, use a `context_servers` entry with the URL only for OAuth or add a local Bearer header. These clients have different configuration schemas; follow their current UI rather than copying another client's JSON. [Cline](https://docs.cline.bot/mcp/mcp-overview) · [JetBrains](https://www.jetbrains.com/help/ai-assistant/mcp.html) · [Zed](https://zed.dev/docs/ai/mcp).

### Local stdio

Install the package and give the local process an API token:

```bash
python -m pip install mcp-aichat
export ACEDATACLOUD_API_TOKEN='YOUR_API_TOKEN'
mcp-aichat
```

For Claude Desktop local MCP, merge this entry into the file opened by its developer settings (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS). `uvx` requires [uv](https://docs.astral.sh/uv/) on `PATH`:

```json
{
  "mcpServers": {
    "aichat": {
      "command": "uvx",
      "args": ["mcp-aichat"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_API_TOKEN"}
    }
  }
}
```

Keep this user-level file private. Self-hosted HTTP uses `mcp-aichat --transport http --port 8000`; expose it only with suitable network and TLS controls. Local execution still calls the AceDataCloud API.

### Glama

[![MCP AiChat Server remote MCP on Glama](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-aichat/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-aichat)

[![MCP AiChat Server MCP on Glama](https://glama.ai/mcp/servers/AceDataCloud/AiChatMCP/badges/score.svg)](https://glama.ai/mcp/servers/AceDataCloud/AiChatMCP)

### Ace Data Cloud in goose

[Named provider preset and upstream acceptance status](goose/README.md). This independently installed preset is not an official built-in provider.

## Documentation

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/aichat-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## License

MIT
