"""Send Dreamina requests with the configured application key."""

from typing import Any

import httpx
from mcp.server.fastmcp.exceptions import ToolError

from core.config import settings


class DreaminaClient:
    def __init__(self) -> None:
        self.token = settings.api_token.strip()
        self.base_url = settings.api_base_url.rstrip("/")
        self.timeout = settings.request_timeout

    async def post(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self.token:
            raise ToolError("Configure a Dreamina application key.")
        try:
            async with httpx.AsyncClient(
                follow_redirects=False, timeout=self.timeout
            ) as http_client:
                response = await http_client.post(
                    f"{self.base_url}/dreamina/{endpoint}",
                    json=payload,
                    headers={"accept": "application/json", "authorization": f"Bearer {self.token}"},
                )
        except httpx.TimeoutException as exc:
            message = "Dreamina timed out."
            if endpoint == "videos":
                message += " Check the original request history before submitting again."
            raise ToolError(message) from exc
        except httpx.HTTPError as exc:
            raise ToolError("Dreamina could not connect to the API.") from exc

        if response.status_code in {401, 403}:
            raise ToolError(
                f"The application key could not access Dreamina (HTTP {response.status_code})."
            )
        if response.status_code == 429:
            raise ToolError("Dreamina is rate limited (HTTP 429). Try again later.")
        if response.status_code != 200:
            raise ToolError(f"Dreamina returned HTTP {response.status_code}.")
        try:
            data = response.json()
        except ValueError as exc:
            raise ToolError("Dreamina returned invalid JSON.") from exc
        if not isinstance(data, dict):
            raise ToolError("Dreamina returned an unexpected response.")
        return data


client = DreaminaClient()
