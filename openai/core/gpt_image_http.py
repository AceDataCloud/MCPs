"""Streamable HTTP transport for the isolated GPT Image profile."""

import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route
from starlette.types import ASGIApp, Receive, Scope, Send

from core.client import request_api_token
from core.server_card import registered_tool_cards
from gpt_image_tools import create_server

PUBLIC_HOST = "gpt-image.mcp.acedata.cloud"
BEARER = re.compile(r"Bearer +([A-Za-z0-9._~+/-]+=*)", re.IGNORECASE | re.ASCII)


class RequireApplicationKey:
    """Forward a caller-supplied key for API authorization at the Ace gateway."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        authorization = Headers(scope=scope).getlist("authorization")
        bearer = BEARER.fullmatch(authorization[0]) if len(authorization) == 1 else None
        if bearer is None:
            response = JSONResponse(
                {"error": "An Ace Data Cloud application key is required."},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )
            await response(scope, receive, send)
            return

        with request_api_token(bearer[1]):
            await self.app(scope, receive, send)


def create_app() -> Starlette:
    server = create_server(
        transport_security=TransportSecuritySettings(
            allowed_hosts=[
                PUBLIC_HOST,
                f"{PUBLIC_HOST}:443",
                "127.0.0.1",
                "127.0.0.1:*",
                "localhost",
                "localhost:*",
            ],
            allowed_origins=[f"https://{PUBLIC_HOST}"],
        ),
    )
    server.settings.stateless_http = True
    server.settings.json_response = True

    async def health(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    async def server_card(_request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "serverInfo": {"name": server.name},
                "authentication": {"required": True, "schemes": ["bearer"]},
                "tools": registered_tool_cards(server),
                "prompts": [],
                "resources": [],
            }
        )

    @asynccontextmanager
    async def lifespan(_app: Starlette) -> AsyncIterator[None]:
        async with server.session_manager.run():
            yield

    return Starlette(
        routes=[
            Route("/health", health),
            Route("/.well-known/mcp/server-card.json", server_card),
            Mount("/", app=RequireApplicationKey(server.streamable_http_app())),
        ],
        lifespan=lifespan,
    )
