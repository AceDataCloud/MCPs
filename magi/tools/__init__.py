from typing import Annotated, Any, Literal

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE, READ

URL = Annotated[str, Field(pattern=r"^https://")]
Ratio = Literal["21:9", "16:9", "4:3", "1:1", "3:4", "9:16", "adaptive"]


@mcp.tool(annotations=EXTERNAL_WRITE)
async def magi_generate_video(
    prompt: Annotated[str, Field(max_length=15000)] | None = None,
    first_frame_url: URL | None = None,
    last_frame_url: URL | None = None,
    image_urls: Annotated[list[URL], Field(min_length=1, max_length=10)] | None = None,
    video_urls: Annotated[list[URL], Field(min_length=1, max_length=5)] | None = None,
    audio_urls: Annotated[list[URL], Field(min_length=1, max_length=5)] | None = None,
    duration: Annotated[int, Field(ge=4, le=30)] = 5,
    ratio: Ratio = "16:9",
    generate_audio: bool = True,
    enhance_prompt: bool | None = None,
    seed: Annotated[int, Field(ge=-1, le=4294967295)] | None = None,
) -> dict[str, Any]:
    """Submit one paid MAGI-2 video (0.88 Credits/output second). Confirm generation and save task_id. Use text, first/last frames, or mixed references."""
    refs = bool(image_urls or video_urls or audio_urls)
    if last_frame_url and not first_frame_url:
        raise ValueError("A last frame requires a first frame.")
    if first_frame_url and refs:
        raise ValueError("Choose either frames or reference media.")
    if not ((prompt and prompt.strip()) or first_frame_url or refs):
        raise ValueError("Provide a prompt, first frame or reference media.")
    return await client.generate_video(
        {
            "model": "magi-2",
            "prompt": prompt,
            "first_frame_url": first_frame_url,
            "last_frame_url": last_frame_url,
            "image_urls": image_urls,
            "video_urls": video_urls,
            "audio_urls": audio_urls,
            "duration": duration,
            "ratio": ratio,
            "generate_audio": generate_audio,
            "enhance_prompt": enhance_prompt,
            "seed": seed,
        }
    )


@mcp.tool(annotations=READ)
async def magi_get_task(task_id: str | None = None, trace_id: str | None = None) -> dict[str, Any]:
    """Read an existing task for free. Poll its original ID until response.success is true (read response.data.video_url) or false (read response.error)."""
    if bool(task_id) == bool(trace_id):
        raise ValueError("Supply exactly one task_id or trace_id.")
    if task_id:
        return await client.get_task(task_id)
    return await client.request("/magi/tasks", {"action": "retrieve", "trace_id": trace_id})


@mcp.tool(annotations=READ)
async def magi_get_tasks_batch(
    task_ids: Annotated[list[str], Field(min_length=1, max_length=100)],
) -> dict[str, Any]:
    """Read up to 100 task IDs for free. Items retain input order with null for missing IDs."""
    return await client.get_tasks_batch(task_ids)
