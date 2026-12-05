"""Project Claude choices from the published API contract, per operation."""

import argparse
import json
from pathlib import Path


def render(spec: dict) -> str:
    schemas = spec["components"]["schemas"]
    operations = {
        "MessagesModel": schemas["ClaudeMessageCreateRequest"]["properties"]["model"]["enum"],
        "CountTokensModel": schemas["ClaudeMessageCountTokensRequest"]["properties"]["model"][
            "enum"
        ],
        "ChatModel": spec["paths"]["/v1/chat/completions"]["post"]["requestBody"]["content"][
            "application/json"
        ]["schema"]["properties"]["model"]["enum"],
    }
    result = '"""Claude model choices projected from the public Claude OpenAPI contract."""\n\n'
    result += "from typing import Literal\n\n"
    for name, values in operations.items():
        models = [
            value for value in values if isinstance(value, str) and value.startswith("claude-")
        ]
        if not models or len(models) != len(set(models)):
            raise ValueError(f"Invalid Claude model list for {name}")
        result += (
            f"{name} = Literal[\n"
            + "".join(f"    {json.dumps(model)},\n" for model in models)
            + "]\n\n"
        )
    return result.rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / "core/models.py"
    content = render(json.loads(args.spec.read_text()))
    if args.check:
        if output.read_text() != content:
            raise SystemExit("Claude model choices differ from the supplied contract")
    else:
        output.write_text(content)


if __name__ == "__main__":
    main()
