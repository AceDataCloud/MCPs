<img src="https://img.alicdn.com/imgextra/i1/O1CN01HtmeRD1ubFJYSMwQf_!!6000000006055-2-tps-160-160.png" alt="HappyHorse" width="64" height="64" />

## HappyHorse

Create videos from text, still images or references, edit an existing clip, and retrieve results from the original task.

1. Sign in to [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) and open **General Application**. Copy its API key and check that it has access to HappyHorse. Check your key's Allowed APIs for the operations and task lookup you need.
2. In LangBot, open **Plugin Management → MCP Management → Add → Add MCP Server**. Select **Remote**, enter `https://happyhorse.mcp.acedata.cloud/mcp` and add a header named `Authorization` with the value `Bearer YOUR_ACE_APPLICATION_KEY`. If installing through Space, enter only the raw key in the private Authorization field. LangBot supplies the Bearer prefix for that field.
3. Use **Test**, save the connection and bind it to a built-in Agent pipeline with tool use enabled. Run `happyhorse_list_models` to inspect available options without creating media.
4. Save the original task ID for any request you submit. Use `happyhorse_get_task` with that ID to check progress and get the result.

Media requests use Ace credits. Check [current service pricing](https://platform.acedata.cloud/models?utm_source=langbot&utm_medium=referral&utm_campaign=evergreen) before creating or editing media.

[Source and usage](https://github.com/AceDataCloud/HappyHorseMCP) · [Support](https://github.com/AceDataCloud/HappyHorseMCP/issues) · [Privacy](https://platform.acedata.cloud/privacy)
