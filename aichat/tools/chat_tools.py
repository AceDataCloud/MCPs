"""Chat conversation tools for AiChat API."""

import json
from typing import Annotated, Any

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import client
from core.exceptions import AiChatAPIError, AiChatAuthError
from core.server import mcp
from core.types import (
    DEFAULT_MODEL,
    DEFAULT_V2_MODEL,
    AiChatAction,
    AiChatModel,
    AiChatV2Action,
    AiChatV2Model,
    AiChatV2ModelGroup,
)


@mcp.tool(annotations=ToolAnnotations(title="Create a conversation"))
async def aichat_create_conversation(
    question: Annotated[
        str | None,
        Field(description="Prompt to answer. Required for chat; omit for free management actions."),
    ] = None,
    model: Annotated[
        AiChatModel,
        Field(
            description=(
                "The model to use for generating the answer. Options include gpt-4.1, gpt-4o, "
                "gpt-5.5, gpt-6.3-astra, o3-all, o4-mini-all, deepseek-v4-pro, grok-3, glm-5.4, and many "
                "more. Default is gpt-4.1."
            )
        ),
    ] = DEFAULT_MODEL,
    conversation_id: Annotated[
        str | None,
        Field(
            description=(
                "Existing conversation ID to continue; required for retrieve/update/delete. "
                "Maps to the API id field. Leave empty to start a new conversation."
            )
        ),
    ] = None,
    preset: Annotated[
        str | None,
        Field(
            description=("An optional preset model configuration to apply for this conversation.")
        ),
    ] = None,
    stateful: Annotated[
        bool | None,
        Field(
            description=(
                "Whether to use stateful conversation mode. When True, the server tracks "
                "conversation history. Default is False (stateless)."
            )
        ),
    ] = None,
    references: Annotated[
        list[str] | None,
        Field(
            description=(
                "Optional list of reference sources or context to include when generating "
                "the answer."
            )
        ),
    ] = None,
    action: Annotated[
        AiChatAction,
        Field(
            description="Case-sensitive operation: chat (model pricing) or retrieve/retrieve_batch/update/delete (0 Credits)."
        ),
    ] = "chat",
    ids: Annotated[
        list[str] | None,
        Field(
            description="Conversation IDs for retrieve_batch; provide ids, user_id or application_id."
        ),
    ] = None,
    title: Annotated[str | None, Field(description="New title for update.")] = None,
    messages: Annotated[
        list[dict[str, Any]] | None,
        Field(description="Replacement of the entire message history for update."),
    ] = None,
    user_id: Annotated[str | None, Field(description="User filter for retrieve_batch.")] = None,
    application_id: Annotated[
        str | None, Field(description="Application filter for retrieve_batch.")
    ] = None,
) -> str:
    """Create or manage a conversation via /aichat/conversations.

    Sends a question to the specified AI model and returns the generated answer.
    Supports a wide range of models including GPT-4, GPT-5, o-series, DeepSeek, Grok, and GLM.

    Use this when:
    - You need to ask a question to an AI model
    - You want to continue an existing conversation (provide conversation_id)
    - You need answers from specific AI models like DeepSeek, Grok, or GLM

    Returns:
        JSON response containing the conversation ID and the generated answer.
    """
    if action == "chat" and not question:
        return json.dumps({"error": "Validation Error", "message": "question is required"})
    if action in ("retrieve", "update", "delete") and not conversation_id:
        return json.dumps({"error": "Validation Error", "message": "conversation_id is required"})
    if action == "retrieve_batch" and not (ids or user_id or application_id):
        return json.dumps(
            {"error": "Validation Error", "message": "ids, user_id or application_id is required"}
        )

    try:
        result = await client.create_conversation(
            question=question if action == "chat" else None,
            model=model if action == "chat" else None,
            conversation_id=conversation_id,
            preset=preset,
            stateful=stateful,
            references=references,
            action=action,
            ids=ids,
            title=title,
            messages=messages,
            user_id=user_id,
            application_id=application_id,
        )

        if not result:
            return json.dumps({"error": "No response received from the API."})

        return json.dumps(result, ensure_ascii=False, indent=2)

    except AiChatAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except AiChatAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error creating conversation", "message": str(e)})


@mcp.tool(annotations=ToolAnnotations(title="Create a v2 conversation"))
async def aichat_create_conversation_v2(
    model: Annotated[
        AiChatV2Model | None,
        Field(
            description="Chat model (defaults to gpt-4.1); optional model filter for retrieve_batch. Omit for other management actions."
        ),
    ] = None,
    action: Annotated[
        AiChatV2Action,
        Field(
            description="Case-sensitive operation: chat (default, model pricing) or retrieve/retrieve_batch/update/delete/share/unshare (0 Credits). share publishes a read-only snapshot; unshare revokes it."
        ),
    ] = "chat",
    id: Annotated[
        str | None,
        Field(
            description="Conversation ID. Required for retrieve/update/delete/share/unshare actions."
        ),
    ] = None,
    question: Annotated[
        str | None,
        Field(description="Question text for chat action."),
    ] = None,
    message: Annotated[
        str | list[dict[str, Any]] | None,
        Field(description="Message payload as a string or structured content array."),
    ] = None,
    stateful: Annotated[
        bool | None,
        Field(description="Whether to use stateful conversation mode."),
    ] = True,
    references: Annotated[
        list[str] | None,
        Field(description="Optional list of reference sources."),
    ] = None,
    preset: Annotated[
        str | None,
        Field(description="Optional preset model configuration."),
    ] = None,
    max_turns: Annotated[
        int | None,
        Field(
            ge=1,
            le=500,
            description="Maximum agent iterations for this request (1–500); defaults to 500 when omitted.",
        ),
    ] = None,
    async_: Annotated[
        bool | None,
        Field(
            validation_alias="async", description="Whether to process the request asynchronously."
        ),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Webhook URL to receive async completion callbacks."),
    ] = None,
    allowed_skills: Annotated[
        list[str] | None,
        Field(description="Optional list of skills the agent may use."),
    ] = None,
    allowed_mcp_servers: Annotated[
        list[str] | None,
        Field(description="Optional list of MCP servers the agent may use."),
    ] = None,
    unattended_policy: Annotated[
        dict[str, Any] | None,
        Field(description="Optional unattended-execution policy configuration."),
    ] = None,
    tool_results: Annotated[
        list[dict[str, Any]] | None,
        Field(description="Tool call results for follow-up turns."),
    ] = None,
    messages: Annotated[
        list[dict[str, Any]] | None,
        Field(description="Conversation messages for update/action workflows."),
    ] = None,
    title: Annotated[
        str | None,
        Field(description="Conversation title."),
    ] = None,
    user_id: Annotated[
        str | None,
        Field(description="Filter or associate by user ID."),
    ] = None,
    application_id: Annotated[
        str | None,
        Field(description="Filter or associate by application ID."),
    ] = None,
    model_group: Annotated[
        AiChatV2ModelGroup | None,
        Field(description="Provider group filter for retrieve_batch."),
    ] = None,
    offset: Annotated[
        int | None,
        Field(ge=0, description="Pagination offset for retrieve_batch."),
    ] = 0,
    limit: Annotated[
        int | None,
        Field(ge=1, le=100, description="Pagination limit for retrieve_batch."),
    ] = 100,
) -> str:
    """Create/manage conversations via AiChat v2 endpoint."""
    if action in ("retrieve", "update", "delete", "share", "unshare") and not id:
        return json.dumps({"error": "Validation Error", "message": "id is required"})

    payload: dict[str, Any] = {"action": action}
    if action == "chat":
        payload["model"] = model or DEFAULT_V2_MODEL
    elif action == "retrieve_batch" and model is not None:
        payload["model"] = model
    optional_fields = {
        "id": id,
        "question": question,
        "message": message,
        "stateful": stateful,
        "references": references,
        "preset": preset,
        "max_turns": max_turns,
        "async": async_,
        "callback_url": callback_url,
        "allowed_skills": allowed_skills,
        "allowed_mcp_servers": allowed_mcp_servers,
        "unattended_policy": unattended_policy,
        "tool_results": tool_results,
        "messages": messages,
        "title": title,
        "user_id": user_id,
        "application_id": application_id,
        "model_group": model_group,
        "offset": offset,
        "limit": limit,
    }
    payload.update({k: v for k, v in optional_fields.items() if v is not None})

    try:
        result = await client.create_conversation_v2(**payload)
        if not result:
            return json.dumps({"error": "No response received from the API."})
        return json.dumps(result, ensure_ascii=False, indent=2)
    except AiChatAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except AiChatAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error creating conversation", "message": str(e)})
