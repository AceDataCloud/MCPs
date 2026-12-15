"""Type definitions for Wan MCP server."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

# Wan video models
WanModel = Literal[
    "wan2.6-t2v",
    "wan2.6-i2v",
    "wan2.6-r2v",
    "wan2.6-i2v-flash",
    "wan3.0-video",
]

# Text-to-video models
T2VModel = Literal["wan2.6-t2v", "wan3.0-video"]

# Image-to-video models
I2VModel = Literal[
    "wan2.6-i2v",
    "wan2.6-r2v",
    "wan2.6-i2v-flash",
]

# Wan video actions
WanAction = Literal["text2video", "image2video"]

# Video resolution
Resolution = Literal["480P", "720P", "1080P"]

# Video duration in seconds
Duration = Literal[-1] | Annotated[int, Field(ge=2, le=30)]

# Shot type
ShotType = Literal["single", "multi"]

# Media input type
MediaType = Literal[
    "first_frame",
    "last_frame",
    "reference_image",
    "reference_video",
    "reference_audio",
    "file",
    "link",
]


class MediaItem(BaseModel):
    """A media input for video generation."""

    type: MediaType
    url: str


WanReferenceModel = Literal[
    "wan2.6-r2v-flash", "wan2.7-t2v", "wan2.7-i2v", "wan2.7-r2v", "wan2.7-videoedit"
]
AllInOneModel = (
    WanReferenceModel | Literal["wan3.0-video", "wan3.0-video-prime", "happywan", "happywan-prime"]
)


class AllInOneMediaItem(BaseModel):
    type: MediaType | Literal["driving_audio", "first_clip", "video"]
    url: Annotated[str, Field(min_length=1)]
    reference_voice: Annotated[
        str | None,
        Field(description="Optional voice URL for a Wan 2.7 reference image or video."),
    ] = None


# Video aspect ratio
Ratio = Literal["adaptive", "16:9", "4:3", "1:1", "3:4", "9:16"]

# Defaults
DEFAULT_MODEL: WanModel = "wan2.6-t2v"
DEFAULT_RESOLUTION: Resolution = "720P"
