"""Informational tools for AiChat API."""

from typing import get_args

from mcp.types import ToolAnnotations

from core.messages_models import MessagesModel
from core.server import mcp
from core.types import DEFAULT_MODEL, DEFAULT_V2_MODEL, AiChatModel, AiChatV2Model


@mcp.tool(annotations=ToolAnnotations(title="List AI Chat models"))
async def aichat_list_models() -> str:
    """List all available AI models for the AiChat API.

    Returns a comprehensive list of supported models grouped by provider,
    including GPT-4/5, o-series, DeepSeek, Grok, and GLM models.

    Returns:
        Formatted list of available models with descriptions.
    """
    v1_models = "\n".join(f"- {model}" for model in get_args(AiChatModel))
    v2_models = "\n".join(f"- {model}" for model in get_args(AiChatV2Model))
    native_models = "\n".join(f"- {model}" for model in get_args(MessagesModel))
    return (
        "# Available AiChat Models\n\n"
        f"## aichat_create_conversation (default: {DEFAULT_MODEL})\n{v1_models}\n\n"
        f"## aichat_create_conversation_v2 (default: {DEFAULT_V2_MODEL})\n{v2_models}\n\n"
        f"## aichat_create_message (native Messages, model and max_tokens required)\n{native_models}\n\n"
        "## Gemini endpoint coverage\n"
        "gemini-3.8-flash is available through both tools. gemini-4-argon, gemini-4-carbon, gemini-4-neon and gemini-4-hydrogen require "
        "aichat_create_conversation_v2. Use the exact endpoint model list above.\n\n"
        "## Kimi (AiChat v2 only)\n"
        "Kimi models require aichat_create_conversation_v2. The default remains gpt-4.1.\n"
    )


@mcp.tool(annotations=ToolAnnotations(title="Get the AI Chat usage guide"))
async def aichat_get_usage_guide() -> str:
    """Get a comprehensive guide for using the AiChat tools.

    Provides detailed information on how to use the AiChat tools effectively,
    including parameters, examples, and best practices.

    Returns:
        Complete usage guide for AiChat tools.
    """
    # Last updated: 2026-04-25
    return """# AiChat Tools Usage Guide

## Available Tools

### aichat_create_message
Call the native `/v1/messages` API, including Claude Opus 5.5 and Sonnet 5.5.
Choose `model` from this tool's list and supply `messages` and a positive `max_tokens` output budget.
Use a General application's API token with Claude Messages API service access.
The output budget does not describe the model's maximum context. Calls use the current application balance and are not automatically retried.

### aichat_create_conversation
Create an AI conversation with any supported model.

**Parameters:**
- `action` (optional): `chat` (default), `retrieve`, `retrieve_batch`, `update`, `delete`.
- `question` (required for chat): The prompt or question to ask the AI model.
- `model` (optional for chat): The AI model to use. Default: `gpt-4.1`; omitted from management requests.
- `conversation_id`: Continue an existing conversation; required for retrieve/update/delete. Maps to API `id`.
- `ids`, `user_id`, `application_id`: Supply at least one for retrieve_batch.
- `title`, `messages`: New title or replacement of the entire message history for update.
- `preset` (optional): Preset model configuration name.
- `stateful` (optional): Enable stateful conversation mode (boolean).
- `references` (optional): List of reference sources for context.

### aichat_create_conversation_v2
Create/manage conversations via `/aichat2/conversations`.

**Common parameters:**
- `model` (optional): Defaults to `gpt-4.1` for chat; omit for management, or supply an explicit retrieve_batch model filter.
- `action` (optional): `chat` (default), `retrieve`, `retrieve_batch`, `update`, `delete`, `share`, `unshare`.
- `id`: Required for retrieve/update/delete/share/unshare.
- `question` (optional): Prompt for chat action.
- `messages` (optional): Messages payload for update/action workflows.
- `async` (optional): Process the request asynchronously.
- `callback_url` (optional): Webhook URL for async completion callbacks.
- `allowed_skills` / `allowed_mcp_servers` (optional): Restrict agent capabilities for async runs.
- `unattended_policy` (optional): Policy object controlling unattended execution.

### Conversation management and billing
The exact lowercase actions retrieve, retrieve_batch, update and delete cost 0 Credits on both conversation endpoints. v2 share and unshare also cost 0 Credits. No question or model is needed for management. Omitted action or chat uses the selected model's pricing, not the management exemption. Authentication and conversation ownership checks still apply.

1. Start a chat with stateful=true; retain the returned id and use the same endpoint version to manage it.
2. In v1, pass conversation_id to retrieve/update/delete, or ids to retrieve_batch. In v2, pass id; retrieve_batch accepts optional filters and pagination without a model.
3. Retrieve before replacing messages, because update replaces the full history. Confirm deletion before delete.
4. Only use v2 share after explicit approval to publish a read-only snapshot. Retain share_id and shared_at; unshare revokes the snapshot. Sharing again creates or refreshes it.

v1 retrieve_batch returns items and count; update returns id, title and messages; delete returns id and deleted. v2 retrieve_batch returns items and total; share returns id, share_id and shared_at; update/delete/unshare return id and success. Pass responses through without treating the two versions as interchangeable.

### aichat_list_models
List all available AI models grouped by provider.

### aichat_get_usage_guide
Show this usage guide.

## Example Usage

### Simple Question
```
aichat_create_conversation(
    question="What is the capital of France?",
    model="gpt-4.1"
)
```

**Response:**
```json
{
  "id": "64a67fff-61dc-4801-8339-2c69334c61d6",
  "answer": "The capital of France is Paris."
}
```

### Continue a Conversation
```
aichat_create_conversation(
    question="Tell me more about it.",
    model="gpt-4.1",
    conversation_id="64a67fff-61dc-4801-8339-2c69334c61d6"
)
```

### Use a Reasoning Model
```
aichat_create_conversation(
    question="Solve this step by step: If x^2 + 5x + 6 = 0, find x.",
    model="o3-mini-all"
)
```

### Use DeepSeek
```
aichat_create_conversation(
    question="Explain quantum entanglement.",
    model="deepseek-v4-pro"
)
```

### Use Gemini 4 Argon with AiChat v2
```
aichat_create_conversation_v2(
    question="Review this code and identify its key risks.",
    model="gemini-4-argon"
)
```

This uses `/aichat2/conversations`, not native Gemini Generate Content or Google
Interactions. It does not expose `max_tokens`, thinking-level or explicit-cache
controls. The v1 tool does not accept this model; the default remains `gpt-4.1`.

### Use Kimi with AiChat v2
```
aichat_create_conversation_v2(
    question="Review this code and identify its key risks.",
    model="kimi-k3.1-pro"
)
```

`kimi-k3`, `kimi-k2.6`, and `kimi-k2.7-code` are also available in v2. This tool uses `/aichat2/conversations`,
not `/kimi/chat/completions`; it does not expose `reasoning_effort`.

## Response Structure

### Successful Response
- **id**: Unique conversation identifier (use to continue the conversation)
- **answer**: The generated response from the AI model

### Error Response
- **error.code**: Error code (e.g., `api_error`, `invalid_token`)
- **error.message**: Human-readable error description
- **trace_id**: Request trace ID for debugging

## Notes
- The `conversation_id` from the response can be used to continue the conversation
- Use the exact v1 reasoning aliases (for example o3-all or o4-mini-all) for complex math or logic problems
- Use DeepSeek models for tasks requiring deep reasoning
- Use search-preview models for questions requiring web search
- Bearer token authentication is required
"""
