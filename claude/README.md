# Claude MCP

<!-- mcp-name: io.github.AceDataCloud/mcp-claude -->

Use Claude Messages, input-token counting and compatible chat through Ace Data Cloud. This independently maintained community server connects over stdio; it is not an official Anthropic plugin.

<!-- canonical-documentation -->
[Documentation](https://platform.acedata.cloud/documents/claude?utm_source=github&utm_medium=referral&utm_campaign=evergreen)

## Connect

1. Sign in to [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=github&utm_medium=referral&utm_campaign=evergreen), open **General application**, and copy its API key. Check that the application can access the Claude Messages API and your chosen chat models. An account-management `platform-...` token is not an application key.
2. Install [uv](https://docs.astral.sh/uv/) and add the following local server to your MCP client's configuration. Use the raw key without a `Bearer ` prefix; keep the configuration private.

```json
{
  "mcpServers": {
    "claude": {
      "command": "uvx",
      "args": ["mcp-claude"],
      "env": {"ACEDATACLOUD_API_TOKEN": "YOUR_APPLICATION_KEY"}
    }
  }
}
```

## Tools

- `claude_create_message` sends one non-streaming Messages request and retains its content blocks, tool calls and usage in the response.
- `claude_count_tokens` counts input tokens without generating an answer. Its model choices follow the count endpoint, which may differ from generation.
- `claude_chat_completion` sends one non-streaming OpenAI-compatible chat request, including optional tools and response formatting.

For a first token-count request, ask your client to call `claude_count_tokens` with:

```json
{"model":"claude-opus-5-5","messages":[{"role":"user","content":"Hello"}]}
```

To generate an answer, use the same `model` and `messages` with `claude_create_message` and add a positive `max_tokens` value. Models and access depend on the current API contract and your application.

`claude-sonnet-5-5` is available in `claude_chat_completion` as well as `claude_create_message` and `claude_count_tokens`. Use compatible chat for OpenAI-style messages and responses; use Messages when you need native thinking blocks, signatures or tool semantics. See the [Chat Completions guide](https://platform.acedata.cloud/documents/claude-chat-completions?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) and [Messages guide](https://platform.acedata.cloud/documents/claude-messages?lang=en&utm_source=github&utm_medium=referral&utm_campaign=evergreen) for each protocol's request format.

The model choices come from the public contract and account access can vary. Generation may consume credits; check [current pricing](https://platform.acedata.cloud/models?utm_source=github&utm_medium=referral&utm_campaign=evergreen). The server does not retry requests automatically. After an uncertain response, check the original application history before submitting again. Streaming is not supported by these tools. Inputs and outputs are sent to the configured Ace Data Cloud API; restrict access to the application key and do not put it in prompts.
