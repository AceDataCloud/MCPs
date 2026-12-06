"""Assemble one service's portable OpenAI plugin from its synchronized files."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo


def build(service: Path, output: Path) -> Path:
    source = service / "openai"
    manifest = json.loads((source / "plugin.json").read_bytes())
    name, version = manifest["name"], manifest["version"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid plugin name: {name}")
    if not re.fullmatch(r"[1-9]\d{3}\.[1-9]\d{0,3}\.(0|[1-9]\d*)", version):
        raise ValueError("Expected a YYYY.MDD.build plugin version (e.g. 2026.1206.0)")

    servers = json.loads((source / "mcp.json").read_bytes())["mcpServers"]
    ((alias, server),) = servers.items()
    auth = {"type": "oauth", "client": {"mode": "dcr"}, "baseScopes": ["mcp:access"]}
    if (
        server["url"] != f"https://{alias}.mcp.acedata.cloud/mcp"
        or server["type"] != "streamable-http"
        or server["extensions"] != {"com.openai": {"auth": auth}}
    ):
        raise ValueError("Expected one hosted Ace MCP with OAuth dynamic client registration")

    interface = manifest["extensions"]["com.openai"]["interface"]
    if interface["logo"] != "./assets/icon.png" or interface["composerIcon"] != interface["logo"]:
        raise ValueError("Listing and composer icons must reference the bundled service artwork")
    files = {
        "plugin.json": source / "plugin.json",
        "mcp.json": source / "mcp.json",
        "README.md": source / "README.md",
        "assets/icon.png": service / "vscode/icon.png",
        "LICENSE": service / "LICENSE",
    }
    output.mkdir(parents=True, exist_ok=True)
    archive = output / f"{name}-{version}.zip"
    # ZipInfo fixes timestamps; stored entries also reproduce across zlib versions.
    with ZipFile(archive, "w") as package:
        for entry, path in sorted(files.items()):
            info = ZipInfo(entry)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            package.writestr(info, path.read_bytes())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n")
    return archive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("service", type=Path, help="Service directory or synchronized repo root")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(build(args.service, args.output))
