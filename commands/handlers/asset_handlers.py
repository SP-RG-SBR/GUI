import shutil
import uuid
from pathlib import Path

from commands.handlers.base_handler import CommandHandler
from model.asset import Asset, AssetType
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


class AddAssetHandler(CommandHandler):
    def __init__(self, args):
        self.model_path = Path(args.model_path).expanduser().resolve()
        self.import_path = getattr(args, "import_path", None)
        self.created_asset = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        if not self.model_path.exists() or not self.model_path.is_file():
            return False, f"Asset file '{self.model_path}' does not exist."

        dest_dir = _current_dir_path(project)
        if self.import_path:
            dest_dir = dest_dir / self.import_path

        dest_dir = dest_dir.resolve()

        try:
            _ensure_inside_assets(project, dest_dir)
        except ValueError:
            return False, "Import path is outside the Assets directory."

        dest_dir.mkdir(parents=True, exist_ok=True)

        dest_file = dest_dir / self.model_path.name
        if dest_file.exists():
            return False, f"Asset '{dest_file.name}' already exists."

        shutil.copy2(self.model_path, dest_file)

        asset = Asset(
            uuid=str(uuid.uuid4()),
            name=dest_file.stem,
            file_path=str(dest_file.relative_to(project.project_dir)),
            asset_type=_infer_asset_type(dest_file),
        )

        project.assets.append(asset)
        self.created_asset = asset

        return True, f"Asset '{asset.name}' added."

    def undo(self) -> tuple[bool, str]:
        if not self.created_asset:
            return False, "Nothing to undo."

        project = get_project()
        asset_path = Path(project.project_dir) / self.created_asset.file_path

        if asset_path.exists():
            asset_path.unlink()

        project.assets.remove(self.created_asset)
        return True, f"Asset '{self.created_asset.name}' removed."


class RemoveAssetHandler(CommandHandler):
    def __init__(self, args):
        self.model_name = args.model_name
        self.removed_asset = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        asset = next((a for a in project.assets if a.name == self.model_name), None)
        if not asset:
            return False, f"Asset '{self.model_name}' not found."

        asset_path = Path(project.project_dir) / asset.file_path
        if asset_path.exists():
            asset_path.unlink()

        project.assets.remove(asset)
        self.removed_asset = asset

        return True, f"Asset '{self.model_name}' removed."

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class MoveAssetHandler(CommandHandler):
    def __init__(self, args):
        self.model_name = args.model_name
        self.destination = args.destination
        self.old_path = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        asset = next((a for a in project.assets if a.name == self.model_name), None)
        if not asset:
            return False, f"Asset '{self.model_name}' not found."

        src_path = Path(project.project_dir) / asset.file_path
        dest_dir = (_current_dir_path(project) / self.destination).resolve()

        try:
            _ensure_inside_assets(project, dest_dir)
        except ValueError:
            return False, "Destination is outside Assets directory."

        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / src_path.name

        if dest_path.exists():
            return False, "Destination already contains a file with this name."

        shutil.move(src_path, dest_path)

        self.old_path = asset.file_path
        asset.file_path = str(dest_path.relative_to(project.project_dir))

        return True, f"Asset '{asset.name}' moved."

    def undo(self) -> tuple[bool, str]:
        if not self.old_path:
            return False, "Nothing to undo."

        project = get_project()
        asset = next(a for a in project.assets if a.file_path != self.old_path)

        current_path = Path(project.project_dir) / asset.file_path
        original_path = Path(project.project_dir) / self.old_path

        original_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(current_path, original_path)

        asset.file_path = self.old_path
        return True, f"Asset '{asset.name}' moved back."


class RenameAssetHandler(CommandHandler):
    def __init__(self, args):
        self.model_name = args.model_name
        self.new_name = args.new_name
        self.old_name = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        asset = next((a for a in project.assets if a.name == self.model_name), None)
        if not asset:
            return False, f"Asset '{self.model_name}' not found."

        if any(a.name == self.new_name for a in project.assets):
            return False, f"Asset '{self.new_name}' already exists."

        asset_path = Path(project.project_dir) / asset.file_path
        new_path = asset_path.with_name(self.new_name + asset_path.suffix)

        asset_path.rename(new_path)

        self.old_name = asset.name
        asset.name = self.new_name
        asset.file_path = str(new_path.relative_to(project.project_dir))

        return True, f"Asset renamed to '{self.new_name}'."

    def undo(self) -> tuple[bool, str]:
        if not self.old_name:
            return False, "Nothing to undo."

        project = get_project()
        asset = next(a for a in project.assets if a.name == self.new_name)

        asset_path = Path(project.project_dir) / asset.file_path
        old_path = asset_path.with_name(self.old_name + asset_path.suffix)

        asset_path.rename(old_path)

        asset.name = self.old_name
        asset.file_path = str(old_path.relative_to(project.project_dir))

        return True, f"Asset renamed back to '{self.old_name}'."
