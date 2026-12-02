"""Initialize the local Dreamina MCP server."""

import logging

from mcp.server.fastmcp import FastMCP
from mcp.types import Icon

from core.config import settings

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

mcp = FastMCP(
    settings.server_name,
    icons=[
        Icon(
            src="https://cdn.acedata.cloud/cbe3ae254e.png",
            mimeType="image/png",
        )
    ],
)
