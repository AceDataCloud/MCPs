# Producer MCP

AI music with Producer (FUZZ) — songs, lyrics, covers, vocal/instrument swap, section replace.

## Setup

1. Install [Producer MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-producer) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Producer MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Producer MCP**, and ask: “Call `producer_list_models`.” List all available Producer/FUZZ models and their capabilities.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/producer-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `producer_cover_music` | Create a cover or remix version of an existing song in a different style. |
| `producer_extend_music` | Extend an existing song from a specific timestamp with new content. |
| `producer_generate_custom_music` | Generate AI music with full control over lyrics, title, and style. |
| `producer_generate_lyrics` | Generate song lyrics from a text prompt. |
| `producer_generate_music` | Generate AI music from a text prompt using Producer/Riffusion. |
| `producer_generate_video` | Generate a video for a previously generated song. |
| `producer_generate_wav` | Get the lossless WAV format of a generated song. |
| `producer_get_lyric_format_guide` | Get guidance on formatting lyrics for Producer music generation. |
| `producer_get_task` | Query the status and result of a music generation task. |
| `producer_get_tasks_batch` | Query multiple music generation tasks at once. |
| `producer_list_actions` | List all available Producer API actions and corresponding tools. |
| `producer_list_models` | List all available Producer/FUZZ models and their capabilities. |
| `producer_replace_section` | Replace a specific time range in a song with new generated content. |
| `producer_stems_music` | Separate a song into individual stems (vocals and instruments). |
| `producer_swap_instrumentals` | Swap the instrumental track of one song with instrumentals from another. |
| `producer_swap_vocals` | Swap the vocals of one song with vocals from another song. |
| `producer_upload_audio` | Upload an external audio file for use in subsequent operations. |
| `producer_variation_music` | Create a variation of an existing song with modifications. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "producer": {
      "type": "http",
      "url": "https://producer.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${input:acedatacloud_api_token}"
      }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "acedatacloud_api_token",
      "description": "Ace Data Cloud API Key",
      "password": true
    }
  ]
}
```
