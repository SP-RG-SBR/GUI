from dataclasses import dataclass

from model.asset import Asset
from model.scene import Scene
from model.simulation_settings import SimulationSettings


@dataclass
class Project:
    project_dir: str
    assets: list[Asset]
    scene: Scene
    simulation_settings: SimulationSettings
