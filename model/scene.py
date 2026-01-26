from dataclasses import dataclass
from enum import Enum

from model.asset import Asset


class Axis(Enum):
    X = 1
    Y = 2
    Z = 3


@dataclass
class Rotation:
    axis: Axis
    deg: float


@dataclass
class Model:
    uuid: str
    name: str
    asset: Asset
    translation: tuple[float, float, float]
    rotations: list[Rotation]
    scale: tuple[float, float, float]


@dataclass
class Scene:
    uuid: str
    name: str
    models: list[Model]
