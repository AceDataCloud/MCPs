"""Task query tools for Fish API."""

import asyncio
import json
from typing import Annotated

from pydantic import Field

from core.client import client
from core.exceptions import FishAPIError, FishAuthError
from core.server import mcp
from core.tool_annotations import READ
from core.utils import _task_outcome, format_task_result


@mcp.tool(annotations=READ.model_copy(update={"title": "Get a Fish Audio task result"}))
async def fish_get_task(
    task_id: Annotated[
        str,
        Field(
            description=(
                "The task ID returned from a fish_generate_audio request. "
                "This is the 'task_id' field in the response."
            )
        ),
    ],
) -> str:
    """Query the status and result of a Fish audio generation task.

    Use this to check if a task is complete and retrieve the resulting audio URL.

    Task states:
    - 'pending': Task is queued — keep polling
    - 'processing': Task is being processed — keep polling
    - 'complete': Task finished successfully
    - 'failed': Task failed (check error message)

    Returns:
        Task status and result data including audio URL.
    """
    if not task_id:
        return json.dumps({"error": "Validation Error", "message": "task_id is required"})

    try:
        result = await client.query_task(id=task_id, action="retrieve")

        if not result:
            return json.dumps(
                {
                    "error": "Task not found",
                    "message": "No task matches that id. Check the task_id returned by the original request.",
                }
            )

        # Throttle polling: sleep 5s while the task is still running so LLM
        # clients don't burn through poll attempts in seconds. The worker only
        # stamps `finished_at` once the job settles.
        is_complete, is_failed = _task_outcome(result)
        if not (is_complete or is_failed):
            await asyncio.sleep(5)

        return format_task_result(result)

    except FishAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except FishAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error querying task", "message": str(e)})


@mcp.tool(annotations=READ.model_copy(update={"title": "Get multiple Fish Audio task results"}))
async def fish_get_tasks_batch(
    task_ids: Annotated[
        list[str],
        Field(description="List of task IDs to query status for."),
    ],
) -> str:
    """Query the status of multiple Fish tasks at once.

    Efficiently checks the status of multiple audio generation tasks in a
    single request.

    Returns:
        Status and result data for all queried tasks.
    """
    if not task_ids:
        return json.dumps({"error": "Validation Error", "message": "task_ids is required"})

    try:
        result = await client.query_task(ids=task_ids, action="retrieve_batch")

        if not result:
            return json.dumps({"error": "No response received from the API."})

        return json.dumps(result, ensure_ascii=False, indent=2)

    except FishAuthError as e:
        return json.dumps({"error": "Authentication Error", "message": e.message})
    except FishAPIError as e:
        return json.dumps({"error": "API Error", "message": e.message})
    except Exception as e:
        return json.dumps({"error": "Error querying tasks", "message": str(e)})
