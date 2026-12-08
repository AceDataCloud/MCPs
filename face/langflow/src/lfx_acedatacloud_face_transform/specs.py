"""Published fields for the Face Transform Langflow component."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    kind: str = "text"
    default: Any = ""
    required: bool = False
    options: tuple[str, ...] = ()
    info: str = ""


@dataclass(frozen=True)
class Service:
    name: str
    display: str
    path: str
    task_path: str | None
    fields: tuple[Field, ...]
    fixed: tuple[tuple[str, Any], ...] = ()
    advanced: tuple[str, ...] = ()


SERVICES: dict[str, Service] = {
    "face_transform": Service(
        "face_transform",
        "Face Transform",
        "/face/analyze",
        None,
        (
            Field(
                "action",
                "Action",
                default="keypoints",
                options=(
                    "keypoints",
                    "beautify",
                    "age",
                    "gender",
                    "swap",
                    "cartoon",
                    "liveness",
                ),
            ),
            Field("image_url", "Image URL"),
            Field("source_image_url", "Source face URL"),
            Field("target_image_url", "Target image URL"),
        ),
    ),
}

FACE_PATHS = {
    "keypoints": "/face/analyze",
    "beautify": "/face/beautify",
    "age": "/face/change-age",
    "gender": "/face/change-gender",
    "swap": "/face/swap",
    "cartoon": "/face/cartoon",
    "liveness": "/face/detect-live",
}


FACE_PARAMETERS = {
    "keypoints": ("mode", "face_model_version", "need_rotate_detection"),
    "beautify": ("smoothing", "whitening", "face_lifting", "eye_enlarging"),
    "age": ("age_infos",),
    "gender": ("gender_infos",),
    "swap": ("timeout", "callback_url", "async"),
    "cartoon": (),
    "liveness": ("face_model_version",),
}
