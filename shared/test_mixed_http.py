"""Exercise each HTTP entry point layout with the installed MCP SDK."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# The packages have independent top-level core, main and tools modules.
# Start each one in isolation and capture the ASGI app without opening a port.
PROBE = """
import asyncio
import os
import sys
from unittest.mock import patch

import fakeredis.aioredis
import httpx
import main
from core import server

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
            url = challenge.headers["www-authenticate"].split('resource_metadata="')[1].split('"')[0]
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


asyncio.run(check())
"""


@pytest.mark.parametrize("package", ["aichat", "maestro", "tripo"])
def test_mixed_http_keeps_legacy_sse_and_streamable_discovery(package):
    subprocess.run(
        [sys.executable, "-c", PROBE],
        cwd=ROOT / package,
        env={
            "PATH": os.environ["PATH"],
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHON_DOTENV_DISABLED": "1",
            "MCP_TOKEN_EXCHANGE_ENABLED": "true",
            "MCP_EXCHANGE_WORKLOAD_SECRET": "test" * 10,
            "MCP_SERVER_URL": "https://mcp.example.com",
            "ACEDATACLOUD_OAUTH_CLIENT_ID": "fixture",
            "MCP_OAUTH_REDIS_URL": "redis://unused.example.com",
            "MCP_OAUTH_STATE_KEY": "1" * 64,
        },
        timeout=45,
        check=True,
    )


@pytest.mark.parametrize("flag", [None, "false"])
def test_no_workload_keeps_the_existing_provider(flag):
    env = {
        "PATH": os.environ["PATH"],
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHON_DOTENV_DISABLED": "1",
        "MCP_SERVER_URL": "https://mcp.example.com",
        "ACEDATACLOUD_OAUTH_CLIENT_ID": "fixture",
    }
    if flag is not None:
        env["MCP_TOKEN_EXCHANGE_ENABLED"] = flag
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
from core import server
from core.oauth import AceDataCloudOAuthProvider
assert server.exchange_provider is None
assert type(server.oauth_provider) is AceDataCloudOAuthProvider
assert not server.mcp.settings.auth.validate_token_resource
""",
        ],
        cwd=ROOT / "aichat",
        env=env,
        timeout=45,
        check=True,
    )
