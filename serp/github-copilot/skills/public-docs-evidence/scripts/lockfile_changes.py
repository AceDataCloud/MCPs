"""Report resolved version changes for direct npm dependencies in a lockfile review."""

import argparse
import json
from pathlib import Path


def direct_versions(path):
    lock = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(lock, dict) or lock.get("lockfileVersion") not in (2, 3):
        raise ValueError(f"{path}: expected npm lockfileVersion 2 or 3")
    packages = lock.get("packages")
    if not isinstance(packages, dict) or not isinstance(packages.get(""), dict):
        raise ValueError(f"{path}: missing root package")
    root = packages[""]
    versions = {}
    for field in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        dependencies = root.get(field, {})
        if not isinstance(dependencies, dict):
            raise ValueError(f"{path}: invalid root {field}")
        for name in dependencies:
            entry = packages.get(f"node_modules/{name}", {})
            if not isinstance(entry, dict):
                raise ValueError(f"{path}: invalid package entry for {name}")
            # A linked workspace or an uninstalled optional dependency has no registry version.
            versions[name] = entry.get("version") or "(unresolved)"
    return versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        before = direct_versions(args.before)
        after = direct_versions(args.after)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    changes = [
        {"package": name, "before": before.get(name), "after": after.get(name)}
        for name in sorted(before.keys() | after.keys())
        if before.get(name) != after.get(name)
    ]
    print(json.dumps(changes, indent=2))


if __name__ == "__main__":
    main()
