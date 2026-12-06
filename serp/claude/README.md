# Google Search

Search the web, news, images, videos, local places and maps from Claude. Ace Data Cloud maintains this plugin and operates the remote MCP server at `https://serp.mcp.acedata.cloud/mcp`. Searches use the Google Search service on your Ace account. The plugin sends the query and the search options you choose, such as locale or time range, to that server.

## Connect in Claude chat or Cowork

When **Google Search** is available in your plugin directory, open **Customize → Plugins**, select the plugin and choose **Add**. Open the plugin's **Connectors** section, select its connector and sign in to your Ace account. On managed plans, an organization owner may need to add the connector before members can connect. [Claude's bundled connector guide](https://claude.com/docs/plugins/overview#bundled-connectors)

To use the hosted tools directly, add `https://serp.mcp.acedata.cloud/mcp` as a custom connector and select **Connect**. To test a released plugin ZIP, use **Customize → Plugins → Add → Upload plugin**, then connect from its plugin page. [Custom connector guide](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) · [Plugin releases](https://github.com/AceDataCloud/SerpMCP/releases)

## Install from the Ace marketplace in Claude Code

```text
/plugin marketplace add AceDataCloud/SerpMCP
/plugin install ace-google-serp@acedatacloud-serp
```

Open `/mcp`, select this plugin's Google Search server, and complete the Ace OAuth sign-in in your browser. If you already use the Google Search plugin from the `acedatacloud-skills` marketplace or added the server manually, keep one connection enabled to avoid seeing the same tools twice.

## Try it

- “List the search types Google Search supports.” This calls `serp_list_search_types`, a reference tool that uses no search credits.
- “Find this week's news on solar energy in Japan and include source links.” This uses a metered news search.
- “Find bicycle repair shops in Berlin and show the locations.” This uses a metered places search.

Check the price before running a search. [Pricing](https://platform.acedata.cloud/services/serp?tab=pricing&utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Usage history](https://platform.acedata.cloud/console/usages?utm_source=claude&utm_medium=referral&utm_campaign=evergreen) · [Privacy](https://platform.acedata.cloud/privacy) · [Support](https://github.com/AceDataCloud/SerpMCP/issues)
