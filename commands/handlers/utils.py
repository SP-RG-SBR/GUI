from pathlib import Path

from model.asset import AssetType
from model.project import Project, get_project

ASSETS_ROOT_NAME = "Assets"


def _assets_root(project: Project):
    return Path(project.project_dir) / ASSETS_ROOT_NAME


def _current_dir_path(project: Project):
    return Path(project.project_dir) / project.current_dir


def _ensure_inside_assets(project: Project, path: Path) -> None:
    path.relative_to(_assets_root(project))


def _infer_asset_type(path: Path) -> AssetType:
    return AssetType.CAD


def find_asset_in_current_dir(project, name: str):
    project = get_project()

    current_dir = _current_dir_path(project).resolve()

    for asset in project.assets:
        asset_path = (Path(project.project_dir) / asset.file_path).resolve()

        if asset.name == name and asset_path.parent.resolve() == current_dir:
            return asset

    return None
