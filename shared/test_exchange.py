"""Hosted MCP exchange boundary. All network calls target local ASGI or mock transports."""

import asyncio
import base64
import hashlib
import json
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import fakeredis
import fakeredis.aioredis
import httpx
import pytest
from mcp.server.auth.provider import (
    AuthorizationParams,
    AuthorizeError,
    OAuthClientInformationFull,
    TokenError,
)
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions, RevocationOptions
from mcp.server.fastmcp import FastMCP
from pydantic import AnyHttpUrl, AnyUrl
from starlette.requests import Request

from core.client import get_request_api_token
from shared import exchange

WORKLOAD = "test-only-" * 4
ORIGIN = "https://mcp.example.com"
RESOURCE = ORIGIN + "/mcp"
GRANT = "https://platform.acedata.cloud/api/v1/credentials/mcp-grants/"
TOKEN = "https://exchange.example.com/internal/oauth2/token"
SUBJECT = "ace-mcp-v1.test"
REDIRECT = "https://host.example.com/callback"
VERIFIER = "a" * 64
CHALLENGE = (
    base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).decode().rstrip("=")
)


@pytest.fixture
def factory(monkeypatch):
    server = fakeredis.FakeServer()
    monkeypatch.setenv("MCP_EXCHANGE_WORKLOAD_SECRET", WORKLOAD)
    monkeypatch.setenv("MCP_EXCHANGE_INTERNAL_ORIGIN", "https://exchange.example.com")
    monkeypatch.setenv("MCP_OAUTH_REDIS_URL", "redis://example.com")
    monkeypatch.setenv("MCP_OAUTH_STATE_KEY", "1" * 64)
    monkeypatch.setattr(
        "core.oauth_state.Redis.from_url",
        lambda *_args, **_kwargs: fakeredis.aioredis.FakeRedis(
            server=server, decode_responses=True
        ),
    )

    def configure(account=False, **options):
        config = {
            "server_url": ORIGIN,
            "oauth_client_id": "service",
            "auth_base_url": "https://auth.example.com",
            "api_token": "",
            "api_base_url": "https://platform.acedata.cloud"
            if account
            else "https://api.acedata.cloud",
        }
        monkeypatch.setattr(exchange, "settings", SimpleNamespace(**{**config, **options}))
        return exchange.ExchangeProvider(account=account)

    return configure


def client_info():
    return OAuthClientInformationFull(
        client_id="host",
        scope="mcp:access",
        redirect_uris=[AnyUrl(REDIRECT)],
        token_endpoint_auth_method="none",
        grant_types=["authorization_code"],
        response_types=["code"],
    )


def authorize_params():
    return AuthorizationParams(
        state="client-state",
        scopes=["mcp:access"],
        redirect_uri=AnyUrl(REDIRECT),
        redirect_uri_provided_explicitly=True,
        code_challenge=CHALLENGE,
        resource=RESOURCE,
    )


def callback(state):
    return Request({"type": "http", "query_string": f"state={state}&code=auth-code".encode()})


def mock_grant(respx_mock):
    respx_mock.post("https://auth.example.com/oauth2/token").respond(
        200, json={"access_token": "login-fixture"}
    )
    return respx_mock.post(GRANT).respond(
        201, json={"access_token": SUBJECT, "expires_in": 3600, "token_type": "Bearer"}
    )


def session(account=False):
    return {
        "access_token": "ace-management-v1.demo" if account else "ace-session-v1.demo",
        "expires_in": 300,
        "scope": "platform.manage" if account else "api.invoke",
        "client_id": "host",
        "token_type": "Bearer",
        "issued_token_type": exchange.ACCESS_TOKEN,
    }


def test_legacy_by_default_and_incomplete_exchange_config_rejected(factory, monkeypatch):
    monkeypatch.delenv("MCP_TOKEN_EXCHANGE_ENABLED", raising=False)
    assert not exchange.exchange_enabled()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "false")
    assert not exchange.exchange_enabled()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "true")
    assert exchange.exchange_enabled()
    with pytest.raises(ValueError, match="ambient"):
        factory(api_token="ambient")
    with pytest.raises(ValueError, match="origin"):
        factory(server_url="http://invalid.example")
    with pytest.raises(ValueError, match="audience"):
        factory(api_base_url="https://other.example")
    monkeypatch.delenv("MCP_EXCHANGE_WORKLOAD_SECRET")
    with pytest.raises(ValueError, match="workload"):
        factory()


@pytest.mark.asyncio
@pytest.mark.parametrize("account", [False, True])
async def test_cross_replica_pkce_grant_exchange_revocation(factory, account, respx_mock):
    first, second = factory(account), factory(account)
    info = client_info()
    await first.register_client(info)
    assert await second.get_client("host") == info
    query = parse_qs(urlsplit(await first.authorize(info, authorize_params())).query)
    assert query["scope"] == ["account" if account else "api.invoke"]
    assert query["code_challenge_method"] == ["S256"]
    state = query["state"][0]
    grants = mock_grant(respx_mock)
    response = await second.handle_callback(callback(state))
    assert response.status_code == 302
    assert response.headers["cache-control"] == "no-store"
    assert SUBJECT not in response.headers["location"]
    assert (await second.handle_callback(callback(state))).status_code == 400
    grant_request = grants.calls.last.request
    assert json.loads(grant_request.content) == {
        "resource": RESOURCE,
        "client_id": "host",
        "scope": "mcp:access",
    }
    assert grant_request.headers["authorization"] == "Bearer login-fixture"
    assert grant_request.headers["x-ace-workload"] == WORKLOAD
    code = parse_qs(urlsplit(response.headers["location"]).query)["code"][0]
    raw = await second._state._redis.get(second._state._key("code", code))
    assert SUBJECT not in raw
    loaded = await first.load_authorization_code(info, code)
    assert loaded.code_challenge == CHALLENGE
    assert (
        await first.load_authorization_code(info.model_copy(update={"client_id": "other"}), code)
        is None
    )
    outer = await first.exchange_authorization_code(info, loaded)
    assert outer.access_token == SUBJECT and 0 < outer.expires_in <= 3600
    with pytest.raises(TokenError):
        await second.exchange_authorization_code(info, loaded)
    assert await first.load_refresh_token(info, "unused") is None
    route = respx_mock.post(TOKEN).respond(200, json=session(account))
    identity = await second.load_access_token(SUBJECT)
    assert identity.client_id == "host" and identity.resource == RESOURCE
    assert identity.token == SUBJECT
    assert get_request_api_token() == session(account)["access_token"]
    form = parse_qs(route.calls.last.request.content.decode())
    assert form == {
        "subject_token": [SUBJECT],
        "subject_token_type": [exchange.ACCESS_TOKEN],
        "requested_token_type": [exchange.ACCESS_TOKEN],
        "grant_type": [exchange.EXCHANGE_GRANT],
        "subject_resource": [RESOURCE],
        "resource": [second.target],
        "scope": [second.scope],
    }
    assert "authorization" not in route.calls.last.request.headers
    assert route.calls.last.request.headers["x-ace-workload"] == WORKLOAD
    revoke = respx_mock.post("https://exchange.example.com/internal/oauth2/revoke").respond(204)
    await second.revoke_token(identity)
    assert parse_qs(revoke.calls.last.request.content.decode()) == {"token": [SUBJECT]}
    route.respond(400, json={"error": "invalid_grant"})
    assert await first.load_access_token(SUBJECT) is None
    assert get_request_api_token() is None


@pytest.mark.asyncio
async def test_scope_and_resource_are_fixed(factory, respx_mock):
    provider = factory()
    for change in (
        {"resource": "https://wrong.example/mcp"},
        {"resource": None},
        {"scopes": ["account"]},
        {"redirect_uri": AnyUrl("https://wrong.example/callback")},
    ):
        with pytest.raises(AuthorizeError):
            await provider.authorize(client_info(), authorize_params().model_copy(update=change))
    for raw in ("legacy-key", "ace-session-v1.test", "platform-example"):
        assert await provider.load_access_token(raw) is None
    assert len(respx_mock.calls) == 0
    route = respx_mock.post(TOKEN)
    for change in (
        {"access_token": SUBJECT},
        {"scope": "platform.manage"},
        {"expires_in": 301},
        {"expires_in": 0},
        {"token_type": "unknown"},
        {"client_id": None},
        {"issued_token_type": "other"},
    ):
        route.respond(200, json={**session(), **change})
        with pytest.raises(exchange.ExchangeUnavailable):
            await provider.load_access_token(SUBJECT)
        assert get_request_api_token() is None


@pytest.mark.asyncio
async def test_concurrent_calls_isolated_without_process_cache(factory, respx_mock):
    provider = factory()

    async def reply(request):
        subject = parse_qs(request.content.decode())["subject_token"][0]
        return httpx.Response(
            200, json={**session(), "access_token": "ace-session-v1." + subject[-1]}
        )

    route = respx_mock.post(TOKEN).mock(side_effect=reply)

    async def call(label):
        await provider.load_access_token(SUBJECT + label)
        await asyncio.sleep(0)
        return get_request_api_token()

    assert await asyncio.gather(call("a"), call("b"), call("a")) == [
        "ace-session-v1.a",
        "ace-session-v1.b",
        "ace-session-v1.a",
    ]
    assert route.call_count == 3 and get_request_api_token() is None


@pytest.mark.asyncio
async def test_http_transport_checks_resource_pkce_and_request_cleanup(factory, respx_mock):
    provider = factory()
    await provider.register_client(client_info())
    mcp = FastMCP(
        "exchange",
        host="0.0.0.0",
        auth_server_provider=provider,
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(ORIGIN),
            resource_server_url=AnyHttpUrl(RESOURCE),
            validate_token_resource=True,
            client_registration_options=ClientRegistrationOptions(enabled=True),
            revocation_options=RevocationOptions(enabled=True),
            required_scopes=["mcp:access"],
        ),
    )
    seen = []

    @mcp.tool()
    def probe() -> str:
        seen.append(get_request_api_token())
        return "ok"

    app = exchange.exchange_app(mcp, provider)
    mock_grant(respx_mock)
    respx_mock.route(host="mcp.example.com").pass_through()
    async with (
        app.router.lifespan_context(app),
        httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=ORIGIN) as http,
    ):
        assert (await http.get("/health")).status_code == 200
        metadata = (await http.get("/.well-known/oauth-authorization-server")).json()
        assert metadata["grant_types_supported"] == ["authorization_code"]
        assert metadata["issuer"] == ORIGIN + "/"
        resource_info = (await http.get("/.well-known/oauth-protected-resource/mcp")).json()
        assert resource_info["resource"] == RESOURCE
        assert resource_info["authorization_servers"] == [metadata["issuer"]]
        assert (await http.post("/mcp")).status_code == 401
        result = await http.get(
            "/authorize",
            params={
                "client_id": "host",
                "response_type": "code",
                "redirect_uri": REDIRECT,
                "scope": "mcp:access",
                "code_challenge": CHALLENGE,
                "code_challenge_method": "S256",
                "resource": RESOURCE,
            },
        )
        assert "state=" in result.headers["location"], result.headers["location"]
        state = parse_qs(urlsplit(result.headers["location"]).query)["state"][0]
        returned = await http.get("/oauth/callback", params={"state": state, "code": "ok"})
        code = parse_qs(urlsplit(returned.headers["location"]).query)["code"][0]
        body = {
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": VERIFIER,
            "resource": RESOURCE,
            "client_id": "host",
            "redirect_uri": REDIRECT,
        }
        assert (await http.post("/token", data={**body, "resource": ORIGIN})).status_code == 400
        assert (
            await http.post("/token", data={**body, "code_verifier": "other"})
        ).status_code == 400
        assert (await http.post("/token", data=body)).json()["access_token"] == SUBJECT
        route = respx_mock.post(TOKEN).respond(200, json=session())
        headers = {
            "Authorization": "Bearer " + SUBJECT,
            "Accept": "application/json, text/event-stream",
        }
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": "probe", "arguments": {}},
        }
        response = await http.post("/mcp", headers=headers, json=request)
        assert response.status_code == 200
        assert seen == ["ace-session-v1.demo"]
        assert get_request_api_token() is None
        route.respond(401)
        assert (await http.post("/mcp", headers=headers, json=request)).status_code == 401
        route.respond(500, text="hidden details")
        error = await http.post("/mcp", headers=headers, json=request)
        assert error.status_code == 503
        assert "hidden details" not in error.text
        assert get_request_api_token() is None
