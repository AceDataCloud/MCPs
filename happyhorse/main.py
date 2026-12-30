#!/usr/bin/env python3
"""Happy Horse MCP server entrypoint."""

import argparse
import contextlib
import logging
import sys
from importlib import metadata

from dotenv import load_dotenv
from pydantic import AnyHttpUrl

load_dotenv()

from core.config import settings
from core.server import mcp
from core.server_card import registered_tool_cards

logger = logging.getLogger(__name__)


def get_version() -> str:
    """Return the installed package version."""
    try:
        return metadata.version("mcp-happyhorse")
    except metadata.PackageNotFoundError:
        return "dev"


def safe_print(text: str) -> None:
    """Write status messages to stderr without corrupting stdio transport."""
    if not sys.stderr.isatty():
        logger.debug("[Happy Horse MCP] %s", text)
        return
    print(text, file=sys.stderr)


def main() -> None:
    """Run Happy Horse MCP over stdio or HTTP."""
    parser = argparse.ArgumentParser(
        description="Happy Horse MCP Server - AI video generation and editing"
    )
    parser.add_argument("--version", action="version", version=f"mcp-happyhorse {get_version()}")
    parser.add_argument("--transport", choices=["stdio", "http"], default=settings.transport)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if not settings.is_configured and args.transport != "http":
        safe_print("ACEDATACLOUD_API_TOKEN is required for stdio mode")
        raise SystemExit(1)

    import prompts  # noqa: F401, I001
    import tools  # noqa: F401

    if args.transport == "stdio":
        mcp.run(transport="stdio")
        return

    import uvicorn
    from starlette.applications import Starlette
    from starlette.requests import Request
    from starlette.responses import JSONResponse, RedirectResponse
    from starlette.routing import BaseRoute, Mount, Route

    from core.oauth import sse_routes
    from core.server import exchange_provider, oauth_provider

    async def health(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})

    async def favicon(_request: Request) -> RedirectResponse:
        return RedirectResponse(
            "https://img.alicdn.com/imgextra/i1/O1CN01HtmeRD1ubFJYSMwQf_!!6000000006055-2-tps-160-160.png",
            status_code=301,
        )

    async def server_card(_request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "serverInfo": {"name": "Happy Horse MCP"},
                "authentication": {"required": True, "schemes": ["bearer", "oauth2"]},
                "tools": registered_tool_cards(mcp),
                "prompts": [
                    {
                        "name": "happyhorse_video_workflow",
                        "description": "Recommended generation and polling workflow",
                    }
                ],
                "resources": [],
            }
        )

    @contextlib.asynccontextmanager
    async def lifespan(_app: Starlette):  # type: ignore[no-untyped-def]
        async with mcp.session_manager.run():
            yield

    mcp.settings.stateless_http = True
    mcp.settings.json_response = True
    mcp.settings.streamable_http_path = "/mcp"

    routes: list[BaseRoute] = [
        Route("/health", health),
        Route("/favicon.ico", favicon),
        Route("/.well-known/mcp/server-card.json", server_card),
    ]
    if oauth_provider:
        routes.append(Route("/oauth/callback", oauth_provider.handle_callback))
    routes.extend(sse_routes(mcp, mixed=exchange_provider is not None))
    # Keep the legacy SSE metadata at the issuer root. Advertise the
    # exact resource URI used by Streamable HTTP clients (RFC 9728).
    if mcp.settings.auth:
        mcp.settings.auth.resource_server_url = AnyHttpUrl(
            f"{str(mcp.settings.auth.issuer_url).rstrip('/')}{mcp.settings.streamable_http_path}"
        )
    routes.append(Mount("/", app=mcp.streamable_http_app()))

    app = Starlette(routes=routes, lifespan=lifespan)
    if exchange_provider is not None:
        from core.exchange import apply_exchange

        apply_exchange(app, exchange_provider)
    uvicorn.run(app, host="0.0.0.0", port=args.port, access_log=exchange_provider is None)


if __name__ == "__main__":
    main()
