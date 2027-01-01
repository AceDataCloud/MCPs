"""Authenticated free ACE Music task lookup."""

from typing import Annotated

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import READ
from core.utils import format_result


@mcp.tool(annotations=READ.model_copy(update={"title": "Get a ACE Music task result"}))
async def acemusic_get_task(
    task_id: Annotated[str, Field(min_length=1, description="The original platform task_id.")],
) -> str:
    """Retrieve your existing task and its song-group state without generating.

    Inspect the persisted response and group state. Partial failure is terminal:
    keep any successful audio and report the failed candidate. An audio URL by
    itself does not prove that the entire group has completed.
    """
    return format_result(await client.query_task(action="retrieve", id=task_id))


@mcp.tool(annotations=READ.model_copy(update={"title": "Get multiple ACE Music task results"}))
async def acemusic_get_tasks_batch(
    task_ids: Annotated[list[str], Field(min_length=1, max_length=50)],
) -> str:
    """Retrieve up to 50 original task IDs in one authenticated free request."""
    return format_result(await client.query_task(action="retrieve_batch", ids=task_ids))


@mcp.tool(annotations=READ.model_copy(update={"title": "List ACE Music tasks"}))
async def acemusic_list_tasks(
    page: Annotated[int, Field(ge=1)] = 1,
    page_size: Annotated[int, Field(ge=1, le=50)] = 20,
    cursor: Annotated[
        str | None,
        Field(
            description="Pass next_cursor from the preceding history page with unchanged filters. Omit page numbers."
        ),
    ] = None,
) -> str:
    """List music history. Use next_cursor for subsequent pages; page is legacy."""
    if cursor is not None:
        if page != 1:
            return "Error: use cursor or page, not both."
        return format_result(await client.query_task(action="list", limit=page_size, cursor=cursor))
    if page == 1:
        return format_result(await client.query_task(action="list", limit=page_size))
    return format_result(
        await client.query_task(action="list", limit=page_size, offset=(page - 1) * page_size)
    )
