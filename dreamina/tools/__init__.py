"""Tools for Dreamina video generation and task lookup."""

from typing import Annotated, Any

from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field, StringConstraints

from core.client import client
from core.server import mcp

MediaUrl = Annotated[str, StringConstraints(pattern=r"^https?://[^/?#\s]+(?:[/?#][^\s]*)?$")]
TaskId = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


@mcp.tool(
    annotations=ToolAnnotations(
        title="Generate a lip-sync video",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    )
)
async def dreamina_generate_video(
    image_url: Annotated[
        MediaUrl, Field(description="Public HTTP(S) URL of an authorized portrait.")
    ],
    audio_url: Annotated[
        MediaUrl, Field(description="Public HTTP(S) URL of authorized driving audio.")
    ],
    prompt: str | None = None,
    mask_url: list[MediaUrl] | None = None,
) -> dict[str, Any]:
    """Submit one billable lip-sync generation and return its original task ID."""
    payload: dict[str, Any] = {
        "image_url": image_url,
        "audio_url": audio_url,
        "model": "omnihuman-1.5",
        "async": True,
    }
    if prompt is not None:
        payload["prompt"] = prompt
    if mask_url is not None:
        payload["mask_url"] = mask_url
    result = await client.post("videos", payload)
    task_id = result.get("task_id")
    if result.get("success") is False or not isinstance(task_id, str) or not task_id.strip():
        raise ToolError(
            "Dreamina returned no usable task ID. Check the original request history before submitting again."
        )
    return {"task_id": task_id}


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get a Dreamina task result", readOnlyHint=True, openWorldHint=True
    )
)
async def dreamina_get_task(
    task_id: TaskId | None = None,
    trace_id: TaskId | None = None,
) -> dict[str, Any]:
    """Retrieve one Dreamina task by its original task ID or trace ID."""
    if (task_id is None) == (trace_id is None):
        raise ToolError("Provide exactly one original task ID or trace ID.")
    key, value = ("id", task_id) if task_id is not None else ("trace_id", trace_id)
    result = await client.post("tasks", {"action": "retrieve", key: value})
    if result and result.get(key) != value:
        raise ToolError("Dreamina returned a different task than requested.")
    return result


@mcp.tool(
    annotations=ToolAnnotations(
        title="Get multiple Dreamina task results", readOnlyHint=True, openWorldHint=True
    )
)
async def dreamina_get_tasks(
    task_ids: Annotated[
        list[TaskId], Field(min_length=1, description="Original Dreamina task IDs.")
    ],
) -> dict[str, Any]:
    """Retrieve several original Dreamina task records without starting a generation."""
    result = await client.post("tasks", {"action": "retrieve_batch", "ids": task_ids})
    items = result.get("items")
    if not isinstance(items, list) or not all(
        isinstance(item, dict) and item.get("id") in task_ids for item in items
    ):
        raise ToolError("Dreamina returned unexpected task records.")
    return result
