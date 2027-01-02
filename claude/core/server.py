"""Initialize the Claude MCP server."""

import logging

from mcp.types import Icon

from core.config import settings
from core.telemetry import TelemetryFastMCP

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
mcp = TelemetryFastMCP(
    settings.server_name,
    icons=[Icon(src="https://cdn.acedata.cloud/8fnw4v.jpg", mimeType="image/jpeg")],
)
