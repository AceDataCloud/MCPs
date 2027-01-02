"""Initialize the local Localization MCP server."""

import logging

from mcp.types import Icon

from core.config import settings
from core.telemetry import TelemetryFastMCP

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

mcp = TelemetryFastMCP(
    settings.server_name,
    icons=[
        Icon(
            src="https://cdn.acedata.cloud/ce61d3228b.svg",
            mimeType="image/svg+xml",
        )
    ],
)
