# HappyHorse in Kiro

Read the available HappyHorse video models and look up a HappyHorse video task. The hosted connection runs through your Ace Data Cloud application.

[![Add HappyHorse to Kiro](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=acedatacloud-happyhorse&config=%7B%22url%22%3A%22https%3A%2F%2Fhappyhorse.mcp.acedata.cloud%2Fmcp%22%2C%22headers%22%3A%7B%22Authorization%22%3A%22Bearer%20%24%7BACEDATACLOUD_API_TOKEN%7D%22%7D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

## Connect the hosted server

1. Copy your application API key from [Ace Data Cloud Applications](https://platform.acedata.cloud/console/applications?utm_source=kiro&utm_medium=referral&utm_campaign=evergreen). Set `ACEDATACLOUD_API_TOKEN` in the environment that launches Kiro. Keep the key out of the config file and shared workspaces.
2. Open the link, review `https://happyhorse.mcp.acedata.cloud/mcp`, and add the server in Kiro. If the launcher does not open your IDE, add the following object to your user MCP configuration.

```json
{
  "mcpServers": {
    "acedatacloud-happyhorse": {
      "url": "https://happyhorse.mcp.acedata.cloud/mcp",
      "headers": {
        "Authorization": "Bearer ${ACEDATACLOUD_API_TOKEN}"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Start with `happyhorse_list_models`. To retrieve a result, call `happyhorse_get_task` with the same task ID. HappyHorse video creation and editing can consume Ace Credits. Tool auto-approval is empty in both configurations.

## Run with the pinned local package

With `uvx` installed, use this configuration instead of the hosted one. The local process uses your Ace application key and connects to the Ace API.

```json
{
  "mcpServers": {
    "acedatacloud-happyhorse": {
      "command": "uvx",
      "args": [
        "--from",
        "mcp-happyhorse==2026.11.30.2",
        "mcp-happyhorse"
      ],
      "env": {
        "ACEDATACLOUD_API_TOKEN": "${ACEDATACLOUD_API_TOKEN}"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

[Published stdio package](https://pypi.org/project/mcp-happyhorse/2026.11.30.2/) · [Kiro MCP configuration](https://kiro.dev/docs/mcp/configuration/) · [Kiro install-link format](https://kiro.dev/docs/mcp/share/)
