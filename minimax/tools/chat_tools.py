"""MiniMax M4 chat completion tools."""

import json
from typing import Annotated, Any, Literal

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE


@mcp.tool(
    annotations=EXTERNAL_WRITE.model_copy(update={"title": "Create a MiniMax chat completion"})
)
async def minimax_chat_completion(
    messages: Annotated[
        list[dict[str, Any]],
        Field(
            min_length=1,
            description=(
                "Conversation messages with system, user, assistant or tool roles. "
                "User content accepts text, image_url and video_url parts. Preserve assistant "
                "reasoning_content and tool_calls when returning tool results with tool_call_id."
            ),
        ),
    ],
    model: Literal["MiniMax-M4"] = "MiniMax-M4",
    max_completion_tokens: Annotated[int | None, Field(ge=1, le=262144)] = None,
    max_tokens: Annotated[int | None, Field(ge=1, le=262144)] = None,
    reasoning_effort: Literal["low", "medium", "high", "xhigh", "max"] | None = None,
    tools: Annotated[
        list[dict[str, Any]] | None,
        Field(description="Function tools with type='function' and a function definition."),
    ] = None,
    stream: Annotated[
        bool,
        Field(description="This MCP tool returns complete JSON; streaming is not supported."),
    ] = False,
    stream_options: dict[str, Any] | None = None,
) -> str:
    """Chat with MiniMax M4 and return the complete response, including tool calls and usage."""
    if stream:
        raise ValueError("Streaming is not supported by this MCP tool; no API request was sent.")
    payload: dict[str, Any] = {"model": model, "messages": messages, "stream": False}
    optional = {
        "max_completion_tokens": max_completion_tokens,
        "max_tokens": max_tokens,
        "reasoning_effort": reasoning_effort,
        "tools": tools,
        "stream_options": stream_options,
    }
    payload.update({key: value for key, value in optional.items() if value is not None})
    return json.dumps(await client.chat_completions(**payload), ensure_ascii=False, indent=2)
