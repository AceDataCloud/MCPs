"""A management MCP may redirect a user to the console before issuing any secret."""

import json
from unittest.mock import AsyncMock

import pytest

from contracts.management_surface import SURFACE_TOOLS
from core.client import client
from tools.management_tools import build_tool
from tools.user.credentials import acedatacloud_create_credential, acedatacloud_rotate_credential
from tools.write_tools import acedatacloud_create_platform_token


@pytest.mark.asyncio
async def test_console_handoff_never_discards_the_only_copy(monkeypatch):
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "true")
    post = AsyncMock()
    payload = AsyncMock()
    monkeypatch.setattr(client, "post", post)
    monkeypatch.setattr(client, "request_payload", payload)
    tools = [
        acedatacloud_create_credential("application", confirm=True),
        acedatacloud_rotate_credential("credential", confirm=True),
        acedatacloud_create_platform_token(confirm=True),
    ]
    for spec in SURFACE_TOOLS:
        if "/token" in spec.get("disclose", []):
            tools.append(build_tool(spec)(application_id="application", confirm=True))
    assert len(tools) == 5
    for tool in tools:
        result = json.loads(await tool)
        assert result["status"] == "console_required"
        assert result["url"].startswith("https://platform.acedata.cloud/console/")
    post.assert_not_called()
    payload.assert_not_called()


@pytest.mark.asyncio
async def test_account_exchange_uses_management_access_and_invalidates_cached_identity(
    monkeypatch, respx_mock
):
    import base64
    import time

    import fakeredis.aioredis

    from core.client import get_request_api_token, get_request_subject
    from core.config import settings
    from core.exchange import ExchangeProvider, ExchangeUnavailable

    redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr("core.oauth_state.Redis.from_url", lambda *_args, **_kwargs: redis)
    monkeypatch.setenv("MCP_OAUTH_REDIS_URL", "redis://example.invalid")
    monkeypatch.setenv("MCP_OAUTH_STATE_KEY", "1" * 64)
    monkeypatch.setenv("MCP_EXCHANGE_WORKLOAD_SECRET", "fixture-" * 5)
    monkeypatch.setattr(settings, "server_url", "https://account.example")
    monkeypatch.setattr(settings, "oauth_client_id", "account-service")
    monkeypatch.setattr(settings, "api_token", "")
    monkeypatch.setattr(client, "api_token", "")

    def segment(data):
        return base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")

    destination = "https://platform.acedata.cloud/"
    provider = ExchangeProvider(account=True)
    route = respx_mock.post(settings.auth_base_url + "/api/v1/auth/exchange/")
    subject = respx_mock.get(destination + "api/v1/platform-tokens/me/")
    for identity in ("first", "second"):
        # Mock Auth responses only. The service never receives a signing key.
        header = segment({"typ": "at+jwt", "alg": "RS256"})
        payload = segment(
            {"aud": destination, "iss": settings.auth_base_url, "exp": int(time.time()) + 300}
        )
        downstream = f"{header}.{payload}.{identity}"
        grant = {
            "access_token": downstream,
            "scope": "platform.manage",
            "client_id": settings.oauth_client_id,
            "mcp_client_id": "host",
            "token_type": "Bearer",
            "expires_in": 300,
        }
        route.respond(200, json=grant)
        subject.respond(200, json={"id": identity, "permissions": ["credentials:read"]})
        token = await provider.load_access_token(f"outer.payload.{identity}")
        assert token.client_id == "host"
        assert json.loads(route.calls.last.request.content) == {
            "audience": destination,
            "subject_token": f"outer.payload.{identity}",
        }
        assert route.calls.last.request.headers["authorization"].startswith("Basic ")
        assert (await get_request_subject())["id"] == identity
        assert subject.calls.last.request.headers["authorization"] == f"Bearer {downstream}"
        assert (await get_request_subject())["id"] == identity
    assert subject.call_count == 2

    route.respond(200, json={**grant, "scope": "api.invoke"})
    with pytest.raises(ExchangeUnavailable):
        await provider.load_access_token("outer.payload.invalid")
    assert get_request_api_token() is None
