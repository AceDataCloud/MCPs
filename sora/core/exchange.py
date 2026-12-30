# Generated from shared/exchange.py by scripts/sync_oauth.py; do not edit.

"""Dedicated OAuth resource for hosted MCPs. Legacy deployments use core.oauth."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import secrets
import time
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import UUID, uuid4

import httpx
from mcp.server.auth.middleware.client_auth import AuthenticationError, ClientAuthenticator
from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    AuthorizeError,
    OAuthClientInformationFull,
    OAuthToken,
    RefreshToken,
    TokenError,
)
from mcp.shared.auth import OAuthClientMetadata
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.exceptions import ExceptionMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from core.client import set_request_api_token
from core.config import settings
from core.oauth_state import STATE_TTL_SECONDS, OAuthStateStore

if TYPE_CHECKING:
    from collections.abc import AsyncIterator

    from mcp.server.fastmcp import FastMCP

MCP_SCOPE = "mcp:access"
JWT_FORMAT = re.compile(r"[A-Za-z0-9_-]+[.][A-Za-z0-9_-]+[.][A-Za-z0-9_-]+")
EXCHANGE_PATH = "/api/v1/auth/exchange/"
NO_STORE = {"Cache-Control": "no-store", "Pragma": "no-cache"}


def exchange_enabled() -> bool:
    value = os.getenv("MCP_TOKEN_EXCHANGE_ENABLED", "").strip().lower()
    if value not in {"", "0", "1", "false", "true"}:
        raise ValueError("MCP_TOKEN_EXCHANGE_ENABLED must be true or false")
    return value in {"1", "true"}


def _origin(raw: str) -> str:
    parsed = urlsplit(raw)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("An HTTPS origin without credentials, path or query is required")
    return raw.rstrip("/")


def _redirect_allowed(uri: str) -> bool:
    parsed = urlsplit(uri)
    if parsed.fragment or parsed.username is not None:
        return False
    if parsed.scheme == "https":
        return bool(parsed.hostname)
    if parsed.scheme == "http":
        return parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    # RFC 8252 native apps may use a reverse-domain private-use scheme.
    return "." in parsed.scheme and not parsed.netloc and parsed.path.startswith("/")


class ExchangeUnavailable(Exception):
    """Temporary dependency failure. Never include upstream bodies or credentials."""


def _response(response: httpx.Response) -> dict[str, Any]:
    if response.status_code in {400, 401, 403}:
        return {}
    if response.status_code not in {200, 201}:
        raise ExchangeUnavailable
    try:
        data = response.json()
    except ValueError:
        raise ExchangeUnavailable from None
    if not isinstance(data, dict):
        raise ExchangeUnavailable
    return data


def _access_token(
    data: dict[str, Any], *, audience: str, scope: str, issuer: str, max_ttl: int
) -> tuple[str, int]:
    """Check the wire contract on the trusted Auth response, never on caller claims.

    Only Auth verifies incoming signatures. Bound the advertised lifetime by
    both its response and the actual expiry, including time spent in Redis.
    """
    token = data.get("access_token")
    ttl = data.get("expires_in")
    if (
        not isinstance(token, str)
        or not JWT_FORMAT.fullmatch(token)
        or type(ttl) is not int
        or not 0 < ttl <= max_ttl
        or data.get("token_type") != "Bearer"
        or data.get("scope") != scope
        or not isinstance(data.get("client_id"), str)
        or not data["client_id"]
    ):
        raise ExchangeUnavailable
    try:
        header, claims = (
            json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
            for part in token.split(".")[:2]
        )
    except (ValueError, RecursionError):
        raise ExchangeUnavailable from None
    if (
        not isinstance(header, dict)
        or header.get("typ") != "at+jwt"
        or header.get("alg") != "RS256"
        or not isinstance(claims, dict)
        or claims.get("aud") != audience
        or claims.get("iss") != issuer
        or type(claims.get("exp")) is not int
        or claims["exp"] > time.time() + max_ttl + 30
    ):
        raise ExchangeUnavailable
    expiry = min(claims["exp"], int(time.time()) + ttl)
    if expiry <= time.time():
        raise ExchangeUnavailable
    return token, expiry


async def _service_credential(client: httpx.AsyncClient, subject: str) -> str | JSONResponse:
    """Ask Platform for a service-bound ID only. Never accept a legacy key response."""
    response = await client.post(
        _origin(getattr(settings, "platform_base_url", "")) + "/api/v1/credentials/hosted-mcp/",
        headers={"Authorization": "Bearer " + subject},
        json={"exchange_only": True},
    )
    if response.status_code == 400:
        try:
            error = response.json()
        except ValueError:
            raise ExchangeUnavailable from None
        if isinstance(error, dict) and error.get("code") == "global_usage_required":
            return JSONResponse(
                {
                    "error": "global_usage_required",
                    "message": "Open https://platform.acedata.cloud/console/applications, initialize your General application and reconnect.",
                },
                400,
                headers=NO_STORE,
            )
    data = _response(response)
    if not data:
        return JSONResponse({"error": "access_denied"}, 403, headers=NO_STORE)
    try:
        if set(data) != {"id"} or not isinstance(data["id"], str):
            raise ExchangeUnavailable
        return str(UUID(data["id"]))
    except ValueError:
        raise ExchangeUnavailable from None


class ExchangeProvider:
    """MCP OAuth authorization server with separate downstream execution authority."""

    def __init__(self, *, account: bool = False) -> None:
        self.issuer = _origin(settings.server_url)
        self.resource = self.issuer + "/mcp"
        self.auth = _origin(settings.auth_base_url)
        secret = os.getenv("MCP_EXCHANGE_WORKLOAD_SECRET", "")
        if len(secret) < 32 or not settings.oauth_client_id:
            raise ValueError("Exchange requires a registered OAuth client and workload")
        self._basic = httpx.BasicAuth(settings.oauth_client_id, secret)
        if settings.api_token:
            raise ValueError("Remove ambient API credentials from the exchange deployment")
        if not os.getenv("MCP_OAUTH_REDIS_URL"):
            raise ValueError("Exchange requires shared OAuth state")
        self._state = OAuthStateStore("exchange-jwt-v1:" + self.resource)
        self.account = account
        self.scope = "platform.manage" if account else "api.invoke"
        self.target = "https://platform.acedata.cloud/" if account else "https://api.acedata.cloud/"
        if _origin(settings.api_base_url) != self.target.rstrip("/"):
            raise ValueError("Downstream API origin does not match the exchange audience")

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        return await self._state.get_client(client_id)

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        await self._state.register_client(client_info)

    async def authorize(
        self, client: OAuthClientInformationFull, params: AuthorizationParams
    ) -> str:
        redirect = str(params.redirect_uri)
        if (
            not client.client_id
            or redirect not in {str(uri) for uri in client.redirect_uris or []}
            or not _redirect_allowed(redirect)
            or params.resource != self.resource
            or not params.code_challenge
        ):
            raise AuthorizeError("invalid_request", "Check client, redirect URI, PKCE and resource")
        if params.scopes and params.scopes != [MCP_SCOPE]:
            raise AuthorizeError("invalid_scope")
        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(48)
        digest = hashlib.sha256(verifier.encode()).digest()
        await self._state.put_pending(
            state,
            {
                "client_id": client.client_id,
                "redirect_uri": redirect,
                "explicit": params.redirect_uri_provided_explicitly,
                "state": params.state,
                "challenge": params.code_challenge,
                "verifier": verifier,
            },
        )
        query = urlencode(
            {
                "client_id": settings.oauth_client_id,
                "redirect_uri": self.issuer + "/oauth/callback",
                "response_type": "code",
                "scope": "account" if self.account else "api.invoke",
                "state": state,
                "code_challenge": base64.urlsafe_b64encode(digest).decode().rstrip("="),
                "code_challenge_method": "S256",
            }
        )
        return f"{self.auth}/oauth2/authorize?{query}"

    async def handle_callback(self, request: Request) -> JSONResponse | RedirectResponse:
        params = request.query_params
        if len(params.getlist("code")) != 1 or len(params.getlist("state")) != 1:
            return JSONResponse({"error": "invalid_request"}, 400, headers=NO_STORE)
        pending = await self._state.take_pending(params["state"])
        if not pending or not params["code"]:
            return JSONResponse({"error": "invalid_grant"}, 400, headers=NO_STORE)
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            auth = _response(
                await client.post(
                    self.auth + "/oauth2/token",
                    data={
                        "grant_type": "authorization_code",
                        "code": params["code"],
                        "client_id": settings.oauth_client_id,
                        "redirect_uri": self.issuer + "/oauth/callback",
                        "code_verifier": pending["verifier"],
                    },
                )
            )
            jwt = auth.get("access_token")
            if not isinstance(jwt, str) or not jwt:
                return JSONResponse({"error": "invalid_grant"}, 400, headers=NO_STORE)
            body = {
                "audience": self.resource,
                "client_id": pending["client_id"],
                "subject_token": jwt,
            }
            if not self.account:
                credential = await _service_credential(client, jwt)
                if isinstance(credential, JSONResponse):
                    return credential
                body["credential_id"] = credential
            grant = _response(
                await client.post(self.auth + EXCHANGE_PATH, auth=self._basic, json=body)
            )
        if not grant:
            return JSONResponse({"error": "access_denied"}, 403, headers=NO_STORE)
        subject, expiry = _access_token(
            grant,
            audience=self.resource,
            issuer=self.issuer + "/",
            scope=MCP_SCOPE,
            max_ttl=15 * 86400,
        )
        if grant["client_id"] != pending["client_id"]:
            raise ExchangeUnavailable
        code = AuthorizationCode(
            code=secrets.token_urlsafe(48),
            scopes=[MCP_SCOPE],
            expires_at=min(expiry, time.time() + STATE_TTL_SECONDS),
            client_id=pending["client_id"],
            code_challenge=pending["challenge"],
            redirect_uri=pending["redirect_uri"],
            redirect_uri_provided_explicitly=pending["explicit"],
            resource=self.resource,
        )
        await self._state.put_code(code, json.dumps([subject, expiry]))
        redirect = pending["redirect_uri"]
        values = {"code": code.code}
        if pending["state"]:
            values["state"] = pending["state"]
        return RedirectResponse(
            redirect + ("&" if "?" in redirect else "?") + urlencode(values), 302, headers=NO_STORE
        )

    async def load_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: str
    ) -> AuthorizationCode | None:
        data = await self._state.get_code(authorization_code)
        if data and data[0].client_id == client.client_id and data[0].expires_at > time.time():
            return data[0]
        return None

    async def exchange_authorization_code(
        self, client: OAuthClientInformationFull, authorization_code: AuthorizationCode
    ) -> OAuthToken:
        if client.client_id != authorization_code.client_id:
            raise TokenError("invalid_grant")
        row = await self._state.take_code(authorization_code.code)
        if not row or row[0] != authorization_code or row[0].expires_at <= time.time():
            raise TokenError("invalid_grant")
        subject, expiry = json.loads(row[1])
        ttl = int(expiry - time.time())
        if ttl <= 0:
            raise TokenError("invalid_grant")
        return OAuthToken(
            access_token=subject, token_type="Bearer", scope=MCP_SCOPE, expires_in=ttl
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
        raise TokenError("invalid_grant", "Authorize again after consent expires")

    async def load_access_token(self, token: str) -> AccessToken | None:
        set_request_api_token(None)
        # Syntax is only a preflight. Auth authenticates M and authorizes
        # this workload for exactly one downstream audience on every request.
        if not JWT_FORMAT.fullmatch(token):
            return None
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            data = _response(
                await client.post(
                    self.auth + EXCHANGE_PATH,
                    auth=self._basic,
                    json={"audience": self.target, "subject_token": token},
                )
            )
        if not data:
            return None
        downstream, expiry = _access_token(
            data,
            audience=self.target,
            scope=self.scope,
            issuer=self.auth,
            max_ttl=300 if self.account else 3600,
        )
        outer_client = data.get("mcp_client_id")
        if (
            data["client_id"] != settings.oauth_client_id
            or not isinstance(outer_client, str)
            or not outer_client
        ):
            raise ExchangeUnavailable
        identity = AccessToken(
            token=token,
            client_id=outer_client,
            scopes=[MCP_SCOPE],
            expires_at=expiry,
            resource=self.resource,
        )
        set_request_api_token(downstream)
        return identity

    async def revoke_token(self, token: AccessToken | RefreshToken) -> None:
        set_request_api_token(None)
        if isinstance(token, AccessToken) and JWT_FORMAT.fullmatch(token.token):
            async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
                response = await client.post(
                    self.auth + "/oauth2/revoke",
                    auth=self._basic,
                    data={"token": token.token},
                )
            if response.status_code != 200:
                raise ExchangeUnavailable


async def _unavailable(_request: Request, _exc: Exception) -> JSONResponse:
    return JSONResponse({"error": "temporarily_unavailable"}, 503, headers=NO_STORE)


class ExchangeBoundary:
    """Clear the bearer context around each stateless request and enforce one resource."""

    def __init__(self, app: ASGIApp, resource: str) -> None:
        self.app = app
        self.resource = resource

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        set_request_api_token(None)
        try:
            request = Request(scope, receive)
            path = request.url.path.rstrip("/")
            if len(request.headers.getlist("authorization")) > 1:
                await JSONResponse({"error": "invalid_request"}, 400)(scope, receive, send)
                return
            # FastMCP's provider API does not expose the resource in POST
            # /token. Reject ambiguity before it consumes an authorization code.
            if request.method == "POST" and path in {
                "/authorize",
                "/token",
                "/register",
                "/revoke",
            }:
                raw = bytearray()
                async for part in request.stream():
                    raw.extend(part)
                    if len(raw) > 16384:
                        await JSONResponse({"error": "invalid_request"}, 413)(scope, receive, send)
                        return
                original_receive = receive
                buffered = True

                async def replay() -> Message:
                    nonlocal buffered
                    if buffered:
                        buffered = False
                        return {"type": "http.request", "body": bytes(raw)}
                    return await original_receive()

                receive = replay
                if path in {"/authorize", "/token"}:
                    fields = parse_qs(raw.decode("ascii", errors="replace"), keep_blank_values=True)
                    if fields.get("resource") != [self.resource]:
                        await JSONResponse({"error": "invalid_target"}, 400, headers=NO_STORE)(
                            scope, receive, send
                        )
                        return
            elif (
                request.method == "GET"
                and path == "/authorize"
                and request.query_params.getlist("resource") != [self.resource]
            ):
                await JSONResponse({"error": "invalid_target"}, 400, headers=NO_STORE)(
                    scope, receive, send
                )
                return
            await self.app(scope, receive, send)
        finally:
            set_request_api_token(None)


def exchange_app(mcp: FastMCP, provider: ExchangeProvider) -> Starlette:
    """Use a separate Streamable HTTP deployment, without the legacy SSE/direct-key routes."""
    mcp.settings.stateless_http = True
    mcp.settings.json_response = True
    mcp.settings.streamable_http_path = "/mcp"

    async def health(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    @asynccontextmanager
    async def lifespan(_app: Starlette) -> AsyncIterator[None]:
        async with mcp.session_manager.run():
            yield

    async def metadata(_request: Request) -> JSONResponse:
        # FastMCP advertises refresh tokens by default. This provider
        # deliberately requires a new user authorization after expiry.
        return JSONResponse(
            {
                "issuer": provider.issuer + "/",
                "authorization_endpoint": provider.issuer + "/authorize",
                "token_endpoint": provider.issuer + "/token",
                "registration_endpoint": provider.issuer + "/register",
                "revocation_endpoint": provider.issuer + "/revoke",
                "grant_types_supported": ["authorization_code"],
                "response_types_supported": ["code"],
                "token_endpoint_auth_methods_supported": [
                    "none",
                    "client_secret_post",
                    "client_secret_basic",
                ],
                "code_challenge_methods_supported": ["S256"],
                "scopes_supported": [MCP_SCOPE],
            },
            headers={"Access-Control-Allow-Origin": "*"},
        )

    async def register(request: Request) -> JSONResponse:
        # The SDK registration handler currently requires refresh_token even
        # for code-only clients. Keep validation and storage on its public types.
        try:
            registration = OAuthClientMetadata.model_validate_json(await request.body())
        except ValueError:
            return JSONResponse({"error": "invalid_client_metadata"}, 400, headers=NO_STORE)
        method = registration.token_endpoint_auth_method or "client_secret_post"
        if (
            not registration.redirect_uris
            or not all(_redirect_allowed(str(uri)) for uri in registration.redirect_uris)
            or method not in {"none", "client_secret_post", "client_secret_basic"}
            or registration.scope not in {None, MCP_SCOPE}
            or registration.response_types != ["code"]
            or "authorization_code" not in registration.grant_types
            or set(registration.grant_types) - {"authorization_code", "refresh_token"}
        ):
            return JSONResponse({"error": "invalid_client_metadata"}, 400, headers=NO_STORE)
        info = OAuthClientInformationFull.model_validate(
            {
                **registration.model_dump(),
                "client_id": str(uuid4()),
                "client_id_issued_at": int(time.time()),
                "client_secret": None if method == "none" else secrets.token_urlsafe(32),
                "token_endpoint_auth_method": method,
                "scope": MCP_SCOPE,
                "grant_types": ["authorization_code"],
            }
        )
        await provider.register_client(info)
        return JSONResponse(info.model_dump(mode="json", exclude_none=True), 201, headers=NO_STORE)

    async def revoke(request: Request) -> Response:
        # Public clients omit client_secret. Auth still verifies the subject,
        # workload and original grant before revoking the authorization.
        try:
            client = await ClientAuthenticator(provider).authenticate_request(request)
        except AuthenticationError:
            return JSONResponse({"error": "invalid_client"}, 401, headers=NO_STORE)
        form = await request.form()
        value = form.get("token")
        if not isinstance(value, str) or not value or len(form.getlist("token")) != 1:
            return JSONResponse({"error": "invalid_request"}, 400, headers=NO_STORE)
        token = await provider.load_access_token(value)
        if token and token.client_id == client.client_id:
            await provider.revoke_token(token)
        return Response(status_code=200, headers=NO_STORE)

    # Keep CORS limited to the same public OAuth endpoints as the SDK.
    def public_route(route: Route) -> Route:
        route.app = CORSMiddleware(
            route.app,
            allow_origins=["*"],
            allow_methods=["POST"],
            allow_headers=["Authorization", "Content-Type", "MCP-Protocol-Version"],
        )
        return route

    transport = mcp.streamable_http_app()
    # BearerAuthBackend runs before Starlette's route exception handler.
    transport.add_middleware(
        ExceptionMiddleware,
        handlers={httpx.HTTPError: _unavailable, ExchangeUnavailable: _unavailable},
    )
    app = Starlette(
        routes=[
            Route("/health", health),
            public_route(Route("/register", register, methods=["POST", "OPTIONS"])),
            public_route(Route("/revoke", revoke, methods=["POST", "OPTIONS"])),
            Route("/.well-known/oauth-authorization-server", metadata),
            Route("/oauth/callback", provider.handle_callback),
            Mount("/", app=transport),
        ],
        lifespan=lifespan,
        exception_handlers={httpx.HTTPError: _unavailable, ExchangeUnavailable: _unavailable},
    )
    app.add_middleware(ExchangeBoundary, resource=provider.resource)
    return app


def serve_exchange(mcp: FastMCP, provider: ExchangeProvider, port: int) -> None:
    import uvicorn

    # Callback URLs contain authorization codes.
    uvicorn.run(exchange_app(mcp, provider), host="0.0.0.0", port=port, access_log=False)
