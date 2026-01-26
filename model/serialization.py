from __future__ import annotations

from dataclasses import asdict, is_dataclass
from enum import Enum
from typing import Any, Type, TypeVar

T = TypeVar("T")


def to_serializable(obj: Any) -> Any:
    if is_dataclass(obj):
        return {
            "__type__": obj.__class__.__name__,
            **{k: to_serializable(v) for k, v in asdict(obj).items()},
        }

    if isinstance(obj, Enum):
        return {"__enum__": f"{obj.__class__.__name__}.{obj.name}"}

    if isinstance(obj, list):
        return [to_serializable(v) for v in obj]

    if isinstance(obj, dict):
        return {k: to_serializable(v) for k, v in obj.items()}

    return obj


def from_serializable(data: Any, cls_map: dict[str, Type]) -> Any:
    if isinstance(data, list):
        return [from_serializable(v, cls_map) for v in data]

    if isinstance(data, dict):
        if "__enum__" in data:
            enum_name, member = data["__enum__"].split(".")
            return cls_map[enum_name][member]

        if "__type__" in data:
            cls_name = data.pop("__type__")
            cls = cls_map[cls_name]
            return cls(**{k: from_serializable(v, cls_map) for k, v in data.items()})

        return {k: from_serializable(v, cls_map) for k, v in data.items()}

    return data
