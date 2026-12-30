"""Run one package in an isolated process against a local ASGI transport."""

import asyncio
import base64
import json
import os
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import fakeredis.aioredis
import httpx
import main
from core import server
from mcp.server.auth.provider import (
    AuthorizationCode,
    AuthorizationParams,
    OAuthClientInformationFull,
)
from pydantic import AnyUrl

origin = os.environ["MCP_SERVER_URL"]
provider = server.exchange_provider
assert provider is not None and provider.issue_enabled
provider._state._redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
sys.argv = ["mcp", "--transport", "http"]
with patch("uvicorn.run") as run:
    main.main()
app = run.call_args.args[0]
assert run.call_args.kwargs["access_log"] is False
assert server.mcp.settings.auth.validate_token_resource is True
assert str(server.mcp.settings.auth.resource_server_url) == origin + "/mcp"


async def check():
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url=origin
    ) as http:
        for path in ["/health", "/.well-known/mcp/server-card.json"]:
            assert (await http.get(path)).status_code == 200
        assert (await http.get("/oauth/callback")).status_code == 400
        for path, resource in [("/sse", "/"), ("/mcp", "/mcp")]:
            challenge = await http.get(path)
            assert challenge.status_code == 401
            url = (
                challenge.headers["www-authenticate"]
                .split('resource_metadata="')[1]
                .split('"')[0]
            )
            assert (await http.get(url)).json()["resource"] == origin + resource
        jwt = {"Authorization": "Bearer malformed.jwt.value"}
        assert (await http.get("/sse", headers=jwt)).status_code == 401
        assert (await http.post("/messages/", headers=jwt)).status_code == 401
        assert (await http.get("/mcp", headers=jwt)).status_code == 401
        key = {"Authorization": "Bearer test-legacy-key"}
        # Authentication succeeds, then the SDK cannot find the referenced SSE session.
        missing = "/messages/?session_id=" + "0" * 32
        assert (await http.post(missing, headers=key, json={})).status_code == 404
        assert (await http.post(missing, json={})).status_code == 401
        wrong = {"resource": "https://wrong.example/mcp"}
        assert (await http.get("/authorize", params=wrong)).status_code == 400
        assert (await http.post("/token", data=wrong)).status_code == 400

        package = os.environ["PACKAGE"]
        path = {"openai": "/gpt-image", "grok": "/video"}.get(package)
        if path:
            await check_profile(http, path)
        callback = {
            "midjourney": "_exchange_code_for_jwt",
            "happyhorse": "_exchange_code",
        }.get(package)
        if callback:
            await check_callback(http, callback)


async def check_profile(http, path):
    from core.client import get_request_api_token
    from core.profile_oauth import ProfileProvider

    endpoint = path + "/mcp"
    headers = {
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2025-03-26",
    }
    listing = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    challenge = await http.post(endpoint, json=listing, headers=headers)
    assert challenge.status_code == 401
    assert (
        'resource_metadata="' + origin + '/.well-known/oauth-protected-resource"'
        in challenge.headers["www-authenticate"]
    )
    expiry = int(time.time()) + 100
    payload = (
        base64.urlsafe_b64encode(json.dumps({"exp": expiry}).encode())
        .rstrip(b"=")
        .decode()
    )
    jwt = "header." + payload + ".signature"
    key = {**headers, "Authorization": "Bearer fixture-key"}
    bearer = {**headers, "Authorization": "Bearer " + jwt}
    async with app.router.lifespan_context(app):
        with patch.object(
            provider, "_api_token", return_value=("api-fixture", "host", expiry)
        ) as exchange:
            result = await http.post(endpoint, json=listing, headers=key)
            assert result.status_code == 200
            names = {tool["name"] for tool in result.json()["result"]["tools"]}
            assert (
                "grok_video_list_models"
                if path == "/video"
                else "gpt_image_list_models"
            ) in names
            assert (
                await http.post(endpoint, json=listing, headers=bearer)
            ).status_code == 401
            exchange.assert_not_awaited()
            assert (
                await http.post("/mcp", json=listing, headers=bearer)
            ).status_code == 200
            exchange.assert_awaited_once()
            assert get_request_api_token() is None
            await provider._state.revoke("fixture-key")
            assert (
                await http.post(endpoint, json=listing, headers=key)
            ).status_code == 401

    profile = ProfileProvider(provider, path)
    code = AuthorizationCode(
        code="one-use",
        client_id="owner",
        scopes=["mcp:access"],
        expires_at=expiry,
        code_challenge="challenge",
        redirect_uri=AnyUrl("https://client.example/"),
        redirect_uri_provided_explicitly=True,
        resource=provider.resource,
    )
    await provider._state.put_code(code, "jwt:" + json.dumps([jwt, expiry]))
    client = SimpleNamespace(client_id="owner")
    assert await profile.load_authorization_code(client, code.code) is None
    assert await provider.load_authorization_code(client, code.code) == code


async def check_callback(http, callback):
    redirect = AnyUrl("https://client.example/callback")
    client = OAuthClientInformationFull(client_id="legacy", redirect_uris=[redirect])
    params = AuthorizationParams(
        state="original",
        scopes=["mcp:access"],
        code_challenge="challenge",
        redirect_uri=redirect,
        redirect_uri_provided_explicitly=True,
        resource=provider.resource,
    )
    url = await provider.authorize(client, params)
    state = parse_qs(urlsplit(url).query)["state"][0]
    with (
        patch.object(provider, callback, return_value="upstream") as exchange,
        patch.object(
            provider, "_get_user_credential", return_value="issued-key"
        ) as provision,
    ):
        query = {"code": "auth-code", "state": state}
        response = await http.get("/oauth/callback", params=query)
        assert response.status_code == 302
        assert (await http.get("/oauth/callback", params=query)).status_code == 400
        exchange.assert_awaited_once()
        provision.assert_awaited_once_with("upstream", "legacy", provider.resource)
    result = parse_qs(urlsplit(response.headers["location"]).query)
    assert result["state"] == ["original"]
    code = await provider.load_authorization_code(client, result["code"][0])
    token = await provider.exchange_authorization_code(client, code)
    assert token.access_token == "issued-key"
    assert await provider.load_authorization_code(client, code.code) is None


if __name__ == "__main__":
    asyncio.run(check())
