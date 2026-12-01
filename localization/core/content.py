"""Project current-worker-compatible string leaves and restore the original content."""

import json
import re
from collections import Counter
from typing import Any

from core.client import LocalizationExtension, LocalizationInput

PLACEHOLDER = re.compile(
    r"\{\{\s*[\w.-]+\s*\}\}|[$%]?\{[\w.-]+\}|%%|%(?:\([\w.-]+\)|\d+\$)?[sdifoxXc]"
)
SEQUENTIAL = re.compile(r"%[sdifoxXc]\Z")


def placeholder_signature(text: str) -> tuple[tuple[str, ...], Counter[str]]:
    ordered: list[str] = []
    named: Counter[str] = Counter()
    for token in PLACEHOLDER.findall(text):
        if SEQUENTIAL.fullmatch(token):
            ordered.append(token)
        else:
            named[token] += 1
    return tuple(ordered), named


class LocalizationContent:
    """Keep the original JSON structure and send only paths and nonblank strings."""

    def __init__(self, content: LocalizationInput, extension: LocalizationExtension) -> None:
        self.root: dict[str, Any] | None = None
        self.locations: list[tuple[dict[str, Any] | list[Any], str | int, str]] = []
        self.messages: dict[str, str] = {}
        try:
            encoded = json.dumps(content, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (ValueError, TypeError, RecursionError) as exc:
            raise ValueError("Provide valid UTF-8 input and finite JSON values.") from exc
        if extension == "md" and isinstance(content, str):
            if content.strip():
                self.messages["/text"] = content
        elif extension == "json" and isinstance(content, dict):
            root = json.loads(encoded)
            self.root = root
            pending: list[tuple[dict[str, Any] | list[Any], str]] = [(root, "")]
            while pending:
                container, parent = pending.pop()
                entries = container.items() if isinstance(container, dict) else enumerate(container)
                for key, value in entries:
                    pointer = str(key).replace("~", "~0").replace("/", "~1")
                    path = f"{parent}/{pointer}"
                    if isinstance(value, str) and value.strip():
                        self.messages[path] = value
                        self.locations.append((container, key, path))
                    elif isinstance(value, (dict, list)):
                        pending.append((value, path))
        else:
            raise ValueError("Provide a Markdown string for md or a JSON object for json.")
        if not self.messages:
            raise ValueError("Provide at least one non-empty string to translate.")

    def restore(self, translations: object) -> LocalizationInput:
        if not isinstance(translations, dict) or translations.keys() != self.messages.keys():
            raise ValueError("The translation changed the expected message paths.")
        verified: dict[str, str] = {}
        for path, original in self.messages.items():
            translated = translations[path]
            if not isinstance(translated, str) or not translated.strip():
                raise ValueError("The translation did not include a string for each message.")
            if placeholder_signature(translated) != placeholder_signature(original):
                raise ValueError("The translation changed a supported placeholder.")
            try:
                translated.encode("utf-8")
            except UnicodeError as exc:
                raise ValueError("The translation was not valid UTF-8.") from exc
            verified[path] = translated
        if self.root is None:
            return verified["/text"]
        for container, key, path in self.locations:
            if isinstance(container, dict):
                assert isinstance(key, str)
                container[key] = verified[path]
            else:
                assert isinstance(key, int)
                container[key] = verified[path]
        return self.root
