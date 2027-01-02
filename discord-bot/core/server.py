"""MCP Server initialization."""

import logging

from mcp.types import Icon

from core.config import settings
from core.telemetry import TelemetryFastMCP

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# Suppress noisy loggers
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Initialize FastMCP server
mcp = TelemetryFastMCP(
    settings.server_name,
    icons=[
        Icon(
            src="https://cdn.acedata.cloud/assets/services/discord-bot/icon-3abed011a1cb.png",
            mimeType="image/png",
        )
    ],
    host="0.0.0.0",
)

logger.info(f"Initialized MCP server: {settings.server_name}")
