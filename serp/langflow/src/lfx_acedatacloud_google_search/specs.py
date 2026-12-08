"""Inputs and public routes for the google-search Langflow components."""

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
    "google_search": Service(
        "google_search",
        "Google Search",
        "/serp/google",
        None,
        (
            Field("query", "Search query", required=True),
            Field(
                "type",
                "Search type",
                default="search",
                options=("search", "images", "news", "maps", "places", "videos"),
            ),
            Field("number", "Results", "int", 3),
            Field("page", "Page", "int", 1),
            Field("country", "Country"),
            Field("language", "Language"),
        ),
        advanced=("range", "image_size", "resolve_links"),
    ),
}
