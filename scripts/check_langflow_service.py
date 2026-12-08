"""Check installed plugin identity, canvas forms and links in old and current flows."""

import json
import sys
from importlib import metadata
from pathlib import Path

from lfx.custom.utils import create_component_template
from lfx.extension.loader import load_installed_extensions
from lfx.graph import Graph


def check(name, previous_dir):
    dist = metadata.distribution(name)
    (result,) = load_installed_extensions([dist])
    assert result.ok, result.errors
    module = name.replace("-", "_")
    root = Path(dist.locate_file(module))
    manifest = json.loads((root / "extension.json").read_text())
    assert manifest["version"] == dist.version and not manifest.get("providers")
    bundle, classes = {
        "lfx-acedatacloud-acemusic": (
            "ace_acemusic",
            [
                "AceMusicGenerateComponent",
                "AceMusicRetrieveTaskComponent",
                "AceMusicAssetsComponent",
            ],
        ),
        "lfx-acedatacloud-seedance": (
            "ace_seedance",
            ["SeedanceGenerateComponent", "SeedanceRetrieveTaskComponent"],
        ),
        "lfx-acedatacloud-face-transform": (
            "ace_face_transform",
            ["FaceTransformComponent"],
        ),
        "lfx-acedatacloud-suno": (
            "ace_suno",
            ["SunoGenerateComponent", "SunoRetrieveTaskComponent"],
        ),
        "lfx-acedatacloud-google-search": (
            "ace_google_search",
            ["GoogleSearchComponent"],
        ),
    }[name]
    ids = {f"ext:{bundle}:{cls}@official" for cls in classes}
    assert {component.namespaced_id for component in result.components} == ids
    forms = {
        component.namespaced_id: create_component_template(
            component_extractor=component.klass()
        )[0]
        for component in result.components
    }
    example_dirs = [root / "examples"]
    if previous_dir is not None:
        example_dirs.append(previous_dir / module / "examples")
    for examples in example_dirs:
        paths = sorted(examples.rglob("*.json"))
        assert paths, examples
        for path in paths:
            flow = json.loads(path.read_text())
            nodes = flow["data"]["nodes"]
            by_id = {node["id"]: node["data"] for node in nodes}
            for data in by_id.values():
                if data["type"].startswith("ext:"):
                    current = forms[data["type"]]
                    assert set(data["node"]["field_order"]) <= set(current["template"])
                    assert {o["name"] for o in data["node"]["outputs"]} <= {
                        o["name"] for o in current["outputs"]
                    }
                    assert not data["node"]["template"]["api_key"].get("value")
            for edge in flow["data"]["edges"]:
                assert edge["source"] in by_id and edge["target"] in by_id
            assert len(Graph.from_payload(flow).vertices) == len(nodes)
    print(name, dist.version, sorted(ids), "published and current saved graphs loaded")


if __name__ == "__main__":
    check(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else None)
