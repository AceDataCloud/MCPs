# ACE Music MCP

Use ACE Music from any Model Context Protocol (MCP) client to create songs from an idea or custom lyrics, import reference audio, cover a track, blend two tracks, and retrieve the original task through Ace Data Cloud.

[中文安装指南](https://github.com/AceDataCloud/AceMusicMCP/blob/main/readme/README_zh_Hans.md) · [Ecosystem directory](https://github.com/AceDataCloud/AceMusicMCP/blob/main/ECOSYSTEM.md)

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/mcp-acemusic?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

[Connect](#connect-to-ace-music) · [Tools](#tools) · [Client setup](#client-setup)

## Connect to ACE Music

- **Remote MCP clients** use the Streamable HTTP URL `https://acemusic.mcp.acedata.cloud/mcp`. Choose the client's OAuth sign-in flow or configure a Bearer application API key in its private credential settings. The [server card](https://acemusic.mcp.acedata.cloud/.well-known/mcp/server-card.json) lists the available tools.
- **Local stdio clients** launch the [published Python package](https://pypi.org/project/mcp-acemusic/) with command `uvx` and argument `mcp-acemusic`. Supply `ACEDATACLOUD_API_TOKEN` through the client's private environment settings.

Get an application API key in [Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen). A general application with ACE Music access or a dedicated ACE Music application can run the tools. For a first read-only check, call `acemusic_list_models`. To retrieve an existing task, call `acemusic_get_task` with its original ID. To add the companion instructions to an agent, install the [ACE Music Skill](https://skills.sh/acedatacloud/skills/ace-music).

## Tools

| Tool | Purpose |
| --- | --- |
| `acemusic_generate_music` | One paid idea-to-song submission |
| `acemusic_generate_custom_music` | One paid submission with lyrics, style and title |
| `acemusic_upload_asset` | Separately priced MIDI or video import |
| `acemusic_get_asset` | Free lookup by platform asset ID |
| `acemusic_list_assets` | Free paginated asset history with optional type filter |
| `acemusic_upload_audio` | Separate priced single-track import from a public HTTPS MP3 URL |
| `acemusic_cover_audio` | One paid cover submission using an owned platform audio ID |
| `acemusic_mashup_audio` | One paid submission using two or three compatible owned platform audio IDs |
| `acemusic_generate_lyrics` | Separately priced title/lyrics assistant |
| `acemusic_get_task` | Free authenticated lookup of the original task |
| `acemusic_get_tasks_batch` | Query up to 50 original tasks |
| `acemusic_list_tasks` | Paginated caller history |
| `acemusic_list_models` | Local model discovery |
| `acemusic_get_capabilities` | Supported workflows and recovery boundaries |

MIDI, image and video are available for import and reference generation. v1.1 custom generation, cover and mashup accept optional integer `style_influence` (1–100, default 80). Import each new reference once. Read the completed import with `acemusic_get_task`, then pass its `response.data.id` and `response.data.type` as `asset_id` and `asset_type` to `acemusic_generate_music` in v1.1 idea mode. Asset details and history use the free asset tools. Reuse an image's asset ID while its status is `available`; if it expires, re-import the original image and use the new ID. Each new generation is separately priced.


Models: `acemusic-v1.1` (default), `acemusic-v1`. A music task targets two MP3 candidates. Use lyrics section markers such as `[Verse]` and `[Chorus]`; the platform request field is `lyric`, not `lyrics`.

Save `task_id` immediately. Poll the same task every 10 seconds while it is pending. Partial failure is terminal and may include a playable candidate. A nonempty URL or a task ID alone does not mean full success. If the status is `submission_unknown`, stop polling, check `response.error`, and contact support with the task and trace IDs. Do not resubmit. If a timeout occurs before a task ID arrives, check task history before taking further action.

Webhooks can also report `submission_unknown`. Read `error.code` and `error.message` in callbacks and direct responses, and deduplicate callbacks by both `task_id` and `status` so a later status is not discarded. Custom generation, cover and mashup accept up to 1,000 Unicode code points in `style` after trimming whitespace. See the [audio API guide](https://platform.acedata.cloud/documents/acemusic-audios-integration?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for input and error details.

Cover and mashup require `acemusic-v1.1`, supplied lyrics/style and compatible caller-owned platform audio IDs. `audio_influence` accepts 1–100 (default 60); title is optional for these actions. Upload is explicit and separately priced, with one delivered track. It accepts a public HTTPS MP3 URL and an optional owned audio ID anchor; it never creates a cover implicitly. Continuation, stems, voice cloning, WAV, MIDI and video export remain unsupported. Check [current pricing](https://platform.acedata.cloud/services/024e09b4-52cf-5e98-a91a-efedf43104c4?utm_source=github&utm_medium=referral&utm_campaign=evergreen) before submitting; task lookup is free and still requires authorization.

## Client setup

[FastGPT](#fastgpt) · [Gemini CLI](#use-ace-music-in-gemini-cli) · [Glama](#glama) · [Kiro and LangBot](#kiro-and-langbot) · [Langflow](#langflow) · [Other integrations](#other-integrations) · [VS Code](#vs-code)

### FastGPT

[Install ACE Music and run your first workflow](https://github.com/AceDataCloud/MCPs/blob/main/acemusic/fastgpt/README.md) · [中文图文教程](https://github.com/AceDataCloud/MCPs/blob/main/acemusic/fastgpt/README_zh_CN.md)

### Use ACE Music in Gemini CLI

Install the extension with `gemini extensions install https://github.com/AceDataCloud/AceMusicMCP`. In an interactive Gemini CLI session, run `/mcp auth acemusic`. Sign in to Ace Data Cloud in your browser and approve access. Return to the session and run `/mcp list` to confirm the connection.

Inside Gemini CLI, run `/acemusic-check` for a read-only reference check. Generation uses your application’s Credits. Submit once, save the task ID and retrieve the original task for the result.

To upgrade an existing installation, run `gemini extensions list`, find the installed name for this repository, then run `gemini extensions update <installed-name>` and start a new session.

### Glama

[Glama setup guide](https://github.com/AceDataCloud/AceMusicMCP/blob/main/readme/GLAMA.md)

[![ACE Music MCP on Glama](https://glama.ai/mcp/servers/AceDataCloud/AceMusicMCP/badges/score.svg)](https://glama.ai/mcp/servers/AceDataCloud/AceMusicMCP)

### Kiro and LangBot

[![Add ACE Music to Kiro](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=ace-music&config=%7B%22url%22%3A%22https%3A%2F%2Facemusic.mcp.acedata.cloud%2Fmcp%22%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

In Kiro, review the server URL and complete the OAuth sign-in for your own Ace
application. Start with `acemusic_list_models`. Music generation and uploads spend
credits. The install link leaves tool auto-approval empty.

In LangBot, add a **Remote** MCP server using
`https://acemusic.mcp.acedata.cloud/mcp`. In your private connection settings,
set the `Authorization` header to `Bearer <your Ace application token>`.
Select **Test**, confirm that `acemusic_list_models` is available, then enable
the server for your intended agent. Retrieve existing work with
`acemusic_get_task` and the original task ID.

Read the [privacy policy](https://platform.acedata.cloud/privacy?utm_source=github&utm_medium=referral&utm_campaign=evergreen). For setup or
billing help, contact [Ace Data Cloud support](https://github.com/AceDataCloud/AceMusicMCP/issues).
Keep tokens, private task IDs and audio out of public support tickets.

### Langflow

Install the [native Langflow components](langflow/README.md) for saved canvas workflows. Agent flows can also connect this MCP server through Langflow’s MCP Tools component.

### Other integrations

[REST API, OpenAPI and examples](https://github.com/AceDataCloud/ACEMusicAPI) · [CLI](https://github.com/AceDataCloud/AceMusicCli) · [Python, TypeScript and Go SDKs](https://github.com/AceDataCloud/SDK) · [n8n community node](https://github.com/AceDataCloud/ACEMusicN8N)

[goose plugin](https://github.com/AceDataCloud/AceMusicMCP/blob/main/goose/README.md) · [Cline](https://github.com/AceDataCloud/AceMusicMCP/blob/main/docs/cline.md) · [Kilo Code](https://github.com/AceDataCloud/AceMusicMCP/blob/main/kilo/README.md) · [LobeHub](https://github.com/AceDataCloud/AceMusicMCP/blob/main/lobehub/README.md)

### VS Code

Install the [ACE Music extension](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-acemusic), which registers the hosted server.

## Development and deployment

Run `ruff check .`, `ruff format --check .`, `mypy core tools main.py`, `pytest`, and `python -m build`. Tests mock HTTP and do not spend account credit.

`deploy/production` targets the shared `nginx-router` ingress. Provision `mcp-acemusic-oauth-state` with `state_key`, the shared OAuth Redis secret, DNS/TLS and package/image publication before enabling the hosted entry. `deploy/run.sh` uses the repository's normal release mechanism.

<!-- mcp-name: io.github.AceDataCloud/mcp-acemusic -->


The official ACE Music icon comes from the immutable CDN URL and SHA256 in
`brand-assets.json`. VS Code and JetBrains builds download and verify that asset
before packaging; generated icon files are ignored and are not source assets.
