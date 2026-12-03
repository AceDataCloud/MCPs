"""One-shot transport for the public Claude-compatible APIs."""

from typing import Any

import httpx
from mcp.server.fastmcp.exceptions import ToolError

from core.config import settings


async def post(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    token = settings.api_token.strip()
    if not token or token.lower().startswith("bearer "):
        raise ToolError("Configure a raw Ace Data Cloud application key without the Bearer prefix.")
    headers = {"authorization": f"Bearer {token}", "accept": "application/json"}
    if path.startswith("/v1/messages"):
        headers["anthropic-version"] = "2023-06-01"
    try:
        async with httpx.AsyncClient(
            follow_redirects=False, timeout=settings.request_timeout
        ) as client:
            response = await client.post(
                settings.api_base_url.rstrip("/") + path, json=payload, headers=headers
            )
    except httpx.HTTPError as error:
        raise ToolError(
            "Claude connection failed. Check request history before resubmitting."
        ) from error
    if not 200 <= response.status_code < 300:
        raise ToolError(
            f"Claude returned HTTP {response.status_code}. Check access and request history."
        )
    try:
        result = response.json()
    except ValueError as error:
        raise ToolError("Claude returned invalid JSON. Check request history.") from error
    if not isinstance(result, dict):
        raise ToolError("Claude returned an unexpected response. Check request history.")
    if result.get("error") or result.get("success") is False:
        raise ToolError("Claude reported an error. Check request history before resubmitting.")
    return result
