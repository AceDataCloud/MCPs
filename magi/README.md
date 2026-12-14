# MAGI Video MCP

Generate a 4–30 second 1080p video using MAGI-2 from text, frames, or reference media. Existing tasks can be retrieved individually or in batches.

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/magi-mcp?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Run locally

Copy the General Application API key from [Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen) and provide it to your MCP client's local environment as `ACEDATACLOUD_API_TOKEN`. Install from this directory with `python -m pip install .`. Configure your client with command `mcp-magi` and no arguments for stdio.

## Tools

| Tool | Result |
|---|---|
| `magi_generate_video` | Submits one paid task and returns its task ID. A four-second clip costs 3.52 Credits at list price. |
| `magi_get_task` | Reads by task ID or trace ID. On completion open `response.data.video_url`. |
| `magi_get_tasks_batch` | Reads 1–100 task IDs in order, preserving missing items as null. |

Ask for an existing task first when a task ID is available. If a submission times out, recover its task or trace ID before making another generation request.

## Host the server

Configure `MCP_SERVER_URL` and the registered `ACEDATACLOUD_OAUTH_CLIENT_ID` for the deployment. Set up the Redis OAuth state as in `deploy/` for multiple replicas. Run `mcp-magi --transport http --port 8000`. Clients connect at `/mcp`, sign in using OAuth or provide their own bearer token. A read-only server card is served at `/.well-known/mcp/server-card.json`.

<!-- mcp-name: io.github.AceDataCloud/mcp-magi -->
