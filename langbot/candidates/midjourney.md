<img src="https://cdn.acedata.cloud/wto43b.png" alt="Midjourney" width="64" height="64" />

## Midjourney

Create images from a prompt or reference, transform existing results, and retrieve the original task.

1. Open [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) and copy an application API key with access to Midjourney. To use a General application, initialize it first if needed. Check your key's Allowed APIs for the operations and task lookup you need.
2. In LangBot, open **Plugin Management → MCP Management → Add → Add MCP Server**. Select **Remote**, enter `https://midjourney.mcp.acedata.cloud/mcp` and add a header named `Authorization` with the value `Bearer YOUR_ACE_APPLICATION_KEY`. If installing through Space, enter only the raw key in the private Authorization field. LangBot supplies the Bearer prefix for that field.
3. Use **Test**, save the connection and bind it to a built-in Agent pipeline with tool use enabled. Run `midjourney_list_actions` to inspect available options without creating media.
4. Save the original task ID for any request you submit. Use `midjourney_get_task` with that ID to check progress and get the result.

Media requests use Ace credits. Check [current service pricing](https://platform.acedata.cloud/models?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) before creating or editing media.

[Source and usage](https://github.com/AceDataCloud/MidjourneyMCP) · [Support](https://github.com/AceDataCloud/MidjourneyMCP/issues) · [Privacy](https://platform.acedata.cloud/privacy)
