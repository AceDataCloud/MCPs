"""Run the independent Claude MCP over stdio."""

import argparse
from importlib.metadata import PackageNotFoundError, version

from core.config import settings
from core.server import mcp


def main() -> None:
    try:
        package_version = version("mcp-claude")
    except PackageNotFoundError:
        package_version = "dev"
    parser = argparse.ArgumentParser(description="Claude tools via Ace Data Cloud")
    parser.add_argument("--version", action="version", version=f"mcp-claude {package_version}")
    parser.parse_args()
    if not settings.api_token.strip():
        parser.error("Set ACEDATACLOUD_API_TOKEN to an application key.")
    import tools  # noqa: F401

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
