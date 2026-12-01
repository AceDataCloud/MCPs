"""HTTP client for the Localization API."""

from typing import Any, Literal

import httpx

from core.config import settings
from core.exceptions import LocalizationAPIError, LocalizationAuthError, LocalizationTimeoutError

LocalizationInput = str | dict[str, Any]
LocalizationModel = Literal["gpt-3.5", "gpt-4"]
LocalizationLocale = Literal[
    "en",
    "de",
    "pt",
    "es",
    "fr",
    "zh-CN",
    "zh-TW",
    "it",
    "ko",
    "ja",
    "ru",
    "pl",
    "fi",
    "sv",
    "el",
    "uk",
    "ar",
    "sr",
]
LocalizationExtension = Literal["md", "json"]


class LocalizationClient:
    """Submit one request with the local application's bearer token."""

    def __init__(self, api_token: str | None = None, base_url: str | None = None) -> None:
        self.api_token = (api_token if api_token is not None else settings.api_token).strip()
        self.base_url = (base_url or settings.api_base_url).rstrip("/")
        self.timeout = settings.request_timeout

    async def translate(
        self,
        input: dict[str, str],
        locale: LocalizationLocale,
        model: LocalizationModel | None = None,
    ) -> dict[str, Any]:
        if not self.api_token:
            raise LocalizationAuthError("Configure a Localization application key.")
        payload: dict[str, Any] = {"input": input, "locale": locale, "extension": "json"}
        if model is not None:
            payload["model"] = model
        try:
            async with httpx.AsyncClient(
                follow_redirects=False, timeout=self.timeout
            ) as http_client:
                response = await http_client.post(
                    f"{self.base_url}/localization/translate",
                    json=payload,
                    headers={
                        "accept": "application/json",
                        "authorization": "Bearer " + self.api_token,
                    },
                )
        except httpx.TimeoutException as exc:
            raise LocalizationTimeoutError(
                "Localization timed out. Check the original request history before retrying."
            ) from exc
        except httpx.HTTPError as exc:
            raise LocalizationAPIError(
                message="Localization could not connect to the API."
            ) from exc

        if response.status_code in (401, 403):
            raise LocalizationAuthError("The application key could not access Localization.")
        if response.status_code == 429:
            raise LocalizationAPIError(
                message="Localization is rate limited. Try again later.", status_code=429
            )
        if response.status_code != 200:
            raise LocalizationAPIError(
                message=f"Localization returned HTTP {response.status_code}.",
                status_code=response.status_code,
            )
        try:
            result = response.json()
        except ValueError as exc:
            raise LocalizationAPIError(message="Localization returned invalid JSON.") from exc
        if not isinstance(result, dict):
            raise LocalizationAPIError(message="Localization returned an unexpected response.")
        return result


client = LocalizationClient()
