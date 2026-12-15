# WanMCP

A [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server for text-to-video and image-to-video generation using [Wan](https://wanx.aliyun.com/) through the [AceDataCloud API](https://platform.acedata.cloud?utm_source=github&utm_medium=referral&utm_campaign=evergreen).

<!-- mcp-name: io.github.AceDataCloud/mcp-wan -->

[![PyPI version](https://img.shields.io/pypi/v/mcp-wan.svg)](https://pypi.org/project/mcp-wan/)
[![PyPI downloads](https://img.shields.io/pypi/dm/mcp-wan.svg)](https://pypi.org/project/mcp-wan/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io)

[Connect](#connect-hosted-oauth-api-token-or-local-stdio) · [Tools](#tool-reference) · [Client setup](#client-setup)

## Connect: hosted OAuth, API token, or local stdio

The hosted endpoint is `https://wan.mcp.acedata.cloud/mcp`. Choose one route for the MCP client:

| Route | When to use it | Credential setup |
|---|---|---|
| [Hosted OAuth](#hosted-oauth-examples) | The client supports remote MCP OAuth | Add only the URL, then sign in to AceDataCloud and approve access. No token needs to be pasted into client configuration. |
| [Hosted API token](#hosted-api-token) | The client cannot finish OAuth, or you need an explicit integration credential | Send an AceDataCloud API token in the `Authorization: Bearer …` header. Keep it in a local secret store or environment variable. |
| [Local stdio](#local-stdio) | The client runs a local MCP process | Install `mcp-wan` and pass `ACEDATACLOUD_API_TOKEN` to that process. It still calls the AceDataCloud API. |

### Check before using the service

1. `https://wan.mcp.acedata.cloud/health` returning `{"status":"ok"}` checks endpoint reachability only.
2. Confirm that the MCP client loads tools. `wan_list_models` is a reference tool; it does not verify downstream API access or balance.
3. If you need a full API check, call `wan_generate_video` with your own valid input after reviewing [current service documentation](https://platform.acedata.cloud/documents/wan?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing. If the result contains a task ID, call `wan_get_task` on that same ID until terminal success or failure. Do not resubmit the operation just to check progress.

For **401**, check which auth route the client used and whether the token or OAuth session is valid. A **403** may mean an account permission or content moderation failure; read the returned error. Insufficient balance and downstream service failures need their own diagnosis. A listed tool or submitted task does not prove a successful result.

## Quickstart: Generate a video with the API

1. Sign in to [Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen). Initialize **General Application** if you don't have one.
2. Copy its **API Key** using the button marked **1**, then set `ACEDATACLOUD_API_TOKEN` locally. See the [detailed key guide](https://platform.acedata.cloud/documents/platform-credential-create?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and check [current Wan pricing](https://platform.acedata.cloud/services/wan?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen) before submitting.

![Copy the API key from the General Application card](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

Submit once. This [published Wan example](https://platform.acedata.cloud/documents/wan?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) shows a historical task and its result; use the ID returned by your own request.

```bash
curl --request POST 'https://api.acedata.cloud/wan/videos' \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --header 'Content-Type: application/json' \
  --data '{"model":"wan3.0-video","prompt":"A red ball on a white studio floor","duration":2,"resolution":"480P","ratio":"16:9","async":true}'
```

```json
{"task_id":"9478f7ee-5ebb-47ac-ab49-63fbb42d8233"}
```

Query that same ID. If pending, repeat only this lookup; don't submit another generation.

```bash
TASK_ID='9478f7ee-5ebb-47ac-ab49-63fbb42d8233' # Replace with your returned task_id
curl --request POST 'https://api.acedata.cloud/wan/tasks' \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN" \
  --header 'Content-Type: application/json' \
  --data "{\"action\":\"retrieve\",\"id\":\"$TASK_ID\"}"
```

Pending (response excerpt):

```json
{"id":"9478f7ee-5ebb-47ac-ab49-63fbb42d8233"}
```

Completed (response excerpt):

```json
{
  "id": "9478f7ee-5ebb-47ac-ab49-63fbb42d8233",
  "response": {
    "success": true,
    "task_id": "9478f7ee-5ebb-47ac-ab49-63fbb42d8233",
    "data": {
      "status": "succeeded",
      "video_url": "https://cdn.acedata.cloud/assets/examples/wan/92c7a0fc-5942-4539-81ee-37833c1e3c3b-aedee115fc1e.mp4"
    }
  }
}
```

Open `response.data.video_url` to play or download the finished clip. If `response.success` is false, read the task error instead.

## Features

- **Text to Video** - Create AI-generated videos from text prompts
- **Image to Video** - Generate videos using reference images
- **Multiple Models** - Wan 2.6, Wan 2.7, Wan 3 and HappyWan, including Wan 3 Prime and HappyWan Prime
- **Multiple Resolutions** - 480P (draft), 720P (default), 1080P (high quality)
- **Audio Support** - Generate videos with sound
- **Character Transfer** - Extract character appearance via reference videos (wan2.6-r2v)
- **Task Tracking** - Monitor generation progress and retrieve results

## Tool Reference

| Tool | Description |
|------|-------------|
| `wan_generate_video` | Generate AI video from a text prompt using Wan. |
| `wan_generate_video_from_image` | Generate AI video using a reference image as the starting frame. |
| `wan_generate_video_all_in_one` | Generate or edit using Wan 2.7, Wan 2.6 Reference Flash, Wan 3 or HappyWan. |
| `wan_get_task` | Query the status and result of a video generation task. |
| `wan_get_tasks_batch` | Query multiple video generation tasks at once. |
| `wan_list_models` | List all available Wan models for video generation. |
| `wan_list_resolutions` | List all available resolution options. |
| `wan_list_actions` | List all available Wan API actions and corresponding tools. |

## Available Models

| Model              | Description               | Use Case                                |
| ------------------ | ------------------------- | --------------------------------------- |
| `wan2.6-t2v`       | Text to video             | Generate video from text prompts        |
| `wan2.6-i2v`       | Image to video            | Standard image-to-video generation      |
| `wan2.6-r2v`       | Reference video-to-video  | Character extraction and transfer       |
| `wan2.6-i2v-flash` | Fast image to video       | Quick preview, lower quality            |
| `wan3.0-video`     | Text, frames or references | All-in-one generation with optional media |
| `wan3.0-video-prime` | Accelerated Wan 3 | Same Wan 3 inputs and duration limits |
| `happywan` | Text, frames, references, edit or extend | All-in-one HappyWan generation |
| `happywan-prime` | Accelerated HappyWan | Same HappyWan inputs and duration limits |

## API parameter behavior

`wan_generate_video` accepts `shot_type="single"` or `"multi"` for supported text-to-video models, matching the image tool and public API.

For Wan 2.7 and Wan 2.6 Reference Flash, use `wan_generate_video_all_in_one` and select the exact model below. These models use `720P` (default) or `1080P`.

| Model | Input | Duration |
| --- | --- | --- |
| `wan2.7-t2v` | Nonempty `prompt`; optional `audio_url`, no `media` | 2–15 seconds |
| `wan2.7-i2v` | One `first_frame` or `first_clip`, optionally `last_frame`; `driving_audio` only with `first_frame` | 2–15 seconds |
| `wan2.7-r2v` | Nonempty `prompt`, 1–5 `reference_image` or `reference_video` items, and optionally one `first_frame`. Set `reference_voice` on individual references when needed. | 2–15 seconds; at most 10 with video references |
| `wan2.7-videoedit` | One `video` (2–10 seconds) and up to four `reference_image` items. Use `audio_setting: "origin"` to keep source audio. | Omit or set `0` to keep the original length; 2–10 to trim |
| `wan2.6-r2v-flash` | Nonempty `prompt` and 1–5 image/video references, at most three videos. `audio: true` selects the sound tier. | 2–10 seconds |

Each `media` item has `type` and `url`. For the new reference and edit models, input video as well as output contributes to billing; inspect the completed task's `response.usage.billable_video_seconds` and `response.cost`.

Use `wan_generate_video_all_in_one` for Wan 3 or HappyWan, selecting the exact model ID above. Wan 3 accepts 2–30 seconds; HappyWan accepts 2–45 seconds; both accept `duration: -1` for automatic duration. Resolutions are `480P`, `720P` and `1080P`. Supply a nonempty prompt or media, and keep first/last frames separate from reference media.

HappyWan supports up to 50 reference images, 10 reference videos and 10 reference audio clips; video and audio each have a 45-second combined input limit. It supports `21:9` in addition to the Wan 3 ratios, but not `seed`, `file` or `link` media. For editing, provide a reference video, `reference_task_type: "edit"`, `ratio: "adaptive"` and `duration: -1`. Extension uses `reference_task_type: "extend"`, a reference video and adaptive ratio. Set `return_last_frame: true` for a final-frame URL, or `output_format: "mov"` instead of MP4.

Keep the original task ID and query `wan_get_task` to completion; for HappyWan read the finished video from `response.data.video_url` and the optional frame from `response.data.last_frame_url`. Reference-video billing uses input plus actual output seconds. Wan 3 Prime's `usage.served_model` identifies the public execution tier used for the final rate; check task `cost` and [current pricing](https://platform.acedata.cloud/services/wan?tab=pricing&utm_source=github&utm_medium=referral&utm_campaign=evergreen). See the [API guide](https://platform.acedata.cloud/documents/wan-videos?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for model-specific constraints.

## Client setup

[FastGPT](#fastgpt) · [Gemini CLI](#use-wan-in-gemini-cli) · [Glama](#glama) · [Kiro](#kiro)

### Hosted OAuth examples

The hosted service advertises OAuth metadata and Dynamic Client Registration (DCR). **DCR registers the client application; it is not an API key.** After you approve access, the client sends the resulting Bearer token to the MCP server. Browser sign-in still requires an AceDataCloud account. The hosted service can be metered: review [current service documentation](https://platform.acedata.cloud/documents/wan?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and displayed pricing before a real operation. Do not configure both an OAuth login and a fixed `Authorization` header for the same server.

- **Claude and Claude Desktop chat:** Add a remote custom connector in `Customize → Connectors → Add custom connector`, enter `https://wan.mcp.acedata.cloud/mcp`, select sign-in, and choose **Register automatically** if Claude asks how to register its OAuth client. Complete consent. Claude Desktop's local `claude_desktop_config.json` is a separate setup. [Claude connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp).
- **Claude Code:** `claude mcp add --transport http --scope user wan https://wan.mcp.acedata.cloud/mcp`, then `claude mcp login wan`. Check `/mcp`. [Claude Code MCP guide](https://code.claude.com/docs/en/mcp).
- **Cursor:** Add a remote server with only `https://wan.mcp.acedata.cloud/mcp`. For a project, merge the entry below into `<project>/.cursor/mcp.json`; for personal use, use `~/.cursor/mcp.json`. [Cursor MCP guide](https://cursor.com/docs/mcp).
- **VS Code / Copilot:** Run **MCP: Add Server**, select HTTP, enter `https://wan.mcp.acedata.cloud/mcp`, then finish the browser sign-in. New portable workspace configs use `<project>/.mcp.json`; the VS Code-specific format below uses `<project>/.vscode/mcp.json` or the user profile. Check **MCP: List Servers**. [VS Code MCP setup](https://code.visualstudio.com/docs/agent-customization/mcp-servers).
- **Codex:** `codex mcp add wan --url https://wan.mcp.acedata.cloud/mcp`, then `codex mcp login wan`. Its user settings are in `~/.codex/config.toml`. [Official Codex MCP guide](https://developers.openai.com/codex/mcp/).

Cursor project config (OAuth):

```json
{
  "mcpServers": {
    "wan": {"url": "https://wan.mcp.acedata.cloud/mcp"}
  }
}
```

VS Code-specific workspace config (OAuth):

```json
{
  "servers": {
    "wan": {"type": "http", "url": "https://wan.mcp.acedata.cloud/mcp"}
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
claude mcp add --transport http --scope user wan https://wan.mcp.acedata.cloud/mcp \
  --header "Authorization: Bearer $ACEDATACLOUD_API_TOKEN"
```

For a Claude Code project config, put a variable reference in `<project>/.mcp.json` and set that variable in the environment that launches Claude Code:

```json
{
  "mcpServers": {
    "wan": {
      "type": "http",
      "url": "https://wan.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

Cursor uses a different environment-variable syntax in `~/.cursor/mcp.json` or an uncommitted project config:

```json
{
  "mcpServers": {
    "wan": {
      "url": "https://wan.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${env:ACEDATACLOUD_API_TOKEN}"}
    }
  }
}
```

In VS Code, run **MCP: Open User Configuration** and merge this server plus its masked input; `${input:...}` is for VS Code's user/workspace format and is not portable to the Agent Host `.mcp.json` format:

```json
{
  "inputs": [
    {"id": "acedata-wan-token", "type": "promptString", "description": "AceDataCloud API token", "password": true}
  ],
  "servers": {
    "wan": {
      "type": "http",
      "url": "https://wan.mcp.acedata.cloud/mcp",
      "headers": {"Authorization": "Bearer ${input:acedata-wan-token}"}
    }
  }
}
```

For **Cline**, use its MCP configuration UI or CLI file `~/.cline/data/settings/cline_mcp_settings.json`; its remote transport value is `streamableHttp`. For **JetBrains AI Assistant**, add a remote URL from **Settings → Tools → AI Assistant → Model Context Protocol (MCP)**. For **Zed**, use a `context_servers` entry with the URL only for OAuth or add a local Bearer header. These clients have different configuration schemas; follow their current UI rather than copying another client's JSON. [Cline](https://docs.cline.bot/mcp/mcp-overview) · [JetBrains](https://www.jetbrains.com/help/ai-assistant/mcp.html) · [Zed](https://zed.dev/docs/ai/mcp).

### Local stdio

Install the package and give the local process an API token:

```bash
python -m pip install mcp-wan
export ACEDATACLOUD_API_TOKEN='YOUR_API_TOKEN'
mcp-wan
```

For Claude Desktop local MCP, merge this entry into the file opened by its developer settings (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS). `uvx` requires [uv](https://docs.astral.sh/uv/) on `PATH`:

```json
{
  "mcpServers": {
    "wan": {
      "command": "uvx",
      "args": ["mcp-wan"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_API_TOKEN"}
    }
  }
}
```

Keep this user-level file private. Self-hosted HTTP uses `mcp-wan --transport http --port 8000`; expose it only with suitable network and TLS controls. Local execution still calls the AceDataCloud API.

### FastGPT

[Install Wan and run your first workflow](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/README.md) · [中文图文教程](https://github.com/AceDataCloud/MCPs/blob/main/wan/fastgpt/README_zh_CN.md)

### Use Wan in Gemini CLI

Install the extension with `gemini extensions install https://github.com/AceDataCloud/WanMCP`. In an interactive Gemini CLI session, run `/mcp auth wan`. Sign in to Ace Data Cloud in your browser and approve access. Return to the session and run `/mcp list` to confirm the connection.

Inside Gemini CLI, run `/wan-check` for a read-only reference check. Generation uses your application’s Credits. Submit once, save the task ID and retrieve the original task for the result.

To upgrade an existing installation, run `gemini extensions list`, find the installed name for this repository, then run `gemini extensions update <installed-name>` and start a new session.

### Glama

[![WanMCP remote MCP on Glama](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-wan/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.AceDataCloud/mcp-wan)

[![WanMCP MCP on Glama](https://glama.ai/mcp/servers/AceDataCloud/WanMCP/badges/score.svg)](https://glama.ai/mcp/servers/AceDataCloud/WanMCP)

### Kiro

[![Add Wan to Kiro](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=acedatacloud-wan&config=%7B%22url%22%3A%22https%3A%2F%2Fwan.mcp.acedata.cloud%2Fmcp%22%2C%22headers%22%3A%7B%22Authorization%22%3A%22Bearer%20%24%7BACEDATACLOUD_API_TOKEN%7D%22%7D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

See the [Kiro setup guide](https://github.com/AceDataCloud/WanMCP/blob/main/readme/KIRO.md) for credentials, the first model lookup, and the pinned local package.

## Configuration

### Environment Variables

| Variable                    | Description                 | Default                     |
| --------------------------- | --------------------------- | --------------------------- |
| `ACEDATACLOUD_API_TOKEN`    | API token from AceDataCloud | **Required**                |
| `ACEDATACLOUD_API_BASE_URL` | API base URL                | `https://api.acedata.cloud` |
| `WAN_DEFAULT_MODEL`         | Default video model         | `wan2.6-t2v`                |
| `WAN_DEFAULT_RESOLUTION`    | Default resolution          | `720P`                      |
| `WAN_REQUEST_TIMEOUT`       | Request timeout in seconds  | `1800`                      |
| `LOG_LEVEL`                 | Logging level               | `INFO`                      |

### Command Line Options

```bash
mcp-wan --help

Options:
  --version          Show version
  --transport        Transport mode: stdio (default) or http
  --port             Port for HTTP transport (default: 8000)
```

## API Reference

This server wraps the AceDataCloud Wan API:

- Wan Videos API - Video generation (text2video, image2video)
- Wan Tasks API - Task queries

## Documentation

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/wan-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Development

### Setup Development Environment

```bash
# Clone repository
git clone https://github.com/AceDataCloud/WanMCP.git
cd WanMCP

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# Install with dev dependencies
pip install -e ".[dev,test]"
```

### Run Tests

```bash
# Run unit tests
pytest

# Run with coverage
pytest --cov=core --cov=tools

# Run integration tests (requires API token)
pytest tests/test_integration.py -m integration
```

### Code Quality

```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type check
mypy core tools
```

### Build & Publish

```bash
# Install build dependencies
pip install -e ".[release]"

# Build package
python -m build

# Upload to PyPI
twine upload dist/*
```

## Project Structure

```
WanMCP/
├── core/                   # Core modules
│   ├── __init__.py
│   ├── client.py          # HTTP client for Wan API
│   ├── config.py          # Configuration management
│   ├── exceptions.py      # Custom exceptions
│   ├── oauth.py           # OAuth 2.1 provider
│   ├── server.py          # MCP server initialization
│   ├── types.py           # Type definitions
│   └── utils.py           # Utility functions
├── tools/                  # MCP tool definitions
│   ├── __init__.py
│   ├── video_tools.py     # Video generation tools
│   ├── task_tools.py      # Task query tools
│   └── info_tools.py      # Information tools
├── prompts/                # MCP prompts
│   └── __init__.py        # Prompt templates
├── tests/                  # Test suite
│   ├── conftest.py
│   └── __init__.py
├── deploy/                 # Deployment configs
│   └── production/
│       ├── deployment.yaml
│       ├── ingress.yaml
│       └── service.yaml
├── .env.example           # Environment template
├── CHANGELOG.md
├── Dockerfile             # Docker image for HTTP mode
├── docker-compose.yaml    # Docker Compose config
├── LICENSE
├── main.py                # Entry point
├── pyproject.toml         # Project configuration
└── README.md
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

## Links

- [AceDataCloud Platform](https://platform.acedata.cloud?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
- [Wan AI](https://wanx.aliyun.com/)
- [Model Context Protocol](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

---

Made with love by [AceDataCloud](https://platform.acedata.cloud?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## License

MIT License - see [LICENSE](LICENSE) for details.

## HappyWan Standard

Call `wan_generate_video_all_in_one` with `model="happywan"`, `prompt`, `resolution="480P"` and `duration=2`.
Use `reference_task_type` for editing or extension, `output_format` for MOV, and `return_last_frame` for the final image. Supply frame or reference assets through `media`. Retrieve the returned ID using `wan_get_task`.

The same tool accepts `happywan-prime` and `wan3.0-video-prime`. HappyWan Prime meters reference input and generated video separately. Wan 3 Prime reports the actual serving model in `usage.served_model`.
