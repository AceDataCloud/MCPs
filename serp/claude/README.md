# Google Search

Search the web, news, images, videos, local places and maps from Claude. Ace Data Cloud maintains this plugin and operates the remote MCP server at `https://serp.mcp.acedata.cloud/mcp`. Searches use the Google Search service on your Ace account. The plugin sends the query and the search options you choose, such as locale or time range, to that server.

## Install in Claude Code

```text
/plugin marketplace add AceDataCloud/SerpMCP
/plugin install google-search-by-ace-data-cloud@acedatacloud-serp
```

Open `/mcp`, select this plugin's Google Search server, and complete the Ace OAuth sign-in in your browser. If you already use the Google Search plugin from the `acedatacloud-skills` marketplace or added the server manually, keep one connection enabled to avoid seeing the same tools twice.

## Connect in Claude chat or Cowork

Add `https://serp.mcp.acedata.cloud/mcp` as a custom connector, then select **Connect** and authorize your Ace account. On a managed plan your organization may need to add the connector first. [Claude's custom connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp)

## Try it

- “List the search types Google Search supports.” This calls `serp_list_search_types`, a reference tool that uses no search credits.
- “Find this week's news on solar energy in Japan and include source links.” This uses a metered news search.
- “Find bicycle repair shops in Berlin and show the locations.” This uses a metered places search.

Check the price before running a search. [Pricing](https://platform.acedata.cloud/services/serp?tab=pricing&utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Usage history](https://platform.acedata.cloud/console/usages?utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Privacy](https://platform.acedata.cloud/privacy) · [Support](https://github.com/AceDataCloud/SerpMCP/issues)
