#!/usr/bin/env python3
"""Guard the shared Hosted MCP OAuth Credential contract."""

from __future__ import annotations

import ast
from pathlib import Path

if __package__:
    from .sync_oauth import EXCHANGE_SERVERS
else:
    from sync_oauth import EXCHANGE_SERVERS

ROOT = Path(__file__).resolve().parents[1]
PLATFORM_TOKEN_EXEMPTION = "acedatacloud"


def main() -> None:
    failures: list[str] = []
    applicable: list[str] = []

    for path in sorted(ROOT.glob("*/core/oauth.py")):
        name = path.parts[-3]
        source = path.read_text()
        tree = ast.parse(source, filename=str(path))
        if name == PLATFORM_TOKEN_EXEMPTION:
            server = (path.parent / "server.py").read_text()
            if "exchange_enabled" in server or (path.parent / "exchange.py").exists():
                failures.append(f"{name}: keep account MCP on PlatformToken")
        elif name in EXCHANGE_SERVERS:
            server = (path.parent / "server.py").read_text()
            entry = (path.parents[1] / "main.py").read_text()
            if (
                "ExchangeProvider() if exchange_enabled() else None" not in server
                or "exchange_provider or AceDataCloudOAuthProvider()" not in server
                or "apply_exchange(app, exchange_provider)" not in entry
                or "serve_exchange(" in entry
                or ("mcp.sse_app()" not in entry and "sse_routes(mcp," not in entry)
                or "mcp.streamable_http_app()" not in entry
                or '"/oauth/callback"' not in entry
                or not (path.parent / "exchange.py").is_file()
            ):
                failures.append(
                    f"{name}: exchange must use the existing HTTP entry point"
                )

        elif (path.parent / "exchange.py").exists():
            failures.append(f"{name}: exchange requires an approved HTTP adapter")

        # The account MCP asks AuthBackend to resolve the current account's
        # delegable scopes for consent. Generation MCPs retain their fixed
        # Credential bootstrap scopes.
        expected_scopes = (
            {"account"}
            if name == PLATFORM_TOKEN_EXEMPTION
            else {
                "profile:read",
                "applications:read",
                "applications:write",
                "credentials:read",
                "credentials:write",
            }
        )
        authorization_scopes = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                fields = {
                    key.value: value
                    for key, value in zip(node.keys, node.values)
                    if isinstance(key, ast.Constant)
                }
                if "response_type" in fields and "scope" in fields:
                    value = fields["scope"]
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        authorization_scopes.append(set(value.value.split()))
        if authorization_scopes != [expected_scopes]:
            failures.append(
                f"{name}: authorization must request canonical scopes for its token flow"
            )

        if name == PLATFORM_TOKEN_EXEMPTION:
            if "_get_platform_token" not in source or '"name": "OAuth MCP"' in source:
                failures.append(
                    f"{name}: PlatformToken exemption drifted into API Credential mode"
                )
            continue
        if "_get_user_credential" not in source:
            continue

        applicable.append(name)
        checks = {
            "server-bound credential endpoint": "/credentials/hosted-mcp/" in source,
            "Global Usage application lookup": '"scope": "Global"' in source,
            "no shared-token name reuse": '"name": "OAuth MCP"' not in source,
        }
        for label, passed in checks.items():
            if not passed:
                failures.append(f"{name}: {label}")

    if not applicable:
        failures.append("no API Credential OAuth implementations discovered")
    if failures:
        raise SystemExit("OAuth contract violations:\n- " + "\n- ".join(failures))
    print(
        f"OAuth contract OK: {len(applicable)} generation MCPs and 1 unchanged account MCP"
    )


if __name__ == "__main__":
    main()
