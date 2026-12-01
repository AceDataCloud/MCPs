"""Configuration management for the local Localization MCP server."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")


@dataclass
class Settings:
    """Application settings loaded from the local environment."""

    api_base_url: str = field(
        default_factory=lambda: os.getenv("ACEDATACLOUD_API_BASE_URL", "https://api.acedata.cloud")
    )
    api_token: str = field(default_factory=lambda: os.getenv("ACEDATACLOUD_API_TOKEN", ""))
    request_timeout: float = field(
        default_factory=lambda: float(os.getenv("LOCALIZATION_REQUEST_TIMEOUT", "120"))
    )
    server_name: str = field(default_factory=lambda: os.getenv("MCP_SERVER_NAME", "localization"))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))

    @property
    def is_configured(self) -> bool:
        return bool(self.api_token.strip())


settings = Settings()
