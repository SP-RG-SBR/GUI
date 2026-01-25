from dataclasses import dataclass

from model.asset import Asset


@dataclass
class Scene:
    uuid: str
    name: str
    models: list[Asset]
