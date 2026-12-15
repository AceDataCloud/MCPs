"""Restricted GPT Image MCP profile backed by the existing image/task implementation.

This is a separate tool surface, not a second name for the general OpenAI server.
The shared API client, errors, billing semantics and task queries stay authoritative.
"""

import inspect
import json
from collections.abc import Callable
from functools import wraps
from typing import Annotated, Any, Literal, get_args

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import Icon
from pydantic import Field

from core.tool_annotations import EXTERNAL_WRITE, READ
from core.types import ImageModel
from tools import image_tools, tasks_tools

GPT_IMAGE_MODELS = tuple(model for model in get_args(ImageModel) if model.startswith("gpt-image-"))


def profile_guidance(result: str) -> str:
    """Use the restricted profile's tool names in shared polling guidance."""
    try:
        payload = json.loads(result)
    except (TypeError, ValueError):
        return result
    if not isinstance(payload, dict):
        return result
    changed = False
    for key in ("mcp_async_submission", "mcp_task_polling"):
        guidance = payload.get(key)
        if not isinstance(guidance, dict):
            continue
        if guidance.get("poll_tool") == "openai_get_task":
            guidance["poll_tool"] = "gpt_image_get_task"
            next_step = guidance.get("next_step")
            if isinstance(next_step, str):
                # The tool invocation appears before the quoted task ID, so
                # replace only that first occurrence and preserve the ID.
                guidance["next_step"] = next_step.replace(
                    "openai_get_task(", "gpt_image_get_task(", 1
                )
            changed = True
        if guidance.get("batch_poll_tool") == "openai_list_tasks":
            guidance["batch_poll_tool"] = "gpt_image_list_tasks"
            changed = True
    return json.dumps(payload, ensure_ascii=False, indent=2) if changed else result


def image_function(original: Callable[..., Any]) -> Callable[..., Any]:
    """Reuse the full source signature, restricting only the explicit model choice."""
    signature = inspect.signature(original)
    model_type = Annotated[
        Literal[GPT_IMAGE_MODELS],  # type: ignore[valid-type]
        Field(description="Choose a GPT Image model explicitly; check current pricing first."),
    ]
    parameters = [
        parameter.replace(annotation=model_type, default=inspect.Parameter.empty)
        if parameter.name == "model"
        else parameter
        for parameter in signature.parameters.values()
    ]
    restricted = signature.replace(parameters=parameters)

    @wraps(original)
    async def invoke(**arguments: Any) -> Any:
        # Defensive validation also protects callers invoking this Python wrapper.
        bound = restricted.bind(**arguments)
        if bound.arguments["model"] not in GPT_IMAGE_MODELS:
            raise ValueError("This profile supports GPT Image models only")
        return profile_guidance(await original(**bound.arguments))

    invoke.__signature__ = restricted  # type: ignore[attr-defined]
    return invoke


async def gpt_image_get_task(
    id: Annotated[
        str | None,
        Field(
            description="Task ID returned by gpt_image_generate or gpt_image_edit. Provide id or trace_id."
        ),
    ] = None,
    trace_id: Annotated[
        str | None,
        Field(
            description="Trace ID for the original task. When both values are provided, trace_id takes precedence."
        ),
    ] = None,
) -> str:
    """Retrieve a task from gpt_image_generate or gpt_image_edit using the original ID.

    A task is terminal when it has finished_at. Return its response and stop
    polling on either success or failure; pending tasks may be queried again.
    """
    return profile_guidance(await tasks_tools.openai_get_task(id=id, trace_id=trace_id))


async def gpt_image_list_models() -> str:
    """List GPT Image model identifiers without sending an API request."""
    return json.dumps(
        {
            "models": GPT_IMAGE_MODELS,
            "usage": "Generation/editing is billable. Choose a model explicitly; never regenerate to poll.",
        }
    )


def create_server(
    *, transport_security: TransportSecuritySettings | None = None, **settings: Any
) -> FastMCP:
    server = FastMCP(
        "GPT Image",
        icons=[
            Icon(
                src="https://cdn.acedata.cloud/7dljuv.png",
                mimeType="image/png",
            )
        ],
        instructions=(
            "GPT Image generation, editing, and task retrieval through Ace Data Cloud. "
            "Ask before a billable creation. Query the same task ID until terminal. "
            "A pending response is not a finished image."
        ),
        transport_security=transport_security,
        **settings,
    )
    server.add_tool(
        image_function(image_tools.openai_generate_image),
        name="gpt_image_generate",
        annotations=EXTERNAL_WRITE.model_copy(update={"title": "Generate a GPT Image"}),
        description="Generate a GPT Image. If a task ID is returned, query the same ID with gpt_image_get_task "
        "until finished_at; a synchronous result may contain image data directly.",
    )
    server.add_tool(
        image_function(image_tools.openai_edit_image),
        name="gpt_image_edit",
        annotations=EXTERNAL_WRITE.model_copy(update={"title": "Edit a GPT Image"}),
        description="Edit an image with GPT Image. If a task ID is returned, query the same ID with "
        "gpt_image_get_task until finished_at; a synchronous result may contain image data directly.",
    )
    server.add_tool(
        gpt_image_get_task,
        name="gpt_image_get_task",
        annotations=READ.model_copy(update={"title": "Get a GPT Image task result"}),
    )
    server.add_tool(
        tasks_tools.openai_list_tasks,
        name="gpt_image_list_tasks",
        annotations=READ.model_copy(update={"title": "List GPT Image tasks"}),
    )
    server.add_tool(
        gpt_image_list_models,
        annotations=READ.model_copy(update={"title": "List GPT Image models"}),
    )
    return server
