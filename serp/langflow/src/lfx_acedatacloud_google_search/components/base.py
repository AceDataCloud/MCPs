"""Form fields and execution for the google-search Langflow integration."""

from __future__ import annotations

from typing import Any, ClassVar

from lfx.custom.custom_component.component import Component
from lfx.io import (
    BoolInput,
    DictInput,
    DropdownInput,
    IntInput,
    MessageTextInput,
    MultilineInput,
    Output,
    SecretStrInput,
)
from lfx.schema.data import Data

from lfx_acedatacloud_google_search.client import normalize, post_json
from lfx_acedatacloud_google_search.specs import SERVICES, Field, Service


def _key(value: Any) -> str:
    if hasattr(value, "get_secret_value"):
        value = value.get_secret_value()
    return str(value or "").strip()


def _field_input(field: Field) -> Any:
    kwargs = {
        "name": field.name,
        "display_name": field.label,
        "required": field.required,
        "value": field.default,
    }
    if field.info:
        kwargs["info"] = field.info
    if field.options:
        return DropdownInput(**kwargs, options=list(field.options), combobox=field.name == "model")
    if field.kind == "multiline":
        return MultilineInput(**kwargs, tool_mode=True)
    if field.kind == "int":
        return IntInput(**kwargs)
    if field.kind == "bool":
        return BoolInput(**kwargs)
    if field.kind == "list":
        kwargs["value"] = list(field.default)
        return MessageTextInput(**kwargs, is_list=True, tool_mode=True)
    return MessageTextInput(**kwargs, tool_mode=True)


def generation_inputs(service_name: str) -> list[Any]:
    service = SERVICES[service_name]
    return [
        SecretStrInput(name="api_key", display_name="Ace Data Cloud API key", required=True),
        *(_field_input(field) for field in service.fields),
        DictInput(
            name="extra_parameters",
            display_name="Additional route parameters",
            value={"async": True} if service.task_path else {},
            advanced=True,
            info="Only published fields for this action are accepted. Leave empty for the first run.",
        ),
    ]


def _validate_google_search_payload(body: dict[str, Any]) -> None:
    query = body.get("query")
    if not isinstance(query, str) or not query.strip() or len(query) > 2048:
        raise ValueError("Search query must contain 1 to 2048 characters.")
    search_type = body.get("type", "search")
    if search_type not in ("search", "images", "news", "maps", "places", "videos"):
        raise ValueError("Choose a supported Google Search type.")
    for field in ("number", "page"):
        value = body.get(field)
        if value is not None and (type(value) is not int or not 1 <= value <= 100):
            raise ValueError(f"{field.capitalize()} must be an integer from 1 to 100.")
    for field in ("country", "language"):
        value = body.get(field)
        if value is not None and (not isinstance(value, str) or len(value) > 32):
            raise ValueError(f"{field.capitalize()} must be at most 32 characters.")
    if "resolve_links" in body and type(body["resolve_links"]) is not bool:
        raise ValueError("resolve_links must be a boolean.")
    search_range = body.get("range")
    if search_range is not None and search_range not in (
        "h",
        "d",
        "w",
        "m",
        "y",
        "qdr:h",
        "qdr:d",
        "qdr:w",
        "qdr:m",
        "qdr:y",
    ):
        raise ValueError("Choose a supported search time range.")
    image_size = body.get("image_size")
    if image_size is not None:
        if search_type != "images":
            raise ValueError("Image size applies only to image search.")
        if image_size not in (
            "large",
            "medium",
            "icon",
            "2mp",
            "4mp",
            "6mp",
            "8mp",
            "10mp",
            "12mp",
            "15mp",
            "20mp",
            "40mp",
            "70mp",
        ):
            raise ValueError("Choose a supported image size.")


def _payload(service: Service, component: Component) -> tuple[str, dict[str, Any], dict[str, str]]:
    body = dict(service.fixed)
    for field in service.fields:
        value = getattr(component, field.name, field.default)
        if isinstance(value, str):
            value = value.strip()
        if field.required and (value is None or value == ""):
            raise ValueError(f"{field.label} is required.")
        if value is not None and value != "" and value != [] and value != ():
            body[field.name] = value
    extra = getattr(component, "extra_parameters", None) or {}
    if not isinstance(extra, dict):
        raise TypeError("Additional route parameters must be an object.")
    unknown = set(extra) - set(service.advanced)
    if unknown:
        raise ValueError(f"Unsupported additional parameter: {min(unknown)}.")
    if set(extra) & set(body):
        raise ValueError("Additional parameters may not override a visible or fixed field.")
    body.update({k: v for k, v in extra.items() if v is not None})
    _validate_google_search_payload(body)
    return service.path, body, {}


class AceGenerationComponent(Component):
    """Base for one explicit service action. Subclasses set service_name."""

    service_name: str = ""
    outputs: ClassVar[list[Output]] = [
        Output(display_name="Result and task ID", name="result", method="run")
    ]

    async def run(self) -> Data:
        service = SERVICES[self.service_name]
        path, body, headers = _payload(service, self)
        payload = await post_json(path, _key(self.api_key), body, headers=headers)
        return Data(data=normalize(payload, service=self.service_name))
