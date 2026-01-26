import json
from dataclasses import dataclass
from pathlib import Path

from model.asset import Asset, AssetType
from model.scene import Axis, Model, Rotation, Scene
from model.serialization import from_serializable, to_serializable
from model.simulation_settings import Polarization, SimulationSettings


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


CLASS_REGISTRY = {
    "Project": Project,
    "Asset": Asset,
    "Scene": Scene,
    "SimulationSettings": SimulationSettings,
    "Model": Model,
    "Rotation": Rotation,
    "Axis": Axis,
    "AssetType": AssetType,
    "Polarization": Polarization,
}


def save_project(project: Project, path: str | Path) -> None:
    path = Path(path)

    data = to_serializable(project)

    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_project(path: str | Path) -> Project:
    path = Path(path)

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    project = from_serializable(data, CLASS_REGISTRY)
    set_project(project)
    return project
