"""Motion transfer tools for Kling API."""

from typing import Annotated

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE
from core.types import (
    CharacterOrientation,
    KeepOriginalSound,
    KlingWatermarkInfo,
    MotionMode,
    MotionModel,
)
from core.utils import format_motion_result


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Transfer motion to a character"}))
async def kling_generate_motion(
    image_url: Annotated[
        str,
        Field(
            description="URL of the character image to animate. The character in this image will be animated with the motion from the reference video."
        ),
    ],
    video_url: Annotated[
        str,
        Field(
            description="URL of the reference video providing the motion. The character movements from this video will be transferred to the image."
        ),
    ],
    character_orientation: Annotated[
        CharacterOrientation,
        Field(
            description="Orientation of the character. 'image' (default) uses the orientation from the character image, 'video' uses the orientation from the reference video."
        ),
    ] = "image",
    mode: Annotated[
        MotionMode,
        Field(
            description="Generation mode. 'std' (standard, default) for faster generation, 'pro' for higher quality."
        ),
    ] = "std",
    model_name: Annotated[
        MotionModel | None,
        Field(description="Optional Kling motion model name, such as 'kling-v2-6' or 'kling-v3'."),
    ] = None,
    prompt: Annotated[
        str | None,
        Field(
            description="Optional text description to guide the motion transfer. Use to add details about the desired output."
        ),
    ] = None,
    keep_original_sound: Annotated[
        KeepOriginalSound | None,
        Field(
            description="Whether to keep the original sound from the reference video. Options: 'yes' or 'no'. Default depends on API."
        ),
    ] = None,
    watermark_info: Annotated[
        KlingWatermarkInfo | None,
        Field(description="Optional watermark configuration forwarded to the API."),
    ] = None,
    callback_url: Annotated[
        str | None,
        Field(description="Webhook callback URL for asynchronous notifications."),
    ] = None,
) -> str:
    """Transfer motion from a reference video to a character image.

    This tool enables character animation by extracting motion from a video
    and applying it to a static character image.

    Use this when:
    - You want to animate a character image using motion from a video
    - You want to create a dance or movement video from a still photo
    - You need to transfer specific movements to a character

    Returns:
        Task ID and motion generation information.
    """
    payload: dict = {
        "image_url": image_url,
        "video_url": video_url,
        "character_orientation": character_orientation,
        "mode": mode,
    }

    if callback_url:
        payload["callback_url"] = callback_url
    if prompt:
        payload["prompt"] = prompt
    if keep_original_sound:
        payload["keep_original_sound"] = keep_original_sound
    if model_name:
        payload["model_name"] = model_name
    if watermark_info:
        payload["watermark_info"] = watermark_info.model_dump(exclude_none=True)

    result = await client.generate_motion(**payload)
    return format_motion_result(result)
