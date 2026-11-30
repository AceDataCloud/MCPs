"""Server Card metadata must reflect the configured HTTP server."""

import sys
from unittest.mock import patch

import httpx
import pytest

from core import server
from core.oauth import AceDataCloudOAuthProvider
from main import main


@pytest.mark.parametrize(
    ("oauth_enabled", "expected_schemes"),
    [(False, ["bearer"]), (True, ["bearer", "oauth2"])],
)
async def test_http_server_card_matches_configured_auth_and_tools(
    monkeypatch, oauth_enabled, expected_schemes
):
    monkeypatch.delenv("MCP_OAUTH_REDIS_URL", raising=False)
    provider = AceDataCloudOAuthProvider() if oauth_enabled else None
    monkeypatch.setattr(server, "oauth_provider", provider)
    monkeypatch.setattr(sys, "argv", ["mcp", "--transport", "http"])

    with patch("uvicorn.run") as run:
        main()

    transport = httpx.ASGITransport(app=run.call_args.args[0])
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/.well-known/mcp/server-card.json")

    assert response.status_code == 200
    card = response.json()
    assert card["authentication"] == {"required": True, "schemes": expected_schemes}
    assert [tool["name"] for tool in card["tools"]] == [
        "aichat_create_conversation",
        "aichat_create_conversation_v2",
        "aichat_list_models",
        "aichat_get_usage_guide",
    ]
