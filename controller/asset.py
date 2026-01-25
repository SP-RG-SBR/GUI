from pathlib import Path
from uuid import uuid5

from model.asset import Asset, AssetType
from model.project import Project


def add_asset(
    project: Project, file_path: Path, relative_path: Path
) -> tuple[bool, str]:
    if not file_path.exists():
        return (False, f"Error: File {file_path.as_posix()} does not exist")
    if not relative_path.parent.exists():
        return (
            False,
            f"Error: Directory {relative_path.parent.relative_to(Path(project.project_dir)).as_posix()} does not exist in the project",
        )

    asset = Asset(
        uuid=str(uuid5()),
        name=file_path.name,
        file_path=file_path.as_posix(),
        asset_type=AssetType.CAD,
        is_favorite=False,
    )

    project.assets.append(asset)
