# Serp MCP

Google Search via Ace Data Cloud — web, images, news, maps, local, video.

## Setup

1. Install [Serp MCP](https://marketplace.visualstudio.com/items?itemName=acedatacloud.mcp-serp) from publisher **acedatacloud** in VS Code 1.101 or later.
2. Open [Applications](https://platform.acedata.cloud/console/applications?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen) and sign in. On **General application**, choose **Create API Key** if you have no key, then use **① Copy**. For a separate key, select **② Manage Keys → Create**.

   ![Copy the masked application key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

3. In the Command Palette, run **Serp MCP: Set Ace Data Cloud API Key** and paste the raw api key. VS Code stores it in SecretStorage.
4. In **Chat → Agent**, choose a tool-capable model. Open **Configure Tools**, enable **Serp MCP**, and ask: “Call `serp_list_search_types`.” List all available Google search types.

[Documentation](https://platform.acedata.cloud/documents/serp-mcp?utm_source=vscode&utm_medium=referral&utm_campaign=evergreen)

## Tools

| Tool | Purpose |
|---|---|
| `serp_get_usage_guide` | Get a comprehensive guide for using the Google SERP tools. |
| `serp_google_images` | Search Google Images and get image results. |
| `serp_google_maps` | Search Google Maps for locations. |
| `serp_google_news` | Search Google News and get news article results. |
| `serp_google_places` | Search Google for local places and businesses. |
| `serp_google_search` | Search Google and get structured results using the SERP API. |
| `serp_google_videos` | Search Google Videos and get video results. |
| `serp_list_countries` | List commonly used country codes for Google search. |
| `serp_list_languages` | List commonly used language codes for Google search. |
| `serp_list_search_types` | List all available Google search types. |
| `serp_list_time_ranges` | List available time range filters for Google search. |

### Alternative: manual `mcp.json`

Use **MCP: Open User Configuration** or a workspace's `.vscode/mcp.json` instead of enabling the same server twice.

```json
{
  "servers": {
    "serp": {
      "type": "http",
      "url": "https://serp.mcp.acedata.cloud/mcp",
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
