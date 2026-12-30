# Generated from shared/profile_oauth.py by scripts/sync_oauth.py; do not edit.

"""Keep a mounted tool profile on its original OAuth issuer and API keys."""

import time
from typing import Any

from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    AuthorizeError,
    OAuthClientInformationFull,
)

from core.client import set_request_api_token
from core.exchange import ExchangeProvider
from core.oauth import AceDataCloudOAuthProvider


class ProfileProvider(AceDataCloudOAuthProvider):
    def __init__(self, primary: ExchangeProvider, path: str) -> None:
        # Use the existing enrollment, callback, codes and key revocations.
        self._state = primary._state
        self._access_tokens = primary._access_tokens
        self._origin = primary.issuer
        self._profile = primary.issuer + path

    async def authorize(
        self, client: OAuthClientInformationFull, params: AuthorizationParams
    ) -> str:
        if params.resource not in (
            None,
            self._origin,
            self._origin + "/",
            self._profile,
            self._profile + "/mcp",
        ):
            raise AuthorizeError("invalid_request", "Invalid profile resource")
        return await super().authorize(client, params)

    async def load_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: str
    ) -> AuthorizationCode | None:
        # Profile OAuth routes share the issuer. Refuse a primary JWT code
        # before the SDK consumes it or mistakes its encrypted payload for a key.
        row = await self._state.get_code(authorization_code)
        if not row or row[1].startswith("jwt:"):
            return None
        code = row[0]
        if code.client_id != client.client_id or code.expires_at <= time.time():
            return None
        return code

    async def load_access_token(self, token: str) -> AccessToken | None:
        set_request_api_token(None)
        if not token or "." in token:
            return None
        return await super().load_access_token(token)


def profile_options(
    options: dict[str, Any], primary: ExchangeProvider, path: str
) -> dict[str, Any]:
    """Keep the child routes independent of the primary /mcp audience."""
    auth = options["auth"]
    return {
        **options,
        "auth_server_provider": ProfileProvider(primary, path),
        "auth": auth.model_copy(
            update={"resource_server_url": auth.issuer_url, "validate_token_resource": False}
        ),
    }
