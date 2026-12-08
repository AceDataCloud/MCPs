# HappyHorse

Model Context Protocol server for Happy Horse AI video generation and editing through the
[Ace Data Cloud](https://platform.acedata.cloud/documents/happyhorse?utm_source=github&utm_medium=referral&utm_campaign=evergreen) API.

[简体中文安装与首用指南](https://github.com/AceDataCloud/HappyHorseMCP/blob/main/readme/README_zh_Hans.md)

<!-- mcp-name: io.github.AceDataCloud/mcp-happyhorse -->

[![PyPI](https://img.shields.io/pypi/v/mcp-happyhorse.svg)](https://pypi.org/project/mcp-happyhorse/)
[![Python](https://img.shields.io/pypi/pyversions/mcp-happyhorse.svg)](https://pypi.org/project/mcp-happyhorse/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[Connect](#connect-hosted-oauth-api-token-or-local-stdio) · [Tools](#tools) · [Client setup](#client-setup)

## Connect: hosted OAuth, API token, or local stdio

The hosted endpoint is `https://happyhorse.mcp.acedata.cloud/mcp`. Choose one route for the MCP client:

| Route | When to use it | Credential setup |
|---|---|---|
| [Hosted OAuth](#hosted-oauth-examples) | The client supports remote MCP OAuth | Add only the URL, then sign in to AceDataCloud and approve access. No token needs to be pasted into client configuration. |
| [Hosted API token](#hosted-api-token) | The client cannot finish OAuth, or you need an explicit integration credential | Send an AceDataCloud API token in the `Authorization: Bearer …` header. Keep it in a local secret store or environment variable. |
| [Local stdio](#local-stdio) | The client runs a local MCP process | Install `mcp-happyhorse` and pass `ACEDATACLOUD_API_TOKEN` to that process. It still calls the AceDataCloud API. |

### Check before using the service

1. `https://happyhorse.mcp.acedata.cloud/health` returning `{"status":"ok"}` checks endpoint reachability only.
2. Confirm that the MCP client loads tools. `happyhorse_list_models` is a reference tool; it does not verify downstream API access or balance.
3. If you need a full API check, call `happyhorse_generate_video` with your own valid input after reviewing [current service documentation](https://platform.acedata.cloud/documents/happyhorse?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing. If the result contains a task ID, call `happyhorse_get_task` on that same ID until terminal success or failure. Do not resubmit the operation just to check progress.

For **401**, check which auth route the client used and whether the token or OAuth session is valid. A **403** may mean an account permission or content moderation failure; read the returned error. Insufficient balance and downstream service failures need their own diagnosis. A listed tool or submitted task does not prove a successful result.

## Capabilities

- Text-to-video generation
- First-frame image-to-video animation
- Reference-to-video generation with 1-9 subject or style images
- Video editing with up to 5 reference images
- 720P and 1080P output
- Single and batch task polling
- Local stdio and hosted Streamable HTTP/SSE transports
- Direct Bearer token and AceDataCloud OAuth authentication

## Tools

| Tool | Purpose |
|---|---|
| `happyhorse_generate_video` | Generate a video from text |
| `happyhorse_generate_video_from_image` | Animate one first-frame image |
| `happyhorse_generate_video_from_references` | Generate from 1-9 reference images |
| `happyhorse_edit_video` | Edit a source video with up to 5 references |
| `happyhorse_get_task` | Query one task |
| `happyhorse_get_tasks_batch` | Query multiple tasks |
| `happyhorse_list_models` | List valid models for each action |

Generation tools submit asynchronously when no `callback_url` is supplied. Keep the returned
`task_id`, wait about 15 seconds, then call `happyhorse_get_task` until the response contains a
final `video_url` or terminal error.

## Models

| Action | Models | Default |
|---|---|---|
| Text-to-video | `happyhorse-1.0-t2v`, `happyhorse-1.1-t2v` | `happyhorse-1.1-t2v` |
| Image-to-video | `happyhorse-1.0-i2v`, `happyhorse-1.1-i2v` | `happyhorse-1.1-i2v` |
| Reference-to-video | `happyhorse-1.0-r2v`, `happyhorse-1.1-r2v` | `happyhorse-1.1-r2v` |
| Video edit | `happyhorse-1.0-video-edit` | `happyhorse-1.0-video-edit` |

Generation duration is 3-15 seconds. Supported resolutions are `720P` and `1080P`. Text and
reference generation support `16:9`, `9:16`, `1:1`, `4:3`, and `3:4`. Image-to-video follows the
input image ratio. Video-edit duration follows the source video.

## Example Requests

Ask your MCP client:

> Generate a 720P, 9:16 video of a white horse crossing a snowy ridge at sunrise.

> Animate https://example.com/horse.jpg with a slow camera push and wind moving the mane.

> Edit https://example.com/source.mp4 to preserve the camera motion but apply the costume style
> from https://example.com/reference.jpg. Keep the original audio.

## API parameter behavior

Video editing inherits duration and aspect ratio from the source video. The compatibility `duration` and `ratio` arguments are ignored and are not forwarded. Image animation inherits its source image aspect ratio. Editing is billed by the combined input and output video duration, not a requested generation duration.

## Client setup

[Cline](#cline-setup--cline-图文接入) · [FastGPT](#fastgpt) · [Gemini CLI](#use-happyhorse-in-gemini-cli) · [Glama](#use-happyhorse-in-glama) · [goose](#happyhorse-in-goose) · [Kiro](#kiro) · [MCP Registry](#find-the-happyhorse-integration-in-the-official-mcp-registry)

### Hosted OAuth examples

The hosted service advertises OAuth metadata and Dynamic Client Registration (DCR). **DCR registers the client application; it is not an API key.** After you approve access, the client sends the resulting Bearer token to the MCP server. Browser sign-in still requires an AceDataCloud account. The hosted service can be metered: review [current service documentation](https://platform.acedata.cloud/documents/happyhorse?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing before a real operation. Do not configure both an OAuth login and a fixed `Authorization` header for the same server.

- **Claude and Claude Desktop chat:** Add a remote custom connector in `Customize → Connectors → Add custom connector`, enter `https://happyhorse.mcp.acedata.cloud/mcp`, select sign-in, and choose **Register automatically** if Claude asks how to register its OAuth client. Complete consent. Claude Desktop's local `claude_desktop_config.json` is a separate setup. [Claude connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).
- **Claude Code:** `claude mcp add --transport http --scope user happyhorse https://happyhorse.mcp.acedata.cloud/mcp`, then `claude mcp login happyhorse`. Check `/mcp`. [Claude Code MCP guide](https://code.claude.com/docs/en/mcp).
- **Cursor:** Add a remote server with only `https://happyhorse.mcp.acedata.cloud/mcp`. For a project, merge the entry below into `<project>/.cursor/mcp.json`; for personal use, use `~/.cursor/mcp.json`. [Cursor MCP guide](https://cursor.com/docs/mcp).
- **VS Code / Copilot:** Run **MCP: Add Server**, select HTTP, enter `https://happyhorse.mcp.acedata.cloud/mcp`, then finish the browser sign-in. New portable workspace configs use `<project>/.mcp.json`; the VS Code-specific format below uses `<project>/.vscode/mcp.json` or the user profile. Check **MCP: List Servers**. [VS Code MCP setup](https://code.visualstudio.com/docs/agent-customization/mcp-servers).
- **Codex:** `codex mcp add happyhorse --url https://happyhorse.mcp.acedata.cloud/mcp`, then `codex mcp login happyhorse`. Its user settings are in `~/.codex/config.toml`. [Official Codex MCP guide](https://developers.openai.com/codex/mcp/).

Cursor project config (OAuth):

```json
{
  "mcpServers": {
    "happyhorse": {"url": "https://happyhorse.mcp.acedata.cloud/mcp"}
  }
}
```

VS Code-specific workspace config (OAuth):

```json
{
  "servers": {
    "happyhorse": {"type": "http", "url": "https://happyhorse.mcp.acedata.cloud/mcp"}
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
claude mcp add --transport http --scope user happyhorse https://happyhorse.mcp.acedata.cloud/mcp \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN"
```

For a Claude Code project config, put a variable reference in `<project>/.mcp.json` and set that variable in the environment that launches Claude Code:

```json
{
  "mcpServers": {
    "happyhorse": {
      "type": "http",
      "url": "https://happyhorse.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

Cursor uses a different environment-variable syntax in `~/.cursor/mcp.json` or an uncommitted project config:

```json
{
  "mcpServers": {
    "happyhorse": {
      "url": "https://happyhorse.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${env:ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

In VS Code, run **MCP: Open User Configuration** and merge this server plus its masked input; `${input:...}` is for VS Code's user/workspace format and is not portable to the Agent Host `.mcp.json` format:

```json
{
  "inputs": [
    {"id": "acedata-happyhorse-token", "type": "promptString", "description": "AceDataCloud API token", "password": true}
  ],
  "servers": {
    "happyhorse": {
      "type": "http",
      "url": "https://happyhorse.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${input:acedata-happyhorse-token}"}
    }
  }
}
```

For **Cline**, use its MCP configuration UI or CLI file `~/.cline/data/settings/cline_mcp_settings.json`; its remote transport value is `streamableHttp`. For **JetBrains AI Assistant**, add a remote URL from **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**. For **Zed**, use a `context_servers` entry with the URL only for OAuth or add a local Bearer header. These clients have different configuration schemas; follow their current UI rather than copying another client's JSON. [Cline](https://docs.cline.bot/mcp/mcp-overview) · [JetBrains](https://www.jetbrains.com/help/ai-assistant/mcp.html) · [Zed](https://zed.dev/docs/ai/mcp).

### Local stdio

Install the package and give the local process an API token:

```bash
python -m pip install mcp-happyhorse
export ACEDATACLOUD_API_TOKEN='YOUR_API_TOKEN'
mcp-happyhorse
```

For Claude Desktop local MCP, merge this entry into the file opened by its developer settings (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS). `uvx` requires [uv](https://docs.astral.sh/uv/) on `PATH`:

```json
{
  "mcpServers": {
    "happyhorse": {
      "command": "uvx",
      "args": ["mcp-happyhorse"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_API_TOKEN"}
    }
  }
}
```

Keep this user-level file private. Self-hosted HTTP uses `mcp-happyhorse --transport http --port 8000`; expose it only with suitable network and TLS controls. Local execution still calls the AceDataCloud API.

### Cline setup / Cline 图文接入

[HappyHorse — English guide](https://github.com/AceDataCloud/MCPs/blob/4a2fb4e17d322bc22c5742ab3a5bd48b24ec5bdc/happyhorse/docs/cline.md) · [完整中文图文步骤](https://github.com/AceDataCloud/MCPs/blob/4a2fb4e17d322bc22c5742ab3a5bd48b24ec5bdc/happyhorse/docs/cline.md#中文步骤). The Cline marketplace submission is pending review as of 2026-10-18; the guide labels the manual fallback separately. / Cline 官方目录投稿仍待审核，手动接入不等于已上架。

### FastGPT

[Install HappyHorse and run your first workflow](https://github.com/AceDataCloud/MCPs/blob/main/happyhorse/fastgpt/README.md) · [中文图文教程](https://github.com/AceDataCloud/MCPs/blob/main/happyhorse/fastgpt/README_zh_CN.md)

### Use HappyHorse in Gemini CLI

Install the extension with `gemini extensions install https://github.com/AceDataCloud/HappyHorseMCP`. In an interactive Gemini CLI session, run `/mcp auth happyhorse`. Sign in to Ace Data Cloud in your browser and approve access. Return to the session and run `/mcp list` to confirm the connection.

Inside Gemini CLI, run `/happyhorse-check` for a read-only reference check. Generation uses your application’s Credits. Submit once, save the task ID and retrieve the original task for the result.

To upgrade an existing installation, run `gemini extensions list`, find the installed name for this repository, then run `gemini extensions update <installed-name>` and start a new session. After upgrading, authorize the renamed connection with `/mcp auth happyhorse`.

### Use HappyHorse in Glama

Find the Ace-provided [HappyHorse source listing](https://glama.ai/mcp/servers/AceDataCloud/HappyHorseMCP) or [remote connector](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-happyhorse). Follow the [Glama installation, API Token and first-use guide](https://github.com/AceDataCloud/HappyHorseMCP/blob/main/readme/GLAMA.md). Public discovery and a successful personal connection are separate checks; generation uses your Ace account balance.

### HappyHorse in goose

Use the independent **HappyHorse** native goose plugin: [install and API Token guide](goose/README.md) · [简体中文](goose/README_zh_Hans.md). It reuses this MCP server and does not imply goose Marketplace or default-provider inclusion.

### Kiro

[![Add HappyHorse to Kiro](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=acedatacloud-happyhorse&config=%7B%22url%22%3A%22https%3A%2F%2Fhappyhorse.mcp.acedata.cloud%2Fmcp%22%2C%22headers%22%3A%7B%22Authorization%22%3A%22Bearer%20%24%7BACEDATACLOUD_API_TOKEN%7D%22%7D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

See the [Kiro setup guide](https://github.com/AceDataCloud/HappyHorseMCP/blob/main/readme/KIRO.md) for credentials, the first model lookup, and the pinned local package.

### Find the HappyHorse integration in the official MCP Registry

Open [HappyHorse in the official MCP Registry](https://registry.modelcontextprotocol.io/?q=io.github.AceDataCloud%2Fmcp-happyhorse), expand the matching `io.github.AceDataCloud` entry, and use its **Packages** or **Remotes** installation information in a client that consumes MCP catalogs. This is the HappyHorse integration provided by Ace Data Cloud; it is not an endorsement by the model vendor. The Registry is a directory, not the app that runs a tool.

Search for `mcp-happyhorse` (or `io.github.AceDataCloud/mcp-happyhorse`) to locate the exact entry. The official Registry search currently matches server names; spaces in a display title do not create extra search aliases. If your client does not consume the catalog, use the client-specific connection instructions below and check **Applications → General application** for your token, service permissions, balance and current price. Keep the original task ID when checking asynchronous results.

## Environment

| Variable | Default | Purpose |
|---|---|---|
| `ACEDATACLOUD_API_TOKEN` | none | API token for local stdio mode |
| `ACEDATACLOUD_API_BASE_URL` | `https://api.acedata.cloud` | API origin |
| `HAPPYHORSE_REQUEST_TIMEOUT` | `60` | HTTP request timeout in seconds |
| `MCP_TRANSPORT` | `stdio` | `stdio` or `http` |
| `MCP_SERVER_URL` | none | Public URL that enables hosted OAuth |
| `LOG_LEVEL` | `INFO` | Logging level |

## Documentation

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/happyhorse-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Development

```bash
pip install -e ".[all]"
pytest --cov=core --cov=tools
ruff check .
mypy core tools main.py
```

## License

[MIT](LICENSE)
