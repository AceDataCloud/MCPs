"""Exercise each HTTP entry point layout with the installed MCP SDK."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# The packages have independent top-level core, main and tools modules.
# Start each one in isolation and capture the ASGI app without opening a port.


@pytest.mark.parametrize(
    "package",
    [
        "aichat",
        "maestro",
        "tripo",
        "suno",
        "midjourney",
        "happyhorse",
        "openai",
        "grok",
    ],
)
def test_mixed_http_keeps_legacy_sse_and_streamable_discovery(package):
    subprocess.run(
        [sys.executable, str(ROOT / "shared/mixed_http_probe.py")],
        cwd=ROOT / package,
        env={
            "PATH": os.environ["PATH"],
            "PACKAGE": package,
            "PYTHONPATH": str(ROOT / package),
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
