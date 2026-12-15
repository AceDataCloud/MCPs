"""Exercise the Claude profile via the HTTP service entry point."""

import sys

import uvicorn
from mcp.server.auth.settings import AuthSettings
from pydantic import AnyHttpUrl
from starlette.testclient import TestClient

import main
from core import server
from core.oauth import AceDataCloudOAuthProvider


def test_scoped_connector_uses_service_oauth(monkeypatch):
    issuer = "https://testserver"
    auth = AuthSettings(
        issuer_url=AnyHttpUrl(issuer),
        resource_server_url=AnyHttpUrl(issuer),
        required_scopes=["mcp:access"],
    )
    provider = AceDataCloudOAuthProvider()
    monkeypatch.setattr(server, "oauth_provider", provider)
    monkeypatch.setattr(
        server, "mcp_kwargs", {"host": "0.0.0.0", "auth": auth, "auth_server_provider": provider}
    )
    monkeypatch.setattr(sys, "argv", ["service", "--transport", "http"])
    captured = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **_kwargs: captured.append(app))
    main.main()
    with TestClient(captured[0], base_url=issuer) as http:
        endpoint = "/video/mcp"
        headers = {
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2025-03-26",
        }
        listing = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
        challenge = http.post(endpoint, json=listing, headers=headers)
        assert challenge.status_code == 401
        assert (
            'resource_metadata="https://testserver/.well-known/oauth-protected-resource"'
            in challenge.headers["WWW-Authenticate"]
        )
        headers["Authorization"] = "Bearer fixture-key"
        tools = http.post(endpoint, json=listing, headers=headers).json()["result"]["tools"]
        assert all(t["annotations"]["title"] for t in tools)
        assert {t["name"] for t in tools} == {
            "grok_get_prompt_guide",
            "grok_get_task",
            "grok_get_tasks_batch",
            "grok_image_to_video",
            "grok_text_to_video",
            "grok_video_list_models",
        }
        call = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "grok_video_list_models", "arguments": {}},
        }
        assert not http.post(endpoint, json=call, headers=headers).json()["result"]["isError"]
        full = http.post("/mcp", json=listing, headers=headers).json()["result"]["tools"]
        assert "grok_chat_completions" in {t["name"] for t in full}
