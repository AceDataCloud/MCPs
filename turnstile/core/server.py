"""MCP Server initialization."""

import logging

from mcp.types import Icon

from core.config import settings
from core.telemetry import TelemetryFastMCP

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)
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

mcp = TelemetryFastMCP(
    settings.server_name,
    icons=[
        Icon(
            src="https://cdn.acedata.cloud/uploads/dc28743e-cf54-4d60-8e02-8be019b0a235",
            mimeType="image/svg+xml",
        )
    ],
    **mcp_kwargs,
)
logger.info(f"Initialized MCP server: {settings.server_name}")
