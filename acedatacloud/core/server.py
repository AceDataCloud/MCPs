"""MCP server initialization."""

import logging
from typing import Any

from mcp.types import Icon

from contracts.tool_names import LEGACY_TOOL_NAMES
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

# Build FastMCP kwargs, enabling OAuth 2.1 (DCR) when MCP_SERVER_URL is set.
mcp_kwargs: dict = {"host": "0.0.0.0"}
oauth_provider = None

if settings.server_url:
    from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions, RevocationOptions
    from pydantic import AnyHttpUrl

    from core.oauth import AceDataCloudOAuthProvider
    from core.telemetry import instrument_oauth_provider

    oauth_provider = AceDataCloudOAuthProvider()
    mcp_kwargs["auth_server_provider"] = instrument_oauth_provider(oauth_provider)
    mcp_kwargs["auth"] = AuthSettings(
        issuer_url=AnyHttpUrl(settings.server_url),
        resource_server_url=AnyHttpUrl(settings.server_url),
        client_registration_options=ClientRegistrationOptions(
            enabled=True,
            valid_scopes=["mcp:access"],
            default_scopes=["mcp:access"],
        ),
        revocation_options=RevocationOptions(enabled=True),
        required_scopes=["mcp:access"],
    )
    logger.info(f"OAuth enabled: issuer_url={settings.server_url}")


class PlatformMCP(TelemetryFastMCP):
    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        """Accept older clients' saved tool calls on the same validated handlers."""
        return await super().call_tool(LEGACY_TOOL_NAMES.get(name, name), arguments)


# Initialize FastMCP server. Bind to all interfaces so the optional HTTP
# transport works inside a container.
mcp = PlatformMCP(
    settings.server_name,
    icons=[
        Icon(
            src="https://raw.githubusercontent.com/AceDataCloud/AceDataCloudMCP/434627d4877a05b52f562c5de175afba3ab40480/vscode/icon.png",
            mimeType="image/png",
        )
    ],
    **mcp_kwargs,
)

logger.info(f"Initialized MCP server: {settings.server_name}")
