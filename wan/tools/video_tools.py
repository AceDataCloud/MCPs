"""Video generation tools for Wan API."""

import re
from collections import Counter
from typing import Annotated, Literal, get_args

from pydantic import BeforeValidator, Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE
from core.types import (
    DEFAULT_RESOLUTION,
    AllInOneMediaItem,
    AllInOneModel,
    Duration,
    MediaItem,
    Ratio,
    Resolution,
    ShotType,
    WanModel,
    WanReferenceModel,
)
from core.utils import format_video_result

_LEGACY_REFERENCE_SEPARATOR = re.compile(r",\s*(?=https?://)", re.IGNORECASE)


def _normalize_reference_video_urls(value: list[str] | str) -> list[str]:
    if isinstance(value, str):
        value = _LEGACY_REFERENCE_SEPARATOR.split(value)
    return [url.strip() for url in value if url.strip()]


ReferenceVideoURLs = Annotated[
    list[str],
    BeforeValidator(_normalize_reference_video_urls),
    Field(min_length=1),
]


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Generate a video"}))
async def wan_generate_video(
    prompt: Annotated[
        str,
        Field(
            description="Description of the video to generate. Be descriptive about the scene, motion, style, and mood."
        ),
    ],
    model: Annotated[
        WanModel,
        Field(description="Wan model to use. Default: 'wan2.6-t2v'."),
    ] = "wan2.6-t2v",
    negative_prompt: Annotated[
        str,
        Field(description="Content to exclude from the video. Maximum 500 characters."),
    ] = "",
    duration: Annotated[
        Duration | None,
        Field(
            description="Video duration in seconds. Use 2-30, or -1 when supported by the model."
        ),
    ] = None,
    resolution: Annotated[
        Resolution,
        Field(description="Video resolution. Options: '480P', '720P' (default), '1080P'."),
    ] = DEFAULT_RESOLUTION,
    audio: Annotated[
        bool,
        Field(description="Whether the generated video should include audio. Default is false."),
    ] = False,
    audio_url: Annotated[
        str | None,
        Field(
            description="URL of reference audio to use in the video. Only used when audio is enabled."
        ),
    ] = None,
    prompt_extend: Annotated[
        bool,
        Field(
            description="Enable LLM-based prompt rewriting for better results. Default is false."
        ),
    ] = False,
    size: Annotated[
        str | None,
        Field(description="The size of the generated video (e.g., '1280x720')."),
    ] = None,
    shot_type: Annotated[
        ShotType | None,
        Field(description="Shot type: single for one continuous shot, multi for multiple cuts."),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(
            description="Webhook callback URL for asynchronous notifications. When provided, the API will call this URL when the video is generated."
        ),
    ] = None,
    media: Annotated[
        list[MediaItem] | None,
        Field(
            max_length=10,
            description="Optional media inputs with a type and URL, supported by wan3.0-video.",
        ),
    ] = None,
    ratio: Annotated[
        Ratio | None,
        Field(description="Video aspect ratio. Options include 'adaptive', '16:9', and '9:16'."),
    ] = None,
    seed: Annotated[
        int | None,
        Field(ge=0, le=2147483647, description="Optional random seed."),
    ] = None,
    watermark: Annotated[
        bool,
        Field(description="Whether to add a watermark. Default is false."),
    ] = False,
) -> str:
    """Generate AI video from a text prompt using Wan text-to-video model.

    This uses the wan2.6-t2v model to create video from text descriptions.
    For creating video from images, use wan_generate_video_from_image instead.

    Returns:
        Task ID and generated video information including URLs and state.
    """
    payload: dict = {
        "action": "text2video",
        "model": model,
        "prompt": prompt,
        "resolution": resolution,
        "audio": audio,
        "prompt_extend": prompt_extend,
    }

    if shot_type is not None:
        payload["shot_type"] = shot_type
    if negative_prompt:
        payload["negative_prompt"] = negative_prompt
    if duration is not None:
        payload["duration"] = duration
    if audio_url:
        payload["audio_url"] = audio_url
    if size:
        payload["size"] = size
    if callback_url:
        payload["callback_url"] = callback_url
    if media is not None:
        payload["media"] = [item.model_dump() for item in media]
    if ratio is not None:
        payload["ratio"] = ratio
    if seed is not None:
        payload["seed"] = seed
    if watermark:
        payload["watermark"] = watermark

    result = await client.generate_video(**payload)
    return format_video_result(result)


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Generate a video from an image"}))
async def wan_generate_video_from_image(
    prompt: Annotated[
        str,
        Field(
            description="Description of the video motion and content. Describe what should happen in the video."
        ),
    ],
    image_url: Annotated[
        str,
        Field(
            description="URL of the reference image for video generation. The video will be generated based on this image."
        ),
    ],
    model: Annotated[
        WanModel,
        Field(description="Wan model to use. Default: 'wan2.6-i2v'."),
    ] = "wan2.6-i2v",
    negative_prompt: Annotated[
        str,
        Field(description="Content to exclude from the video. Maximum 500 characters."),
    ] = "",
    duration: Annotated[
        Duration | None,
        Field(
            description="Video duration in seconds. Use 2-30, or -1 when supported by the model."
        ),
    ] = None,
    resolution: Annotated[
        Resolution,
        Field(description="Video resolution. Options: '480P', '720P' (default), '1080P'."),
    ] = DEFAULT_RESOLUTION,
    reference_video_urls: Annotated[
        ReferenceVideoURLs | None,
        Field(
            description=(
                "JSON array of reference video URLs for character/timbre extraction. Used with "
                "the wan2.6-r2v model. Pass each URL as a separate array item; never join URLs "
                "with commas and never JSON-stringify the array. Legacy comma-separated strings "
                "are still accepted for backward compatibility."
            )
        ),
    ] = None,
    shot_type: Annotated[
        ShotType | None,
        Field(
            description="Shot type: 'single' for continuous shot, 'multi' for multi-cut editing."
        ),
    ] = None,
    audio: Annotated[
        bool,
        Field(description="Whether the generated video should include audio. Default is false."),
    ] = False,
    audio_url: Annotated[
        str | None,
        Field(description="URL of reference audio to use in the video."),
    ] = None,
    prompt_extend: Annotated[
        bool,
        Field(description="Enable LLM-based prompt rewriting. Default is false."),
    ] = False,
    size: Annotated[
        str | None,
        Field(description="The size of the generated video (e.g., '1280x720')."),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Webhook callback URL for asynchronous notifications."),
    ] = None,
    media: Annotated[
        list[MediaItem] | None,
        Field(
            max_length=10,
            description="Optional media inputs with a type and URL, supported by wan3.0-video.",
        ),
    ] = None,
    ratio: Annotated[
        Ratio | None,
        Field(description="Video aspect ratio. Options include 'adaptive', '16:9', and '9:16'."),
    ] = None,
    seed: Annotated[
        int | None,
        Field(ge=0, le=2147483647, description="Optional random seed."),
    ] = None,
    watermark: Annotated[
        bool,
        Field(description="Whether to add a watermark. Default is false."),
    ] = False,
) -> str:
    """Generate AI video from a reference image using Wan image-to-video models.

    This supports three models:
    - wan2.6-i2v: Standard image-to-video generation
    - wan2.6-r2v: Reference video-to-video with character/timbre extraction
    - wan2.6-i2v-flash: Fast image-to-video generation

    Returns:
        Task ID and generated video information including URLs and state.
    """
    payload: dict = {
        "action": "image2video",
        "model": model,
        "prompt": prompt,
        "image_url": image_url,
        "resolution": resolution,
        "audio": audio,
        "prompt_extend": prompt_extend,
    }

    if negative_prompt:
        payload["negative_prompt"] = negative_prompt
    if duration is not None:
        payload["duration"] = duration
    if reference_video_urls:
        payload["reference_video_urls"] = _normalize_reference_video_urls(reference_video_urls)
    if shot_type is not None:
        payload["shot_type"] = shot_type
    if audio_url:
        payload["audio_url"] = audio_url
    if size:
        payload["size"] = size
    if callback_url:
        payload["callback_url"] = callback_url
    if media is not None:
        payload["media"] = [item.model_dump() for item in media]
    if ratio is not None:
        payload["ratio"] = ratio
    if seed is not None:
        payload["seed"] = seed
    if watermark:
        payload["watermark"] = watermark

    result = await client.generate_video(**payload)
    return format_video_result(result)


_REFERENCE_TYPES = {"reference_image", "reference_video"}


def _validate_reference_request(
    model: str,
    prompt: str,
    media: list[AllInOneMediaItem],
    duration: int | None,
    resolution: str,
    audio_url: str | None,
    audio_setting: str | None,
) -> None:
    counts = Counter(item.type for item in media)
    references = counts["reference_image"] + counts["reference_video"]
    if resolution not in ("720P", "1080P"):
        raise ValueError("This model requires resolution 720P or 1080P.")
    if audio_url is not None and model != "wan2.7-t2v":
        raise ValueError(
            "audio_url requires wan2.7-t2v; use driving_audio for Wan 2.7 first frames."
        )
    if audio_setting is not None and model != "wan2.7-videoedit":
        raise ValueError("audio_setting requires wan2.7-videoedit.")
    if any(
        item.reference_voice is not None
        and (model != "wan2.7-r2v" or item.type not in _REFERENCE_TYPES)
        for item in media
    ):
        raise ValueError("reference_voice requires a Wan 2.7 reference_image or reference_video.")

    maximum = 15
    if model == "wan2.7-t2v":
        if not prompt.strip() or media:
            raise ValueError("wan2.7-t2v requires a prompt and does not accept media.")
    elif model == "wan2.7-i2v":
        if (
            counts["first_frame"] + counts["first_clip"] != 1
            or counts["last_frame"] > 1
            or counts["driving_audio"] > counts["first_frame"]
            or counts.keys() - {"first_frame", "first_clip", "last_frame", "driving_audio"}
        ):
            raise ValueError(
                "Use one first_frame or first_clip, an optional last_frame, and driving_audio only with first_frame."
            )
    elif model == "wan2.7-videoedit":
        if (
            counts["video"] != 1
            or counts["reference_image"] > 4
            or counts.keys() - {"video", "reference_image"}
        ):
            raise ValueError(
                "Video editing requires one video and allows up to four reference images."
            )
        maximum = 10
    else:
        if not prompt.strip() or not 1 <= references <= 5:
            raise ValueError(
                "Reference generation requires a prompt and one to five reference images or videos."
            )
        if model == "wan2.6-r2v-flash":
            if len(media) != references or counts["reference_video"] > 3:
                raise ValueError(
                    "Reference Flash accepts only reference images or videos, including at most three videos."
                )
            maximum = 10
        else:
            if len(media) != references + counts["first_frame"] or counts["first_frame"] > 1:
                raise ValueError(
                    "Wan 2.7 reference generation allows only references and an optional first frame."
                )
            if counts["reference_video"]:
                maximum = 10

    if duration is not None and not (
        2 <= duration <= maximum or (duration == 0 and model == "wan2.7-videoedit")
    ):
        raise ValueError(f"duration must be 2–{maximum} seconds (0 is only for video editing).")


@mcp.tool(
    annotations=EXTERNAL_WRITE.model_copy(update={"title": "Generate a multimodal Wan video"})
)
async def wan_generate_video_all_in_one(
    prompt: Annotated[
        str,
        Field(description="Video intent; refer to media as image 1, video 1, or audio 1 by order."),
    ] = "",
    media: Annotated[
        list[AllInOneMediaItem] | None,
        Field(description="Typed media with a URL; supported types depend on the model."),
    ] = None,
    duration: Annotated[
        int | None,
        Field(
            description="Model-specific seconds; see wan_list_models. Omit or use 0 to keep the edit source length.",
            ge=-1,
            le=45,
        ),
    ] = None,
    resolution: Annotated[
        Resolution | None,
        Field(description="Wan 2.7 and Reference Flash: 720P (default) or 1080P."),
    ] = None,
    ratio: Annotated[
        str | None, Field(description="Aspect ratio, where supported by the model.")
    ] = None,
    audio: bool | None = None,
    seed: Annotated[int | None, Field(ge=0, le=2147483647)] = None,
    watermark: bool = False,
    callback_url: str | None = None,
    model: AllInOneModel = "wan3.0-video",
    reference_task_type: Literal["auto", "reference", "edit", "extend"] | None = None,
    output_format: Literal["mp4", "mov"] | None = None,
    return_last_frame: bool = False,
    audio_url: Annotated[str | None, Field(description="Driving audio URL for wan2.7-t2v.")] = None,
    audio_setting: Annotated[
        Literal["auto", "origin"] | None,
        Field(description="Wan 2.7 video editing: use origin to keep the source audio."),
    ] = None,
) -> str:
    """Generate or edit video with Wan 2.7, Wan 2.6 Reference Flash, Wan 3 or HappyWan."""
    happywan = model in ("happywan", "happywan-prime")
    if model in get_args(WanReferenceModel):
        resolution = resolution or DEFAULT_RESOLUTION
        _validate_reference_request(
            model, prompt, media or [], duration, resolution, audio_url, audio_setting
        )
    else:
        if (
            audio_url is not None
            or audio_setting is not None
            or any(
                item.type in ("first_clip", "driving_audio", "video")
                or item.reference_voice is not None
                for item in media or []
            )
        ):
            raise ValueError("These audio or media options require a Wan 2.7 model.")
        duration = 5 if duration is None else duration
        resolution = resolution or "1080P"
        ratio = ratio or "adaptive"
        audio = True if audio is None else audio
        maximum = 45 if happywan else 30
        if duration != -1 and not 2 <= duration <= maximum:
            raise ValueError(f"duration must be -1 or 2-{maximum}")
    if happywan and seed is not None:
        raise ValueError("HappyWan does not support seed.")
    if not happywan and (
        reference_task_type or output_format or return_last_frame or ratio == "21:9"
    ):
        raise ValueError("These options require happywan or happywan-prime.")
    payload: dict = {"model": model, "resolution": resolution, "watermark": watermark}
    if prompt or model not in get_args(WanReferenceModel):
        payload["prompt"] = prompt
    for name, value in (
        ("duration", duration),
        ("ratio", ratio),
        ("audio", audio),
        ("audio_url", audio_url),
        ("audio_setting", audio_setting),
    ):
        if value is not None:
            payload[name] = value
    if reference_task_type:
        payload["reference_task_type"] = reference_task_type
    if output_format:
        payload["output_format"] = output_format
    if return_last_frame:
        payload["return_last_frame"] = True
    if media is not None:
        payload["media"] = [item.model_dump(exclude_none=True) for item in media]
    if seed is not None:
        payload["seed"] = seed
    if callback_url:
        payload["callback_url"] = callback_url
    return format_video_result(await client.generate_video(**payload))
