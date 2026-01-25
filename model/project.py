from dataclasses import dataclass

from model.asset import Asset
from model.scene import Scene
from model.simulation_settings import SimulationSettings


@dataclass
class Project:
    project_dir: str
    current_dir: str
    assets: list[Asset]
    scene: Scene
    simulation_settings: SimulationSettings


_current_project: Project | None = None


def get_project() -> Project:
    global _current_project

    if _current_project is None:
        raise RuntimeError("Project has not been initialized")

    return _current_project


def set_project(project: Project) -> None:
    global _current_project
    _current_project = project
