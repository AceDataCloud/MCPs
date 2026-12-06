# Google Search directory submission

## Connector listing

| Portal field | Value |
| --- | --- |
| Submission type | Remote MCP connector with one URL |
| Publisher and contact | Ace Data Cloud · support@acedata.cloud |
| Display name | Google Search |
| Connection URL | `https://serp.mcp.acedata.cloud/mcp` |
| Authentication | Required OAuth 2.0, dynamic client registration, PKCE S256, scope `mcp:access` |
| Audience | People with an Ace Data Cloud account and access to the Google Search service |
| Documentation | https://platform.acedata.cloud/documents/serp-mcp |
| Pricing and usage | https://platform.acedata.cloud/services/a9af5926-e8d8-4c5e-bdef-bbebf19cdbc3?tab=pricing · https://platform.acedata.cloud/console/usages |
| Privacy and terms | https://platform.acedata.cloud/privacy · https://platform.acedata.cloud/terms |
| Icon | [Download the shipped PNG](https://raw.githubusercontent.com/AceDataCloud/SerpMCP/claude-v2026.1206.0/claude/assets/icon.png) |

**Detail card copy**

Search the web, news, images, videos, maps and local places from a Claude conversation. Connect your Ace Data Cloud account and choose the region, language or time range for a query. Searches consume Ace credits. Looking up supported options is free. Ace Data Cloud operates the connector and passes your query and selected options to its search service.

**Example prompts**

- Find the Smithsonian National Air and Space Museum website and give me the source link.
- Find recent news about NASA space exploration and include publication dates.
- Find the Smithsonian National Air and Space Museum in Washington, DC and show its address.

## Paired plugin listing

Select the same Ace publishing organization for both submissions. Check for an existing submission before creating a new one. For **Plugin bundle**, use repository `AceDataCloud/SerpMCP`, branch `main`, folder `claude` and manifest ID `ace-google-serp`. Pair the connector URL above. The published bundle contains one hosted MCP and no Skills. [Release](https://github.com/AceDataCloud/SerpMCP/releases/tag/claude-v2026.1206.0) · [Plugin source](https://github.com/AceDataCloud/SerpMCP/tree/main/claude)

## Test evidence

On December 7, 2026 (UTC+8), MCP Inspector 2.17.0 initialized the production endpoint with an existing Ace application credential and called all 11 advertised tools. Search result counts below are from the response arrays.

| Inspector tool | Observed result |
| --- | --- |
| `serp_list_search_types` | Search types included news |
| `serp_list_countries` | Country list included the United States |
| `serp_list_languages` | Language list included English |
| `serp_list_time_ranges` | Time filters included an hourly range |
| `serp_get_usage_guide` | Guide described the main search tool |
| `serp_google_search` | 3 organic results for the Smithsonian museum |
| `serp_google_images` | 3 image results for the Smithsonian museum |
| `serp_google_news` | 10 NASA space exploration news results |
| `serp_google_videos` | 10 NASA Artemis video results |
| `serp_google_places` | 1 museum location in Washington, DC |
| `serp_google_maps` | 1 mapped museum location in Washington, DC |

The six searches were each submitted once. Browser sign-in and consent still need to be checked in Claude with the publishing organization's test account. The publisher should confirm the rights to provide search results, the applicable partner/API relationship, whether the underlying service can return sponsored results, and the data-handling declarations before accepting the directory terms. The connector exposes the search service response, and none of these six search responses had a top-level advertising field. No test credentials belong in the form.

The developer portal redirected the submission attempt to Anthropic's regional unavailability page before the form opened. Record the submission IDs only after the portal accepts the connector and plugin. [Developer portal](https://claude.ai/directory/manage) · [Connector form](https://claude.com/docs/connectors/building/submission) · [Directory policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy)
