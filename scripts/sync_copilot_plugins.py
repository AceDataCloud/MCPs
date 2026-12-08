"""Materialize the two Copilot marketplace listings and stdio transport for each plugin.

Edit the service's github-copilot/plugin.json (catalog metadata), service.json
(pinned executable and allowed tools), and skills/ (workflow). Mirror repositories
ship standalone, so the generic bridge must be included in each release.
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKET = Path(".github/plugin/marketplace.json")
FIELDS = ("name", "version", "description", "author", "homepage", "repository", "license", "keywords")


def as_json(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def outputs():
    bridge = (ROOT / "shared/copilot_bridge.py").read_bytes()
    entries = []
    for manifest_file in sorted(ROOT.glob("*/github-copilot/plugin.json")):
        plugin = manifest_file.parent
        manifest = json.loads(manifest_file.read_text())
        spec = json.loads((plugin / "service.json").read_text())
        entry = {field: manifest[field] for field in FIELDS}
        entries.append({**entry, "source": "./" + str(plugin.relative_to(ROOT))})
        yield plugin.parent / MARKET, as_json({
            "name": f"acedatacloud-{spec['id']}-copilot",
            "owner": {"name": "Ace Data Cloud"},
            "plugins": [{**entry, "source": "./github-copilot"}],
        })
        yield plugin / "mcp.json", as_json({
            "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
            "mcpServers": {"ace-" + spec["id"]: {
                "type": "stdio", "command": "python3", "args": ["${PLUGIN_ROOT}/scripts/mcp_bridge.py"],
            }},
        })
        yield plugin / "scripts/mcp_bridge.py", bridge
    yield ROOT / MARKET, as_json({
        "name": "acedatacloud", "owner": {"name": "Ace Data Cloud", "email": "dev@acedata.cloud"},
        "plugins": sorted(entries, key=lambda e: e["name"]),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    changed = []
    for dest, data in outputs():
        if dest.is_file() and dest.read_bytes() == data:
            continue
        changed.append(str(dest.relative_to(ROOT)))
        if not check:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
    if check and changed:
        parser.exit(1, "Regenerate with python3 scripts/sync_copilot_plugins.py:\n" + "\n".join(changed) + "\n")


if __name__ == "__main__":
    main()
