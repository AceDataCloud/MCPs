"""OAuth 2.1 provider for the hosted Happy Horse MCP server."""

import base64
import hashlib
import json
import secrets
import time
from typing import TYPE_CHECKING
from urllib.parse import urlencode

import httpx
from loguru import logger
from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    OAuthClientInformationFull,
    OAuthToken,
    RefreshToken,
)
from redis.asyncio import Redis
from starlette.requests import Request
from starlette.responses import JSONResponse, RedirectResponse
from starlette.routing import BaseRoute, Route

from core.client import set_request_api_token
from core.config import settings
from core.oauth_state import STATE_TTL_SECONDS, OAuthStateStore

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP

MCP_ACCESS_SCOPE = "mcp:access"


def sse_routes(mcp: "FastMCP", *, mixed: bool) -> list[BaseRoute]:
    """Keep the original metadata and use the SDK auth stack for mixed SSE."""
    if not mixed:
        return mcp.sse_app().routes
    auth = mcp.settings.auth
    if auth is None:
        raise ValueError("Mixed HTTP requires OAuth")
    # SSE accepts only direct keys. ExchangeBoundary rejects JWTs on both
    # SSE routes. Bind their discovery document to the original issuer root.
    mcp.settings.auth = auth.model_copy(
        update={"resource_server_url": auth.issuer_url, "validate_token_resource": False}
    )
    try:
        app = mcp.sse_app()
    finally:
        mcp.settings.auth = auth
    return [
        Route("/sse", endpoint=app, methods=["GET"]),
        Route("/messages/", endpoint=app, methods=["POST"]),
        *(route for route in app.routes if getattr(route, "path", "") not in {"/sse", "/messages"}),
    ]


def _normalize_scopes(scopes: list[str] | None) -> list[str]:
    return scopes or [MCP_ACCESS_SCOPE]


class AceDataCloudOAuthProvider:
    """Delegate login to AceDataCloud and issue a durable API credential."""

    def __init__(self, redis_client: Redis | None = None, state_key: str = "") -> None:
        self._state = OAuthStateStore(
            settings.server_name, redis_client=redis_client, state_key=state_key
        )
        self._clients = self._state.clients
        self._auth_codes = self._state.codes
        self._access_tokens: dict[str, AccessToken] = {}
        self._revoked_tokens = self._state.revoked
        self._pending_auth = self._state.pending

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        return await self._state.get_client(client_id)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        await self._state.register_client(client_info)

    async def authorize(
        self, client: OAuthClientInformationFull, params: AuthorizationParams
    ) -> str:
        """Redirect the MCP client to AceDataCloud consent."""
        redirect_uri = str(params.redirect_uri)
        if redirect_uri not in {str(uri) for uri in client.redirect_uris or []}:
            raise ValueError("OAuth redirect_uri is not registered for this client")
        mcp_state = secrets.token_urlsafe(32)
        code_verifier = secrets.token_urlsafe(48)
        digest = hashlib.sha256(code_verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
        pending = {
            "client_id": client.client_id,
            "redirect_uri": redirect_uri,
            "state": params.state,
            "code_challenge": params.code_challenge,
            "redirect_uri_provided_explicitly": params.redirect_uri_provided_explicitly,
            "scopes": _normalize_scopes(params.scopes),
            "resource": str(params.resource) if params.resource else None,
            "auth_code_verifier": code_verifier,
        }
        await self._state.put_pending(mcp_state, pending)
        auth_params = {
            "client_id": settings.oauth_client_id,
            "redirect_uri": f"{settings.server_url}/oauth/callback",
            "response_type": "code",
            "scope": (
                "profile:read applications:read applications:write "
                "credentials:read credentials:write"
            ),
            "state": mcp_state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        return f"{settings.auth_base_url}/oauth2/authorize?{urlencode(auth_params)}"

    async def handle_callback(self, request: Request) -> RedirectResponse | JSONResponse:
        """Exchange the AceDataCloud callback code and return to the MCP client."""
        mcp_state = request.query_params.get("state")
        upstream_code = request.query_params.get("code")
        if not mcp_state or not upstream_code:
            return JSONResponse({"error": "Missing state or code parameter"}, status_code=400)
        pending = await self._state.take_pending(mcp_state)
        if not pending:
            return JSONResponse({"error": "Invalid or expired state"}, status_code=400)
        try:
            jwt_token = await self._exchange_code(
                upstream_code, str(pending.get("auth_code_verifier", ""))
            )
            if not jwt_token:
                return JSONResponse(
                    {"error": "Failed to exchange authorization code"}, status_code=502
                )
            api_token = await self._get_user_credential(
                jwt_token, pending["client_id"], pending.get("resource")
            )
            if not api_token:
                return JSONResponse(
                    {
                        "error": "Could not issue a credential for this connector. "
                        "Please reconnect. If the problem persists, contact support."
                    },
                    status_code=403,
                )
            code_value = secrets.token_urlsafe(48)
            auth_code = AuthorizationCode(
                code=code_value,
                scopes=_normalize_scopes(pending.get("scopes")),
                expires_at=time.time() + STATE_TTL_SECONDS,
                client_id=str(pending["client_id"]),
                code_challenge=pending["code_challenge"],
                redirect_uri=pending["redirect_uri"],
                redirect_uri_provided_explicitly=pending["redirect_uri_provided_explicitly"],
                resource=pending.get("resource"),
            )
            await self._state.put_code(auth_code, api_token)
            redirect_params = {"code": code_value}
            if pending.get("state"):
                redirect_params["state"] = pending["state"]
            redirect_uri = str(pending["redirect_uri"])
            separator = "&" if "?" in redirect_uri else "?"
            return RedirectResponse(
                f"{redirect_uri}{separator}{urlencode(redirect_params)}",
                status_code=302,
            )
        except Exception:
            logger.error("OAuth callback failed")
            return JSONResponse({"error": "Internal server error"}, status_code=500)

    async def load_authorization_code(
        self,
        client: OAuthClientInformationFull,  # noqa: ARG002
        authorization_code: str,
    ) -> AuthorizationCode | None:
        data = await self._state.get_code(authorization_code)
        if not data:
            return None
        if data[0].expires_at < time.time():
            await self._state.delete_code(authorization_code)
            return None
        return data[0]

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode
    ) -> OAuthToken:
        data = await self._state.take_code(authorization_code.code)
        if not data:
            raise ValueError("Authorization code not found or already used")
        return await self._issue_legacy_token(client, authorization_code, data[1])

    async def _issue_legacy_token(
        self,
        client: OAuthClientInformationFull,
        authorization_code: AuthorizationCode,
        api_token: str,
    ) -> OAuthToken:
        client_id = client.client_id or ""
        await self._state.clear_revoked(api_token)
        self._access_tokens[api_token] = AccessToken(
            token=api_token,
            client_id=client_id,
            scopes=_normalize_scopes(authorization_code.scopes),
            expires_at=None,
        )
        return OAuthToken(
            access_token=api_token,
            token_type="Bearer",
            scope=" ".join(_normalize_scopes(authorization_code.scopes)),
        )

    async def load_refresh_token(
        self,
        client: OAuthClientInformationFull,  # noqa: ARG002
        refresh_token: str,  # noqa: ARG002
    ) -> RefreshToken | None:
        return None

    async def exchange_refresh_token(
        self,
        client: OAuthClientInformationFull,  # noqa: ARG002
        refresh_token: RefreshToken,  # noqa: ARG002
        scopes: list[str],  # noqa: ARG002
    ) -> OAuthToken:
        from mcp.server.auth.provider import TokenError

        raise TokenError(
            error="invalid_grant",
            error_description="This server issues expiring tokens; refresh is not supported.",
        )

    async def load_access_token(self, token: str) -> AccessToken | None:
        if await self._state.is_revoked(token):
            return None
        access_token = self._access_tokens.get(token)
        if access_token:
            set_request_api_token(token)
            return access_token
        set_request_api_token(token)
        return AccessToken(token=token, client_id="direct", scopes=[MCP_ACCESS_SCOPE])

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        if isinstance(token, AccessToken):
            self._access_tokens.pop(token.token, None)
            await self._state.revoke(token.token)

    async def _exchange_code(self, code: str, code_verifier: str) -> str | None:
        try:
            async with httpx.AsyncClient(timeout=30) as http_client:
                response = await http_client.post(
                    f"{settings.auth_base_url}/oauth2/token",
                    data={
                        "grant_type": "authorization_code",
                        "code": code,
                        "client_id": settings.oauth_client_id,
                        "redirect_uri": f"{settings.server_url}/oauth/callback",
                        "code_verifier": code_verifier,
                    },
                )
            if response.status_code != 200:
                logger.error("OAuth token exchange failed: {}", response.status_code)
                return None
            token = response.json().get("access_token")
            return token if isinstance(token, str) else None
        except Exception:
            logger.exception("OAuth token exchange failed")
            return None

    @staticmethod
    def _decode_jwt_payload(token: str) -> dict[str, object] | None:
        try:
            parts = token.split(".")
            if len(parts) != 3:
                return None
            payload = parts[1] + "=" * (-len(parts[1]) % 4)
            result = json.loads(base64.urlsafe_b64decode(payload))
            return result if isinstance(result, dict) else None
        except (ValueError, json.JSONDecodeError):
            return None

    async def _get_user_credential(
        self,
        jwt_token: str,
        client_id: str = "",  # noqa: ARG002
        resource: str | None = None,  # noqa: ARG002
    ) -> str | None:
        return await self._provision_credential(jwt_token, "token")

    async def _provision_credential(self, jwt_token: str, field: str) -> str | None:
        """Return only the field needed by the active OAuth provider."""
        headers = {"Authorization": f"Bearer {jwt_token}"}
        claims = self._decode_jwt_payload(jwt_token)
        user_id = str(claims.get("user_id")) if claims and claims.get("user_id") else None

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                apps_url = f"{settings.platform_base_url}/api/v1/applications/"
                apps_params: dict[str, str] = {
                    "limit": "10",
                    "ordering": "-created_at",
                    "type": "Usage",
                    "scope": "Global",
                }
                if user_id:
                    apps_params["user_id"] = user_id
                app_resp = await client.get(apps_url, params=apps_params, headers=headers)

                application_id: str | None = None
                if app_resp.status_code != 200:
                    return None
                app_data = app_resp.json()
                items = app_data.get("items", app_data.get("results"))
                if not isinstance(items, list):
                    return None
                if items:
                    application_id = items[0].get("id")
                    if not application_id:
                        return None

                if not application_id:
                    create_app_resp = await client.post(
                        apps_url,
                        headers={**headers, "Content-Type": "application/json"},
                        json={"type": "Usage", "scope": "Global"},
                    )
                    if create_app_resp.status_code not in (200, 201):
                        logger.error(
                            f"Failed to create Global Application: {create_app_resp.status_code}"
                        )
                        return None
                    application_id = create_app_resp.json().get("id")

                if not application_id:
                    return None

                # The backend derives the service from the verified OAuth client;
                # it never accepts a caller-selected service or reuses broad tokens.
                cred_resp = await client.post(
                    f"{settings.platform_base_url}/api/v1/credentials/hosted-mcp/",
                    headers={**headers, "Content-Type": "application/json"},
                    json={},
                )
                if cred_resp.status_code not in (200, 201):
                    logger.error(f"Failed to create OAuth MCP Credential: {cred_resp.status_code}")
                    return None
                data = cred_resp.json()
                value = data.get(field) if isinstance(data, dict) else None
                return value if isinstance(value, str) and value else None
        except Exception:
            logger.error("Managed MCP Credential provisioning failed")
            return None
