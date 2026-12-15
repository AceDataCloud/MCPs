"""Maestro video creation tools."""

from typing import Annotated, Any

from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import client
from core.server import mcp
from core.types import (
    MaestroAction,
    MaestroAspect,
    MaestroScenario,
    MaestroStyle,
    MaestroVoice,
)
from core.utils import format_submission_result


@mcp.tool(annotations=ToolAnnotations(title="Create a Maestro video"))
async def maestro_create_video(
    prompt: Annotated[
        str,
        Field(
            description=(
                "Natural-language production brief: topic, audience, scenes, tone, and desired "
                "outcome. Maestro plans the script, assets, voiceover, edit, captions, and render."
            ),
            min_length=1,
        ),
    ],
    action: Annotated[
        MaestroAction,
        Field(
            description=(
                "generate creates a new video. remix, edit, and extend iterate on a previous "
                "Maestro task and require ref_task_id."
            )
        ),
    ] = "generate",
    ref_task_id: Annotated[
        str | None,
        Field(description="Previous Maestro task ID for remix, edit, or extend."),
    ] = None,
    file_urls: Annotated[
        list[str] | None,
        Field(
            description="Reference image, video, or audio URLs for Maestro to use.",
            max_length=20,
        ),
    ] = None,
    langs: Annotated[
        list[str] | None,
        Field(
            description=(
                "Exactly one output language code per task, such as zh-cn, en, ja, or pt-br."
            ),
            min_length=1,
            max_length=1,
        ),
    ] = None,
    aspect: Annotated[
        MaestroAspect | None,
        Field(
            description=(
                "Output aspect ratio: 9:16, 16:9, or 1:1. Omit to use the server default (9:16) "
                "on a new video, or to inherit the source task's ratio when iterating."
            )
        ),
    ] = None,
    duration: Annotated[
        int | None,
        Field(
            description=(
                "Target video duration in seconds, from 5 to 300. Omit to use the server default "
                "(30) on a new video, or to inherit the source task's duration when iterating."
            ),
            ge=5,
            le=300,
        ),
    ] = None,
    scenario: Annotated[
        MaestroScenario | None,
        Field(
            description=(
                "Production workflow: auto, narrated, captions, avatar, or drama. Captions "
                "requires a source video in file_urls. Avatar normally needs a portrait in "
                "file_urls. Omit to let the server decide."
            )
        ),
    ] = None,
    style: Annotated[
        MaestroStyle | None,
        Field(
            description=(
                "Visual style preset. Named presets: cinematic, glass, "
                "luxury, swiss, modern, editorial, warm, vibrant, neon, mono, pastel, bold, "
                "industrial, futuristic, retro. Free text is also accepted as a soft visual hint. Use 'auto' or omit to let the server decide."
            )
        ),
    ] = None,
    voice: Annotated[
        MaestroVoice | None,
        Field(
            description=(
                "Narration voice preset or a 32-character hexadecimal voice reference ID. Use 'auto' or omit to let the server decide."
            )
        ),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Optional webhook URL called when the task succeeds or fails."),
    ] = None,
) -> str:
    """Create a complete video or iterate on a prior Maestro video.

    One task delivers one video in one language. Successful jobs cost 0.7 Credits per actual
    delivered second, never above the requested duration, with no scenario or language surcharge.
    Failed jobs and task polling are free.

    The call returns immediately with a task_id. Use maestro_get_task to monitor progress and obtain
    the completed video's output_url, captions_url, cover_url, duration, and QC score.
    """
    if action != "generate" and not ref_task_id:
        return f"Error: action={action} requires ref_task_id."
    if langs is not None and len(langs) != 1:
        return "Error: langs must contain exactly one output language."

    payload: dict[str, Any] = {"prompt": prompt, "action": action}
    if ref_task_id:
        payload["ref_task_id"] = ref_task_id
    if aspect is not None:
        payload["aspect"] = aspect
    if duration is not None:
        payload["duration"] = duration
    if scenario is not None:
        payload["scenario"] = scenario
    if style is not None:
        payload["style"] = style
    if voice is not None:
        payload["voice"] = voice
    if file_urls:
        payload["file_urls"] = file_urls
    if langs:
        payload["langs"] = langs
    if callback_url:
        payload["callback_url"] = callback_url

    return format_submission_result(await client.create_video(payload))
