"""Form fields and execution for the Face Transform Langflow integration."""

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

from lfx_acedatacloud_face_transform.client import normalize, post_json
from lfx_acedatacloud_face_transform.specs import (
    FACE_PARAMETERS,
    FACE_PATHS,
    SERVICES,
    Field,
    Service,
)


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
            info="Use the fields for the selected Face Transform action. Age and gender accept per-face arrays.",
        ),
    ]


def _face_payload(
    body: dict[str, Any], extra: dict[str, Any]
) -> tuple[str, dict[str, Any], dict[str, str]]:
    action = body.pop("action", "keypoints")
    if action not in FACE_PATHS:
        raise ValueError("Unsupported face action.")

    parameters = {key: value for key, value in extra.items() if value is not None}
    if action in {"age", "gender"}:
        info_key = f"{action}_infos"
        if action in parameters:
            if info_key in parameters:
                raise ValueError(f"Use either {info_key} or the legacy {action} field.")
            parameters[info_key] = [{action: parameters.pop(action)}]
        items = parameters.get(info_key)
        if not isinstance(items, list) or not items:
            raise ValueError(f"{info_key} must be a non-empty list of objects.")
        for item in items:
            value = item.get(action) if isinstance(item, dict) else None
            if action == "age":
                if type(value) not in (int, float) or not 10 <= value <= 80:
                    raise ValueError("Each age_infos item needs a numeric age from 10 to 80.")
            else:
                if type(value) not in (int, float) or value not in (0, 1):
                    raise ValueError("Each gender_infos item needs gender 0 or 1.")
                rect = item.get("face_rect")
                if rect is not None and (
                    not isinstance(rect, dict)
                    or set(rect) - {"x", "y", "width", "height"}
                    or any(type(coordinate) not in (int, float) for coordinate in rect.values())
                ):
                    raise ValueError(
                        "face_rect must be an object with numeric x, y, width, or height values."
                    )

    unsupported = set(parameters) - set(FACE_PARAMETERS[action])
    if unsupported:
        raise ValueError(f"Unsupported additional parameter for {action}: {min(unsupported)}.")
    if action == "swap":
        if not body.get("source_image_url") or not body.get("target_image_url"):
            raise ValueError("Face swap requires both source and target image URLs.")
        body.pop("image_url", None)
    else:
        if not body.get("image_url"):
            raise ValueError("Image URL is required for this face action.")
        body.pop("source_image_url", None)
        body.pop("target_image_url", None)
    body.update(parameters)
    return FACE_PATHS[action], body, {}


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
    return _face_payload(body, extra)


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
