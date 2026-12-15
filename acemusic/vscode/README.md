# ACE Music MCP

ACE Music songs and lyrics with Ace Data Cloud; retrieve original task results.

## Setup

1. Install [ACE Music MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-acemusic) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **ACE Music MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **ACE Music MCP**, and ask: “Call `acemusic_list_models`.” List supported public ACE Music model IDs and the default.

Check pricing before generating. If a request returns a task ID, keep it and query that same task for the result.

[Documentation](https://platform.acedata.cloud/documents/mcp-acemusic?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `acemusic_cover_audio` | Submit one paid cover task targeting two songs from an owned reference. |
| `acemusic_generate_custom_music` | Submit one paid ACE Music task using the user's lyrics and style. |
| `acemusic_generate_lyrics` | Generate a title and lyrics. This is a separately priced request. |
| `acemusic_generate_music` | Submit one ACE Music task from an idea, targeting two song candidates. |
| `acemusic_get_asset` | Read one owned asset by its asset ID. This authenticated lookup is free. |
| `acemusic_get_capabilities` | Describe supported workflows, fees and task recovery boundaries. |
| `acemusic_get_task` | Retrieve your existing task and its song-group state without generating. |
| `acemusic_get_tasks_batch` | Retrieve up to 50 original task IDs in one authenticated free request. |
| `acemusic_list_assets` | List owned assets with optional type filtering. This authenticated lookup is free. |
| `acemusic_list_models` | List supported public ACE Music model IDs and the default. |
| `acemusic_list_tasks` | List the caller's ACE Music task history with bounded pagination. |
| `acemusic_mashup_audio` | Generate two songs from two or three compatible reference tracks. |
| `acemusic_upload_asset` | Import one MIDI, image or video as a separately priced reusable reference. |
| `acemusic_upload_audio` | Import one reference track as a separate priced operation. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "acemusic": {
      "type": "http",
      "url": "https://acemusic.mcp.acedata.cloud/mcp",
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
