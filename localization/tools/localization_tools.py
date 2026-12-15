"""Localization translation tools."""

import json
from typing import Annotated

from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from core.client import (
    LocalizationExtension,
    LocalizationInput,
    LocalizationLocale,
    LocalizationModel,
    client,
)
from core.content import LocalizationContent
from core.exceptions import LocalizationError
from core.server import mcp


@mcp.tool(
    annotations=ToolAnnotations(
        title="Translate content",
        readOnlyHint=False,
        destructiveHint=False,
        idempotentHint=False,
        openWorldHint=True,
    )
)
async def localization_translate(
    input: Annotated[
        LocalizationInput, Field(description="Markdown string or JSON object to translate.")
    ],
    locale: Annotated[
        LocalizationLocale, Field(description="Target locale for the translated output.")
    ],
    extension: Annotated[
        LocalizationExtension,
        Field(description="Use md for Markdown strings or json for objects with string leaves."),
    ],
    model: Annotated[
        LocalizationModel | None, Field(description="Optional public translation model.")
    ] = None,
) -> str:
    """Translate Markdown or JSON with one billable request. JSON retains its original structure."""
    try:
        content = LocalizationContent(input, extension)
        result = await client.translate(input=content.messages, locale=locale, model=model)
        if result.get("success") is False or result.get("locale") != locale:
            raise ValueError("The translation response did not match the requested locale.")
        response: dict[str, object] = {
            "locale": locale,
            "data": content.restore(result.get("data")),
        }
        if result.get("model") in ("gpt-3.5", "gpt-4"):
            response["model"] = result["model"]
        return json.dumps(response, ensure_ascii=False, indent=2, allow_nan=False)
    except (ValueError, LocalizationError) as exc:
        raise ToolError(str(exc)) from exc
