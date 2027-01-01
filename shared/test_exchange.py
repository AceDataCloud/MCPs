"""Hosted MCP exchange boundary. All network calls target local ASGI or mock transports."""

import asyncio
import base64
import hashlib
import json
import time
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
from starlette.responses import JSONResponse

from core.client import get_request_api_token
from shared import exchange

WORKLOAD = "test-only-" * 4
BASIC = "Basic " + base64.b64encode(("service:" + WORKLOAD).encode()).decode()
PLATFORM = "https://platform.example.com"
APPS = PLATFORM + "/api/v1/applications/"
CREDENTIALS = PLATFORM + "/api/v1/credentials/hosted-mcp/"
CREDENTIAL = "30c5f9db-b93e-44d7-a68e-8780894b50ee"
DETAIL = PLATFORM + "/api/v1/credentials/" + CREDENTIAL + "/"
ORIGIN = "https://mcp.example.com"
RESOURCE = ORIGIN + "/mcp"
AUTH = "https://auth.example.com"
TOKEN = AUTH + "/api/v1/auth/exchange/"
NOW = int(time.time())


def token_fixture(issuer, audience, ttl, *, typ="at+jwt", alg="RS256", suffix="fixture"):
    # Auth is the sole signing and verification service. These mock HTTP
    # responses exercise only the MCP wire contract, not JWT verification.
    def part(obj):
        return base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")

    return ".".join(
        [
            part({"typ": typ, "alg": alg}),
            part({"aud": audience, "iss": issuer, "exp": NOW + ttl}),
            suffix,
        ]
    )


SUBJECT = token_fixture(ORIGIN + "/", RESOURCE, 3600)
REDIRECT = "https://host.example.com/callback"
VERIFIER = "a" * 64
CHALLENGE = (
    base64.urlsafe_b64encode(hashlib.sha256(VERIFIER.encode()).digest()).decode().rstrip("=")
)


@pytest.fixture
def factory(monkeypatch):
    server = fakeredis.FakeServer()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "true")
    monkeypatch.setenv("MCP_EXCHANGE_WORKLOAD_SECRET", WORKLOAD)
    monkeypatch.setenv("MCP_OAUTH_REDIS_URL", "redis://example.com")
    monkeypatch.setenv("MCP_OAUTH_STATE_KEY", "1" * 64)
    monkeypatch.setattr(
        "core.oauth_state.Redis.from_url",
        lambda *_args, **_kwargs: fakeredis.aioredis.FakeRedis(
            server=server, decode_responses=True
        ),
    )

    def configure(**options):
        config = {
            "server_url": ORIGIN,
            "server_name": "suno",
            "platform_base_url": PLATFORM,
            "oauth_client_id": "service",
            "auth_base_url": "https://auth.example.com",
            "api_token": "",
            "api_base_url": "https://api.acedata.cloud",
        }
        monkeypatch.setattr(exchange, "settings", SimpleNamespace(**{**config, **options}))
        monkeypatch.setattr("core.oauth.settings", exchange.settings)
        return exchange.ExchangeProvider()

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


def mock_grant(respx_mock, *, bootstrap=False, **changes):
    respx_mock.get(APPS).respond(200, json={"items": [] if bootstrap else [{"id": "existing"}]})
    if bootstrap:
        respx_mock.post(APPS).respond(201, json={"id": "created"})
    respx_mock.post(CREDENTIALS).respond(
        201, json={"id": CREDENTIAL, "token": "never-forward-this"}
    )
    respx_mock.post("https://auth.example.com/oauth2/token").respond(
        200, json={"access_token": "login-fixture"}
    )
    respx_mock.get(DETAIL).respond(200, json={"id": CREDENTIAL, "token_once": True, "token": None})
    return respx_mock.post(TOKEN).respond(
        200,
        json={
            "access_token": SUBJECT,
            "expires_in": 3600,
            "token_type": "Bearer",
            "client_id": "host",
            "scope": "mcp:access",
            **changes,
        },
    )


def session(suffix="fixture"):
    return {
        "access_token": token_fixture(
            AUTH,
            "https://api.acedata.cloud/",
            3600,
            suffix=suffix,
        ),
        "expires_in": 3600,
        "scope": "api.invoke",
        "client_id": "service",
        "mcp_client_id": "host",
        "token_type": "Bearer",
    }


def test_legacy_by_default_and_incomplete_exchange_config_rejected(factory, monkeypatch):
    monkeypatch.delenv("MCP_TOKEN_EXCHANGE_ENABLED", raising=False)
    assert exchange.exchange_enabled() and not factory().issue_enabled
    monkeypatch.delenv("MCP_EXCHANGE_WORKLOAD_SECRET")
    assert not exchange.exchange_enabled()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "false")
    assert not exchange.exchange_enabled()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "true")
    assert exchange.exchange_enabled()
    monkeypatch.setenv("MCP_EXCHANGE_WORKLOAD_SECRET", WORKLOAD)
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
@pytest.mark.parametrize("bootstrap", [False, True])
async def test_cross_replica_pkce_grant_exchange_revocation(factory, bootstrap, respx_mock):
    first, second = factory(), factory()
    info = client_info()
    await first.register_client(info)
    assert await second.get_client("host") == info
    query = parse_qs(urlsplit(await first.authorize(info, authorize_params())).query)
    assert query["scope"] == [
        "profile:read applications:read applications:write credentials:read credentials:write"
    ]
    assert query["code_challenge_method"] == ["S256"]
    state = query["state"][0]
    grants = mock_grant(respx_mock, bootstrap=bootstrap)
    response = await second.handle_callback(callback(state))
    assert response.status_code == 302
    assert response.headers["cache-control"] == "no-store"
    assert SUBJECT not in response.headers["location"]
    assert (await second.handle_callback(callback(state))).status_code == 400
    grant_request = grants.calls.last.request
    expected = {"audience": RESOURCE, "client_id": "host", "subject_token": "login-fixture"}
    expected["credential_id"] = CREDENTIAL
    lookup = respx_mock.calls[1].request
    assert lookup.url.params["scope"] == "Global" and lookup.url.params["type"] == "Usage"
    if bootstrap:
        assert json.loads(respx_mock.calls[2].request.content) == {
            "scope": "Global",
            "type": "Usage",
        }
    detail = respx_mock.calls[-2].request
    assert detail.method == "GET" and str(detail.url) == DETAIL
    assert detail.headers["authorization"] == "Bearer login-fixture"
    binding = respx_mock.calls[-3].request
    assert str(binding.url) == CREDENTIALS
    assert binding.headers["authorization"] == "Bearer login-fixture"
    assert json.loads(binding.content) == {}
    assert json.loads(grant_request.content) == expected
    assert grant_request.headers["authorization"] == BASIC
    code = parse_qs(urlsplit(response.headers["location"]).query)["code"][0]
    raw = await second._state._redis.get(second._state._key("code", code))
    assert SUBJECT not in raw
    assert "never-forward-this" not in (await second._state.get_code(code))[1]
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
    route = respx_mock.post(TOKEN).respond(200, json=session())
    identity = await second.load_access_token(SUBJECT)
    assert identity.client_id == "host" and identity.resource == RESOURCE
    assert identity.token == SUBJECT
    assert get_request_api_token() == session()["access_token"]
    assert json.loads(route.calls.last.request.content) == {
        "audience": second.target,
        "subject_token": SUBJECT,
    }
    assert route.calls.last.request.headers["authorization"] == BASIC
    revoke = respx_mock.post(AUTH + "/oauth2/revoke").respond(200)
    await second.revoke_token(identity)
    assert parse_qs(revoke.calls.last.request.content.decode()) == {"token": [SUBJECT]}
    assert revoke.calls.last.request.headers["authorization"] == BASIC
    before = route.call_count
    assert await first.load_access_token(SUBJECT) is None
    assert route.call_count == before
    assert get_request_api_token() is None


@pytest.mark.asyncio
async def test_scope_and_resource_are_fixed(factory, respx_mock):
    provider = factory()
    for change in (
        {"resource": "https://wrong.example/mcp"},
        {"resource": "https://wrong.example/"},
        {"scopes": ["account"]},
        {"redirect_uri": AnyUrl("https://wrong.example/callback")},
    ):
        with pytest.raises(AuthorizeError):
            await provider.authorize(client_info(), authorize_params().model_copy(update=change))
    for raw in ("", "wrong.syntax", "not.a.jwt"):
        assert await provider.load_access_token(raw) is None
    assert len(respx_mock.calls) == 0
    route = respx_mock.post(TOKEN).respond(401)
    assert await provider.load_access_token(SUBJECT) is None
    assert route.call_count == 1
    assert get_request_api_token() is None
    for change in (
        {"access_token": SUBJECT},
        {"scope": "platform.manage"},
        {"expires_in": 3601},
        {"expires_in": 0},
        {"token_type": "unknown"},
        {"client_id": None},
        {"client_id": "different-workload"},
        {"mcp_client_id": None},
        {"access_token": token_fixture(AUTH, provider.target, -1)},
        {"access_token": token_fixture(AUTH, provider.target, 60, typ="JWT")},
        {"access_token": token_fixture("https://other.example", provider.target, 60)},
        {"access_token": token_fixture(AUTH, "https://platform.acedata.cloud/", 60)},
        {"access_token": "x.y.z"},
    ):
        route.respond(200, json={**session(), **change})
        with pytest.raises(exchange.ExchangeUnavailable):
            await provider.load_access_token(SUBJECT)
        assert get_request_api_token() is None


@pytest.mark.asyncio
async def test_missing_authorize_resource_is_bound_to_canonical_endpoint(factory, respx_mock):
    provider = factory()
    params = authorize_params().model_copy(update={"resource": None})
    url = await provider.authorize(client_info(), params)
    state = parse_qs(urlsplit(url).query)["state"][0]
    grant = mock_grant(respx_mock)

    response = await provider.handle_callback(callback(state))
    assert response.status_code == 302
    code = parse_qs(urlsplit(response.headers["location"]).query)["code"][0]
    stored = await provider.load_authorization_code(client_info(), code)
    assert stored is not None and stored.resource == RESOURCE
    assert json.loads(grant.calls.last.request.content)["audience"] == RESOURCE


@pytest.mark.asyncio
async def test_concurrent_callers_are_isolated_by_subject(factory, respx_mock):
    provider = factory()

    async def reply(request):
        return httpx.Response(
            200, json=session(suffix=json.loads(request.content)["subject_token"][-1])
        )

    route = respx_mock.post(TOKEN).mock(side_effect=reply)

    async def call(label):
        await provider.load_access_token(SUBJECT + label)
        await asyncio.sleep(0)
        return get_request_api_token()

    assert await asyncio.gather(call("a"), call("b"), call("a")) == [
        session(suffix="a")["access_token"],
        session(suffix="b")["access_token"],
        session(suffix="a")["access_token"],
    ]
    assert route.call_count == 2 and get_request_api_token() is None


@pytest.mark.asyncio
async def test_http_transport_checks_resource_pkce_and_request_cleanup(factory, respx_mock):
    provider = factory()
    mcp = FastMCP(
        "exchange",
        host="0.0.0.0",
        auth_server_provider=provider,
        auth=AuthSettings(
            issuer_url=AnyHttpUrl(ORIGIN),
            resource_server_url=AnyHttpUrl(RESOURCE),
            validate_token_resource=True,
            client_registration_options=ClientRegistrationOptions(
                enabled=True, valid_scopes=["mcp:access"], default_scopes=["mcp:access"]
            ),
            revocation_options=RevocationOptions(enabled=True),
            required_scopes=["mcp:access"],
        ),
    )
    seen = []

    @mcp.tool()
    def probe() -> str:
        seen.append(get_request_api_token())
        return "ok"

    mcp.settings.stateless_http = True
    mcp.settings.json_response = True
    app = mcp.streamable_http_app()
    app.add_route("/health", lambda _request: JSONResponse({"status": "ok"}))
    app.add_route("/oauth/callback", provider.handle_callback)
    exchange.apply_exchange(app, provider)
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
        metadata_request = {
            "redirect_uris": [REDIRECT],
            "grant_types": ["authorization_code"],
            "token_endpoint_auth_method": "none",
        }
        for invalid in (
            {"scope": "admin"},
            {"redirect_uris": ["http://remote.example/callback"]},
            {"redirect_uris": [REDIRECT + "#fragment"]},
            {"grant_types": ["refresh_token"]},
        ):
            rejected = await http.post("/register", json={**metadata_request, **invalid})
            assert rejected.status_code == 400
        registered = await http.post("/register", json=metadata_request)
        assert registered.status_code == 201
        assert registered.json()["grant_types"] == ["authorization_code"]
        assert "client_secret" not in registered.json()
        client_id = registered.json()["client_id"]
        mock_grant(respx_mock, client_id=client_id)
        result = await http.get(
            "/authorize",
            params={
                "client_id": client_id,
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
            "client_id": client_id,
            "redirect_uri": REDIRECT,
        }
        assert (await http.post("/token", json=body)).status_code == 400
        assert (
            await http.post("/token", data={**body, "resource": [RESOURCE, RESOURCE]})
        ).status_code == 400
        assert (await http.post("/token", data={**body, "resource": ORIGIN})).status_code == 400
        assert (
            await http.post("/token", data={**body, "code_verifier": "other"})
        ).status_code == 400
        no_resource_response = await http.post(
            "/token", data={key: value for key, value in body.items() if key != "resource"}
        )
        assert no_resource_response.json()["access_token"] == SUBJECT
        route = respx_mock.post(TOKEN).respond(200, json={**session(), "mcp_client_id": client_id})
        route.calls.clear()  # count only downstream exchanges, not the OAuth callback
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
        assert seen == [session()["access_token"]]
        assert get_request_api_token() is None
        revocation = respx_mock.post(AUTH + "/oauth2/revoke").respond(200)
        confidential = await http.post(
            "/register",
            json={**metadata_request, "token_endpoint_auth_method": "client_secret_post"},
        )
        assert confidential.status_code == 201
        mismatch = {"client_id": confidential.json()["client_id"], "token": SUBJECT}
        assert (await http.post("/revoke", data=mismatch)).status_code == 401
        mismatch["client_secret"] = confidential.json()["client_secret"]
        assert (await http.post("/revoke", data=mismatch)).status_code == 200
        assert not revocation.called
        assert (await http.post("/mcp", headers=headers, json=request)).status_code == 200
        assert route.call_count == 1
        assert (
            await http.post("/revoke", data={"client_id": client_id, "token": SUBJECT})
        ).status_code == 200
        assert revocation.called
        route.respond(401)
        assert (await http.post("/mcp", headers=headers, json=request)).status_code == 401
        assert route.call_count == 1
        headers["Authorization"] = "Bearer " + SUBJECT + "unrelated"
        route.respond(500, text="hidden details")
        error = await http.post("/mcp", headers=headers, json=request)
        assert error.status_code == 503
        assert "hidden details" not in error.text
        assert get_request_api_token() is None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "change",
    [
        {"access_token": token_fixture(ORIGIN, RESOURCE, 600)},
        {"access_token": token_fixture(ORIGIN + "/", "https://other.example/mcp", 600)},
        {"access_token": token_fixture(ORIGIN + "/", RESOURCE, 600, typ="JWT")},
        {"access_token": token_fixture(ORIGIN + "/", RESOURCE, 600, alg="other")},
        {"client_id": "someone-else"},
        {"scope": "api.invoke"},
        {"expires_in": 15 * 86400 + 1},
    ],
)
async def test_wrong_auth_response_cannot_issue_mcp_code(factory, respx_mock, change):
    provider = factory()
    url = await provider.authorize(client_info(), authorize_params())
    state = parse_qs(urlsplit(url).query)["state"][0]
    mock_grant(respx_mock, **change)
    response = await provider.handle_callback(callback(state))
    assert response.status_code in {403, 500}
    assert SUBJECT.encode() not in response.body


@pytest.mark.asyncio
async def test_remaining_lifetime_survives_code_redemption(factory, respx_mock, monkeypatch):
    provider = factory()
    info = client_info()
    url = await provider.authorize(info, authorize_params())
    state = parse_qs(urlsplit(url).query)["state"][0]
    mock_grant(respx_mock, access_token=token_fixture(ORIGIN + "/", RESOURCE, 120), expires_in=125)
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: NOW))
    response = await provider.handle_callback(callback(state))
    code = parse_qs(urlsplit(response.headers["location"]).query)["code"][0]
    loaded = await provider.load_authorization_code(info, code)
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: NOW + 75))
    redeemed = await provider.exchange_authorization_code(info, loaded)
    assert redeemed.expires_in == 45


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status, body",
    [
        (400, {"message": "never-forward-this"}),
        (403, {"error": "access_denied"}),
        (201, {"token": "never-forward-this"}),
        (200, {"id": "not-a-uuid"}),
    ],
)
async def test_binding_errors_never_downgrade_or_expand_scopes(factory, respx_mock, status, body):
    provider = factory()
    url = await provider.authorize(client_info(), authorize_params())
    state = parse_qs(urlsplit(url).query)["state"][0]
    respx_mock.post(AUTH + "/oauth2/token").respond(200, json={"access_token": "login-fixture"})
    respx_mock.get(APPS).respond(200, json={"items": [{"id": "existing"}]})
    respx_mock.post(CREDENTIALS).respond(status, json=body)
    response = await provider.handle_callback(callback(state))
    assert response.status_code == 403
    assert b"never-forward-this" not in response.body
    assert len(respx_mock.calls) == 3


@pytest.mark.asyncio
async def test_replicas_share_one_encrypted_fill_and_do_not_extend_it(
    factory, respx_mock, monkeypatch
):
    first, other = factory(), factory()
    clock = NOW
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: clock))

    async def reply(_request):
        await asyncio.sleep(0.08)  # keep the initial exchange in flight
        return httpx.Response(200, json=session())

    route = respx_mock.post(TOKEN).mock(side_effect=reply)

    async def call(provider):
        identity = await provider.load_access_token(SUBJECT)
        assert identity.client_id == "host" and identity.resource == RESOURCE
        return get_request_api_token()

    expected = session()["access_token"]
    assert await asyncio.gather(call(first), call(other), call(first)) == [expected] * 3
    redis = first._state._redis
    key = first._cache_key(SUBJECT)
    value = await redis.get(key)
    assert 595 < await redis.ttl(key) <= 600
    assert all(secret not in key + value for secret in (SUBJECT, expected, WORKLOAD))
    clock += 594
    assert await call(other) == expected and route.call_count == 1
    assert await redis.get(key) == value
    clock += 1
    route.respond(200, json=session("second"))
    assert await call(first) == session("second")["access_token"]
    assert await call(other) == session("second")["access_token"]
    assert route.call_count == 2


@pytest.mark.asyncio
@pytest.mark.parametrize("bound", ["api_exp", "expires_in", "subject_exp"])
async def test_shortest_expiry_and_no_stale_fallback(factory, respx_mock, monkeypatch, bound):
    provider = factory()
    clock = NOW
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: clock))
    subject = token_fixture(ORIGIN + "/", RESOURCE, 20 if bound == "subject_exp" else 300)
    data = session()
    if bound == "api_exp":
        data["access_token"] = token_fixture(AUTH, provider.target, 20)
    if bound == "expires_in":
        data["expires_in"] = 20
    route = respx_mock.post(TOKEN).respond(200, json=data)
    assert (await provider.load_access_token(subject)).expires_at == NOW + 20
    clock += 14
    assert (await provider.load_access_token(subject)).expires_at == NOW + 20
    assert route.call_count == 1
    clock += 1
    route.respond(503)
    with pytest.raises(exchange.ExchangeUnavailable):
        await provider.load_access_token(subject)
    assert get_request_api_token() is None
    assert not await provider._state._redis.exists(provider._cache_key(subject))
    clock += 5
    route.respond(200, json=session("new"))
    if bound == "subject_exp":
        assert await provider.load_access_token(subject) is None
        assert route.call_count == 2
    else:
        assert await provider.load_access_token(subject)
        assert route.call_count == 3
        assert get_request_api_token() == session("new")["access_token"]


@pytest.mark.asyncio
async def test_revoke_during_renewal_blocks_late_fill_on_another_replica(
    factory, respx_mock, monkeypatch
):
    first, second = factory(), factory()
    clock = NOW
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: clock))
    route = respx_mock.post(TOKEN).respond(200, json=session())
    identity = await first.load_access_token(SUBJECT)
    clock += 596
    started = asyncio.Event()
    release = asyncio.Event()

    async def blocked(_request):
        started.set()
        await release.wait()
        return httpx.Response(200, json=session("late"))

    route.mock(side_effect=blocked)
    pending = asyncio.create_task(second.load_access_token(SUBJECT))
    await asyncio.wait_for(started.wait(), timeout=3)
    respx_mock.post(AUTH + "/oauth2/revoke").respond(200)
    await first.revoke_token(identity)
    release.set()
    assert await pending is None
    assert await second.load_access_token(SUBJECT) is None
    assert await first.load_access_token(SUBJECT) is None
    assert route.call_count == 2 and get_request_api_token() is None
    ttl = await first._state._redis.ttl(first._cache_key(SUBJECT))
    assert 0 < ttl <= 3600


@pytest.mark.asyncio
async def test_failed_revocation_can_be_retried(factory, respx_mock):
    provider = factory()
    respx_mock.post(TOKEN).respond(200, json=session())
    revoke = respx_mock.post(AUTH + "/oauth2/revoke").respond(503)
    identity = await provider.load_access_token(SUBJECT)
    with pytest.raises(exchange.ExchangeUnavailable):
        await provider.revoke_token(identity)
    assert get_request_api_token() is None
    retry = await provider.load_access_token(SUBJECT)
    assert retry.client_id == "host"
    revoke.respond(200)
    await provider.revoke_token(retry)
    assert revoke.call_count == 2
    assert await provider.load_access_token(SUBJECT) is None


@pytest.mark.asyncio
async def test_cache_is_bound_to_subject_service_and_ciphertext(factory, respx_mock):
    first = factory()
    route = respx_mock.post(TOKEN).respond(200, json=session())
    assert await first.load_access_token(SUBJECT)
    redis = first._state._redis
    original = await redis.get(first._cache_key(SUBJECT))
    second = factory(oauth_client_id="other")
    route.respond(403)
    assert await second.load_access_token(SUBJECT) is None
    third = factory(server_url="https://another.example.com")
    assert await third.load_access_token(SUBJECT) is None
    assert route.call_count == 3
    for invalid in (original, "corrupt"):
        await redis.set(first._cache_key(SUBJECT + "new"), invalid, ex=10)
        with pytest.raises(exchange.ExchangeUnavailable):
            await first.load_access_token(SUBJECT + "new")
        assert get_request_api_token() is None
    assert route.call_count == 3


@pytest.mark.asyncio
async def test_cancelled_fill_releases_lease(factory, respx_mock):
    provider = factory()
    started = asyncio.Event()

    async def blocked(_request):
        started.set()
        await asyncio.Event().wait()

    route = respx_mock.post(TOKEN).mock(side_effect=blocked)
    request = asyncio.create_task(provider.load_access_token(SUBJECT))
    await asyncio.wait_for(started.wait(), timeout=3)
    request.cancel()
    with pytest.raises(asyncio.CancelledError):
        await request
    assert not await provider._state._redis.exists(provider._cache_key(SUBJECT))
    route.respond(200, json=session())
    assert await provider.load_access_token(SUBJECT)
    assert get_request_api_token() == session()["access_token"]


@pytest.mark.asyncio
async def test_redis_outage_does_not_reuse_request_context(factory, respx_mock, monkeypatch):
    provider = factory()
    route = respx_mock.post(TOKEN).respond(200, json=session())
    assert await provider.load_access_token(SUBJECT)
    assert get_request_api_token() is not None

    async def unavailable(_key):
        raise exchange.RedisError("unavailable")

    monkeypatch.setattr(provider._state._redis, "get", unavailable)
    with pytest.raises(exchange.ExchangeUnavailable):
        await provider.load_access_token(SUBJECT)
    assert not get_request_api_token() and route.call_count == 1


@pytest.mark.asyncio
async def test_subject_expires_during_exchange(factory, respx_mock, monkeypatch):
    provider = factory()
    clock = NOW
    monkeypatch.setattr(exchange, "time", SimpleNamespace(time=lambda: clock))
    subject = token_fixture(ORIGIN + "/", RESOURCE, 3)

    async def delayed(_request):
        nonlocal clock
        clock += 3
        return httpx.Response(200, json=session())

    route = respx_mock.post(TOKEN).mock(side_effect=delayed)
    assert await provider.load_access_token(subject) is None
    assert not await provider._state._redis.exists(provider._cache_key(subject))
    assert await provider.load_access_token(subject) is None
    assert get_request_api_token() is None and route.call_count == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "detail",
    [
        {"token_once": True, "token": "ignored-even-if-present"},
        {"token_once": True, "token": None},
        {"token": None},
        {},
        {"token": ""},
    ],
)
async def test_protected_or_unreadable_credential_always_exchanges(factory, respx_mock, detail):
    provider = factory()
    grant = mock_grant(respx_mock)
    respx_mock.get(DETAIL).respond(200, json={"id": CREDENTIAL, **detail})
    result = await provider._get_user_credential("login-fixture", "host", RESOURCE)
    assert result.startswith("jwt:") and SUBJECT in result
    assert grant.call_count == 1 and b"never-forward-this" not in grant.calls.last.request.content
    assert sum(str(c.request.url) == CREDENTIALS for c in respx_mock.calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,detail",
    [
        (200, {"id": "unrelated", "token": "other"}),
        (200, {}),
        (200, {"id": CREDENTIAL, "token_once": "true", "token": "other"}),
        (200, {"id": CREDENTIAL, "token": False}),
        (403, {}),
        (404, {}),
        (500, {}),
    ],
)
async def test_bad_readback_never_recreates_or_releases_create_key(
    factory, respx_mock, status, detail
):
    provider = factory()
    grant = mock_grant(respx_mock)
    respx_mock.get(DETAIL).respond(status, json=detail)
    assert await provider._get_user_credential("login-fixture", "host", RESOURCE) is None
    assert not grant.called
    assert sum(str(c.request.url) == CREDENTIALS for c in respx_mock.calls) == 1


@pytest.mark.asyncio
async def test_legacy_registered_client_and_codes_survive_upgrade(factory, respx_mock, monkeypatch):
    enabled = factory()
    monkeypatch.setenv("MCP_TOKEN_EXCHANGE_ENABLED", "false")
    reader = factory()
    legacy = exchange.AceDataCloudOAuthProvider()
    client = client_info()
    await legacy.register_client(client)
    assert await enabled.get_client("host") == client
    params = authorize_params().model_copy(update={"resource": None})
    grant = mock_grant(respx_mock)
    # Pending and unspent codes predate the rollout.
    state = parse_qs(urlsplit(await legacy.authorize(client, params)).query)["state"][0]
    reply = await legacy.handle_callback(callback(state))
    code = parse_qs(urlsplit(reply.headers["location"]).query)["code"][0]
    loaded = await enabled.load_authorization_code(client, code)
    original = await enabled.exchange_authorization_code(client, loaded)
    assert original.access_token == "never-forward-this" and not grant.called
    assert (await enabled.load_access_token(original.access_token)).client_id == "host"
    assert get_request_api_token() == original.access_token
    await enabled.revoke_token(await enabled.load_access_token(original.access_token))
    assert await reader.load_access_token(original.access_token) is None
    assert get_request_api_token() is None
    respx_mock.get(DETAIL).respond(200, json={"id": CREDENTIAL, "token": "readable"})
    assert await enabled._get_user_credential("login-fixture", "host", None) == "readable"
    assert not grant.called
    respx_mock.get(DETAIL).respond(200, json={"id": CREDENTIAL, "token_once": True})
    assert await enabled._get_user_credential("login-fixture", "host", None) is None
    assert not grant.called
    # A reader continues to serve previously issued JWTs when issuance is paused.
    respx_mock.post(TOKEN).respond(200, json=session())
    assert await reader.load_access_token(SUBJECT)
    assert get_request_api_token() == session()["access_token"]
    assert await reader.load_access_token("wrong.jwt.shape") is None
    assert get_request_api_token() is None


@pytest.mark.asyncio
async def test_application_lookup_failure_cannot_create_application_or_key(factory, respx_mock):
    provider = factory()
    respx_mock.get(APPS).respond(503)
    assert await provider._get_user_credential("login-fixture", "host", RESOURCE) is None
    assert len(respx_mock.calls) == 1
