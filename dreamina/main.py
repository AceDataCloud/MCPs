"""Run the Dreamina MCP server over standard input and output."""

import argparse
from importlib import metadata

from core.config import settings
from core.server import mcp


def get_version() -> str:
    try:
        return metadata.version("mcp-dreamina")
    except metadata.PackageNotFoundError:
        return "dev"


def main() -> None:
    parser = argparse.ArgumentParser(description="Ace Data Cloud Dreamina MCP server (stdio)")
    parser.add_argument("--version", action="version", version=f"mcp-dreamina {get_version()}")
    parser.parse_args()
    if not settings.is_configured:
        parser.error("Set ACEDATACLOUD_API_TOKEN to a Dreamina application key.")

    import tools  # noqa: F401

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
