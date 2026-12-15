"""Claude message, token-count and compatible chat operations."""

import json
from typing import Annotated, Any, Literal

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import post
from core.models import ChatModel, CountTokensModel, MessagesModel
from core.server import mcp


def payload(model: str, messages: list[dict[str, Any]], options: dict[str, Any]) -> dict[str, Any]:
    return {
        "model": model,
        "messages": messages,
        **{k: v for k, v in options.items() if v is not None},
    }


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create a Claude message",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    )
)
async def claude_create_message(
    model: MessagesModel,
    messages: Annotated[list[dict[str, Any]], Field(min_length=1, max_length=100000)],
    max_tokens: Annotated[int, Field(gt=0)],
    system: str | list[dict[str, Any]] | None = None,
    temperature: Annotated[float | None, Field(ge=0, le=1)] = None,
    top_p: float | None = None,
    top_k: int | None = None,
    stop_sequences: list[str] | None = None,
    tools: list[dict[str, Any]] | None = None,
    tool_choice: dict[str, Any] | None = None,
    thinking: dict[str, Any] | None = None,
    output_config: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    cache_control: dict[str, Any] | None = None,
) -> str:
    """Send one non-streaming Claude Messages request. Generation may consume credits."""
    options = {k: v for k, v in locals().items() if k not in {"model", "messages"}}
    return json.dumps(
        await post("/v1/messages", {**payload(model, messages, options), "stream": False}),
        ensure_ascii=False,
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Count tokens",
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=True,
    )
)
async def claude_count_tokens(
    model: CountTokensModel,
    messages: Annotated[list[dict[str, Any]], Field(min_length=1, max_length=100000)],
    system: str | list[dict[str, Any]] | None = None,
    thinking: dict[str, Any] | None = None,
    tool_choice: dict[str, Any] | None = None,
    tools: list[dict[str, Any]] | None = None,
    cache_control: dict[str, Any] | None = None,
) -> str:
    """Count input tokens without generating an answer."""
    options = {k: v for k, v in locals().items() if k not in {"model", "messages"}}
    return json.dumps(
        await post("/v1/messages/count_tokens", payload(model, messages, options)),
        ensure_ascii=False,
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="Create a Claude chat completion",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    )
)
async def claude_chat_completion(
    model: ChatModel,
    messages: Annotated[list[dict[str, Any]], Field(min_length=1)],
    max_tokens: Annotated[int | None, Field(gt=0)] = None,
    temperature: Annotated[float | None, Field(ge=0, le=2)] = None,
    top_p: Annotated[float | None, Field(ge=0, le=1)] = None,
    tools: list[dict[str, Any]] | None = None,
    tool_choice: str | dict[str, Any] | None = None,
    response_format: dict[str, Any] | None = None,
    reasoning_effort: Literal["minimal", "low", "medium", "high"] | None = None,
) -> str:
    """Send one non-streaming OpenAI-compatible Claude chat request. Generation may consume credits."""
    options = {k: v for k, v in locals().items() if k not in {"model", "messages"}}
    return json.dumps(
        await post("/v1/chat/completions", {**payload(model, messages, options), "stream": False}),
        ensure_ascii=False,
    )
