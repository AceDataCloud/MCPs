"""Published fields for the ACE Music Langflow component."""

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
    "acemusic": Service(
        "acemusic",
        "ACE Music",
        "/acemusic/audios",
        "/acemusic/tasks",
        (
            Field("prompt", "Music idea", "multiline", required=True),
            Field(
                "model",
                "Model",
                default="acemusic-v1.1",
                options=("acemusic-v1.1", "acemusic-v1"),
            ),
            Field("asset_id", "Reference asset ID"),
            Field(
                "asset_type",
                "Reference asset type",
                options=("", "midi", "image", "video"),
            ),
        ),
        fixed=(("action", "generate"), ("custom", False)),
        advanced=("async",),
    ),
}
