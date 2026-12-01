# Ace Localization MCP

<!-- mcp-name: io.github.AceDataCloud/mcp-localization -->

Translate Markdown and JSON locale strings with the Ace Data Cloud Localization API.

## Connect

Use a [Localization application key](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen) in your MCP client's local environment.

```json
{
  "mcpServers": {
    "ace-localization": {
      "command": "uvx",
      "args": ["mcp-localization"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_LOCALIZATION_APPLICATION_KEY"}
    }
  }
}
```

## Translate

Call `localization_translate` with `input`, `locale` and `extension`. Use `md` for Markdown and `json` for a JSON object. The tool sends one translation request for the nonblank strings, checks the returned locale and supported placeholders, and returns `data` with the original structure. Numbers, booleans, nulls and blank strings stay in place.

```json
{
  "input": {"titles": ["Welcome, {name}", ""], "enabled": true},
  "locale": "de",
  "extension": "json"
}
```

Translation uses the application key's API credits. `localization_get_usage_guide` and `localization_get_api_info` provide local guidance.

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/localization/translate?utm_source=github&utm_medium=referral&utm_campaign=evergreen)
