"""Import and retrieve caller-owned ACE Music reference assets."""

from typing import Annotated
from urllib.parse import urlsplit

from pydantic import Field

from core.client import client
from core.server import mcp
from core.tool_annotations import EXTERNAL_WRITE, READ
from core.types import AssetType
from core.utils import format_result


@mcp.tool(annotations=EXTERNAL_WRITE.model_copy(update={"title": "Upload asset"}))
async def acemusic_upload_asset(
    type: AssetType,
    url: str,
    name: str | None = None,
    callback_url: str | None = None,
    idempotency_key: str | None = None,
) -> str:
    """Import one MIDI or video as a separately priced reference.

    Image import and reference generation currently return HTTP 503. Existing image
    assets remain readable using acemusic_get_asset and acemusic_list_assets.

    Query the returned task_id using acemusic_get_task. The completed import
    provides data.id and data.type for subsequent v1.1 idea generation.
    """
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.fragment
    ):
        raise ValueError("Use a public HTTPS URL without embedded credentials or a fragment")
    payload = {"action": "upload", "type": type, "url": url, "async": True}
    if name is not None:
        payload["name"] = name
    if callback_url is not None:
        payload["callback_url"] = callback_url
    return format_result(
        await client.request("/acemusic/assets", payload, idempotency_key=idempotency_key),
        submission=True,
    )


@mcp.tool(annotations=READ.model_copy(update={"title": "Get asset"}))
async def acemusic_get_asset(id: Annotated[str, Field(min_length=1)]) -> str:
    """Read one owned asset by its asset ID. This authenticated lookup is free."""
    return format_result(await client.request("/acemusic/assets", {"action": "retrieve", "id": id}))


@mcp.tool(annotations=READ.model_copy(update={"title": "List assets"}))
async def acemusic_list_assets(
    page: Annotated[int, Field(ge=1)] = 1,
    page_size: Annotated[int, Field(ge=1, le=100)] = 20,
    type: AssetType | None = None,
) -> str:
    """List owned assets with optional type filtering. This authenticated lookup is free."""
    payload = {"action": "retrieve", "page": page, "page_size": page_size}
    if type is not None:
        payload["type"] = type
    return format_result(await client.request("/acemusic/assets", payload))
