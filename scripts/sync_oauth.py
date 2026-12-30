#!/usr/bin/env python3
"""Distribute the shared OAuth source into self-contained MCP packages."""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("shared/oauth.py")
HEADER = "# Generated from shared/oauth.py by scripts/sync_oauth.py; do not edit.\n\n"
PROFILE_SOURCE = Path("shared/profile_oauth.py")
PROFILE_HEADER = "# Generated from shared/profile_oauth.py by scripts/sync_oauth.py; do not edit.\n\n"
PROFILE_SERVERS = ("grok", "openai")
EXCHANGE_SOURCE = Path("shared/exchange.py")
EXCHANGE_HEADER = (
    "# Generated from shared/exchange.py by scripts/sync_oauth.py; do not edit.\n\n"
)
STATE_SOURCE = Path("shared/oauth_state.py")
STATE_HEADER = (
    "# Generated from shared/oauth_state.py by scripts/sync_oauth.py; do not edit.\n\n"
)
DEPLOY_SOURCE = Path("shared/deploy_oauth_state.sh")

SHARED_SERVERS = (
    *PROFILE_SERVERS,
    "acemusic",
    "aichat",
    "face",
    "fish",
    "flux",
    "glm",
    "hailuo",
    "kling",
    "luma",
    "maestro",
    "minimax",
    "nanobanana",
    "producer",
    "qwen-image",
    "seedance",
    "seedream",
    "serp",
    "shorturl",
    "tripo",
    "veo",
    "wan",
    "webextrator",
)

# Keep the previous provider in packages awaiting route support or a hosted
# mapping, and in retired packages. Leave their previous copies unchanged.
LEGACY_SERVERS = (
    "hcaptcha",
    "image2text",
    "recaptcha",
    "sora",
    "turnstile",
)

# These implementations have different behavior and must not be overwritten.
LOCAL_SERVERS = {
    **dict.fromkeys(LEGACY_SERVERS, "previous hosted OAuth adapter"),
    "acedatacloud": "PlatformToken instead of an API Credential",
    "digitalhuman": "redirect validation and revoked-token tracking",
    "happyhorse": "redirect validation and revoked-token tracking",
    "midjourney": "distinct callback/token-exchange implementation",
    "suno": "mixed API key and token exchange callbacks",
}
EXCHANGE_SERVERS = (*SHARED_SERVERS, "happyhorse", "midjourney", "suno")
STATE_SERVERS = (
    *EXCHANGE_SERVERS,
    *LEGACY_SERVERS,
    "digitalhuman",
)
DEPLOY_SERVERS = tuple(
    server
    for server in STATE_SERVERS
    if server
    not in {"digitalhuman", "hcaptcha", "image2text", "recaptcha", "sora", "turnstile"}
)


def sync(root: Path = ROOT, *, check: bool = False) -> list[Path]:
    """Return stale package paths; update them unless this is a check-only run."""
    expected = set(SHARED_SERVERS) | LOCAL_SERVERS.keys()
    discovered = {path.parent.parent.name for path in root.glob("*/core/oauth.py")}
    if discovered != expected:
        raise ValueError(
            "OAuth inventory changed; classify new servers before syncing. "
            f"Unclassified: {sorted(discovered - expected)}; "
            f"missing: {sorted(expected - discovered)}"
        )

    rendered = HEADER.encode() + (root / SOURCE).read_bytes()
    rendered_profile = PROFILE_HEADER.encode() + (root / PROFILE_SOURCE).read_bytes()
    rendered_exchange = EXCHANGE_HEADER.encode() + (root / EXCHANGE_SOURCE).read_bytes()
    rendered_state = STATE_HEADER.encode() + (root / STATE_SOURCE).read_bytes()
    rendered_deploy = (root / DEPLOY_SOURCE).read_bytes()
    stale = []
    for servers, filename, content in (
        (SHARED_SERVERS, "oauth.py", rendered),
        (PROFILE_SERVERS, "profile_oauth.py", rendered_profile),
        (EXCHANGE_SERVERS, "exchange.py", rendered_exchange),
        (STATE_SERVERS, "oauth_state.py", rendered_state),
    ):
        for server in servers:
            relative = Path(server) / "core" / filename
            target = root / relative
            if not target.exists() or target.read_bytes() != content:
                stale.append(relative)
                if not check:
                    target.write_bytes(content)
    for server in DEPLOY_SERVERS:
        relative = Path(server) / "deploy/oauth-state.sh"
        target = root / relative
        if not target.exists() or target.read_bytes() != rendered_deploy:
            stale.append(relative)
            if not check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(rendered_deploy)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Fail on stale copies without writing"
    )
    args = parser.parse_args()
    try:
        stale = sync(check=args.check)
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    if args.check and stale:
        print("Shared OAuth copies are stale; run python3 scripts/sync_oauth.py:")
        for path in stale:
            print(f"  {path}")
        return 1
    print(
        f"Shared OAuth: {len(SHARED_SERVERS)} providers, {len(STATE_SERVERS)} stores, "
        f"and {len(DEPLOY_SERVERS)} deploy helpers checked. Exchange module targets "
        f"{', '.join(EXCHANGE_SERVERS)}. Updated {len(stale)} copies."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
