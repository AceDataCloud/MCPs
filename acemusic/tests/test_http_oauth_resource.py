"""Check the challenge and discovery metadata on the actual mounted transports."""

import sys
from unittest.mock import patch
from urllib.parse import urlsplit

import httpx
from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from pydantic import AnyHttpUrl

import main as entry
from core import server
from core.oauth import AceDataCloudOAuthProvider


async def test_http_and_legacy_sse_advertise_their_own_oauth_resources(monkeypatch):
    monkeypatch.delenv("MCP_OAUTH_REDIS_URL", raising=False)
    origin = "https://testserver"
    provider = AceDataCloudOAuthProvider()
    app = FastMCP(
        "ACE Music",
        auth_server_provider=provider,
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(origin),
            resource_server_url=AnyHttpUrl(origin),
            required_scopes=["mcp:access"],
        ),
    )
    monkeypatch.setattr(entry, "mcp", app)
    monkeypatch.setattr(server, "oauth_provider", provider)
    monkeypatch.setattr(sys, "argv", ["mcp", "--transport", "http"])
    with patch("uvicorn.run") as run:
        entry.main()
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=run.call_args.args[0]), base_url=origin
    ) as http:
        for endpoint, resource in (("/mcp", "/mcp"), ("/sse", "/")):
            response = await http.get(endpoint)
            assert response.status_code == 401
            metadata_url = (
                response.headers["www-authenticate"].split('resource_metadata="')[1].split('"')[0]
            )
            assert urlsplit(metadata_url).netloc == "testserver"
            metadata = await http.get(metadata_url)
            assert metadata.status_code == 200
            assert metadata.json()["resource"] == origin + resource
            assert metadata.json()["authorization_servers"] == [origin + "/"]
