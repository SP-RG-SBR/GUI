from __future__ import annotations

from dataclasses import is_dataclass
from enum import Enum
from typing import Any, TypeVar

T = TypeVar("T")


def to_serializable(obj: Any) -> Any:
    if is_dataclass(obj):
        result = {"__type__": obj.__class__.__name__}
        for field_name in obj.__dataclass_fields__:
            value = getattr(obj, field_name)
            result[field_name] = to_serializable(value)
        return result

    if isinstance(obj, Enum):
        return {"__enum__": f"{obj.__class__.__name__}.{obj.name}"}

    if isinstance(obj, list):
        return [to_serializable(v) for v in obj]

    if isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}

    return obj


def from_serializable(data: Any, cls_map: dict[str, type]) -> Any:
    if isinstance(data, list):
        return [from_serializable(v, cls_map) for v in data]

    if isinstance(data, dict):
        if "__enum__" in data:
            enum_name, member = data["__enum__"].split(".")
            return cls_map[enum_name][member]

        if "__type__" in data:
            cls_name = data["__type__"]
            cls = cls_map[cls_name]

            fields = {}
            for k, v in data.items():
                if k == "__type__":
                    continue
                fields[k] = from_serializable(v, cls_map)

            for field_name, field_type in getattr(cls, "__annotations__", {}).items():
                if (
                    isinstance(fields.get(field_name), list)
                    and getattr(field_type, "__origin__", None) is tuple
                ):
                    fields[field_name] = tuple(fields[field_name])

            return cls(**fields)

        return {k: from_serializable(v, cls_map) for k, v in data.items()}

    return data
