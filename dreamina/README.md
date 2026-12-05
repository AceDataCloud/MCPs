# Dreamina MCP

<!-- mcp-name: io.github.AceDataCloud/mcp-dreamina -->

Generate a lip-synced video from a portrait and driving audio through the Ace Data Cloud Dreamina API. The package connects to your MCP client over stdio.

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/dreamina?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Connect

Add this server to your MCP client's local configuration. Use an Ace Data Cloud application key with Dreamina access.

```json
{
  "mcpServers": {
    "dreamina": {
      "command": "uvx",
      "args": ["mcp-dreamina"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_DREAMINA_APPLICATION_KEY"}
    }
  }
}
```

## Generate and retrieve a video

1. Call `dreamina_generate_video` with public HTTP(S) URLs for a portrait and audio you have permission to use. Optional fields are `prompt` and `mask_url`. The Dreamina API uses `omnihuman-1.5`.
2. Save the returned `task_id` and call `dreamina_get_task` with it. An empty result means the task could not be found. A task with no `finished_at` is pending. When processing finishes, inspect `response.success` and read the video URL from `response.data.video_url` when available.
3. Use `dreamina_get_tasks` to check multiple original task IDs in one request.

Generation can consume credits. After a timeout, check the request history before sending another generation request.
