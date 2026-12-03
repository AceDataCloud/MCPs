"""Initialize the Claude MCP server."""

import logging

from mcp.server.fastmcp import FastMCP
from mcp.types import Icon

from core.config import settings

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
mcp = FastMCP(
    settings.server_name,
    icons=[Icon(src="https://cdn.acedata.cloud/8fnw4v.jpg", mimeType="image/jpeg")],
)
