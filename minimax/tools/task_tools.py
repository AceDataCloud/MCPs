"""Task query tools for Minimax API."""

import asyncio
from typing import Annotated

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import READ, REMOVE
from core.utils import format_batch_task_result, format_task_result


@mcp.tool(annotations=READ.model_copy(update={"title": "List MiniMax tasks"}))
async def minimax_list_tasks(
    limit: Annotated[int | None, Field(description="Maximum number of tasks to return.")] = None,
    offset: Annotated[
        int | None, Field(description="Number of tasks to skip before returning results.")
    ] = None,
    created_at_min: Annotated[
        float | None, Field(description="Return tasks created after this timestamp.")
    ] = None,
    created_at_max: Annotated[
        float | None, Field(description="Return tasks created before this timestamp.")
    ] = None,
    cursor: Annotated[
        str | None,
        Field(
            description="Pass next_cursor from the preceding history page with unchanged filters. Omit IDs and offset."
        ),
    ] = None,
) -> str:
    """List video generation tasks, optionally filtered by creation timestamp."""
    payload = {
        "action": "retrieve_batch",
        "cursor": cursor,
        "limit": limit,
        "offset": offset,
        "created_at_min": created_at_min,
        "created_at_max": created_at_max,
    }
    result = await client.query_task(
        **{key: value for key, value in payload.items() if value is not None}
    )
    return format_batch_task_result(result)


@mcp.tool(annotations=READ.model_copy(update={"title": "Get a MiniMax task result"}))
async def minimax_get_task(
    task_id: Annotated[
        str,
        Field(
            description="The task ID returned from a generation request. This is the 'task_id' field from any minimax_generate_* tool response."
        ),
    ],
) -> str:
    """Query the status and result of a video generation task.

    Use this to check if a generation is complete and retrieve the resulting
    video URLs and other metadata.

    Use this when:
    - You want to check if a generation has completed
    - You need to retrieve video URLs from a previous generation
    - You want to get the full details of a generated video

    Task states:
    - 'queued' or 'running': Generation is still in progress
    - 'succeeded': Generation finished successfully
    - 'failed' or 'cancelled': Generation reached a terminal error state

    Returns:
        Task status and generated video information including URLs and status.
    """
    result = await client.query_task(
        id=task_id,
        action="retrieve",
    )
    task = result.get("task", result)
    if task.get("status") not in {"succeeded", "failed", "cancelled"}:
        await asyncio.sleep(5)
    return format_task_result(result)


@mcp.tool(annotations=READ.model_copy(update={"title": "Get multiple MiniMax task results"}))
async def minimax_get_tasks_batch(
    task_ids: Annotated[
        list[str],
        Field(description="List of task IDs to query. Maximum recommended batch size is 50 tasks."),
    ],
) -> str:
    """Query multiple video generation tasks at once.

    Efficiently check the status of multiple tasks in a single request.
    More efficient than calling minimax_get_task multiple times.

    Use this when:
    - You have multiple pending generations to check
    - You want to get status of several videos at once
    - You're tracking a batch of generations

    Returns:
        Status and video information for all queried tasks.
    """
    result = await client.query_task(
        ids=task_ids,
        action="retrieve_batch",
    )
    return format_batch_task_result(result)


@mcp.tool(annotations=REMOVE.model_copy(update={"title": "Delete a MiniMax task"}))
async def minimax_delete_task(
    task_id: Annotated[str, Field(description="The task ID to delete.")],
) -> str:
    """Delete a MiniMax video generation task."""
    result = await client.query_task(id=task_id, action="delete")
    return format_task_result(result)
