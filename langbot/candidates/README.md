# LangBot MCP candidates

Use **Plugin Management → MCP Management → Add → Add MCP Server** in LangBot, or use the supplied create-server JSON as the request body for `POST /api/v1/mcp/servers` in a workspace where you have permission to manage resources.

| Server name | LangBot mode | Setup and first use | Create-server payload |
| --- | --- | --- | --- |
| `happyhorse` | Remote | [HappyHorse](happyhorse.md) | [JSON](happyhorse.json) |
| `midjourney` | Remote | [Midjourney](midjourney.md) | [JSON](midjourney.json) |
| `seedream` | Remote | [Seedream](seedream.md) | [JSON](seedream.json) |
| `wan` | Remote | [Wan](wan.md) | [JSON](wan.json) |
| `gpt-image` | Local (stdio) | [GPT Image](gpt-image.md) | [JSON](gpt-image.json) |

The JSON examples create disabled records. Replace the placeholder in the workspace's private MCP settings before enabling a server. For Remote mode, preserve the `Bearer ` prefix in the header. For Local mode, enter the raw key as the environment value.

## Space submissions

[Draft submission metadata](space.json) pairs each Remote server name with its display name, description, tags, source and required input. In the connected server's **Share to Space** dialog, choose **Create new** and paste the associated guide into the README field. Check the exact slug against the creator's current submissions and the public catalog. Preview the URL, tools and secret `AUTHORIZATION` input before sending the draft for review. The README contains the product artwork. The current share form's metadata fields and the [market thumbnail issue](https://github.com/langbot-app/LangBot/issues/3170) are separate from that image.

GPT Image has a local configuration because its published five-tool profile uses stdio. Space currently accepts only remote servers. The existing [OpenAI API listing](https://space.langbot.app/market/acedatacloud/openai) remains the place to find the general chat, image, audio and embedding tool set. [LangBot v4.11.9 setup and sharing guide](https://github.com/langbot-app/LangBot/blob/v4.11.9/docs/en/usage/mcp/readme.mdx#share-to-langbot-space)
