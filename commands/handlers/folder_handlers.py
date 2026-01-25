from argparse import Namespace
from pathlib import Path

from commands.handlers.base_handler import CommandHandler
from model.project import get_project


class AddFolderHandler(CommandHandler):
    def __init__(self, args: Namespace) -> None:
        self.folder_path = getattr(args, "folder_path", None)
        self.created = False

    def do(self) -> tuple[bool, str]:
        if not self.folder_path:
            return False, "'add_folder' requires a folder path argument."

        project = get_project()
        target_dir = (
            Path(project.project_dir) / project.current_dir / self.folder_path
        ).resolve()

        try:
            target_dir.relative_to(Path(project.project_dir) / "Assets")
        except ValueError:
            return False, f"'{self.folder_path}' is outside the project Assets folder."

        if target_dir.exists():
            return False, f"Folder '{self.folder_path}' already exists."

        try:
            target_dir.mkdir(parents=True, exist_ok=False)
            self.created = True
        except Exception as e:
            return False, f"Failed to create folder '{self.folder_path}': {e}"

        return True, f"Folder '{self.folder_path}' created successfully."

    def undo(self) -> tuple[bool, str]:
        if not self.created:
            return False, "Nothing to undo."

        project = get_project()
        target_dir = (
            Path(project.project_dir) / project.current_dir / self.folder_path
        ).resolve()

        if target_dir.exists() and target_dir.is_dir():
            try:
                target_dir.rmdir()
                self.created = False
                return True, f"Folder '{self.folder_path}' removed."
            except Exception as e:
                return (
                    False,
                    f"Failed to undo folder creation '{self.folder_path}': {e}",
                )

        return False, f"Folder '{self.folder_path}' does not exist."


class RemoveFolderHandler(CommandHandler):
    def __init__(self, args: Namespace) -> None:
        self.folder_path = getattr(args, "folder_path", None)

    def do(self) -> tuple[bool, str]:
        if not self.folder_path:
            return False, "'remove_folder' requires a folder path argument."

        project = get_project()
        target_dir = (
            Path(project.project_dir) / project.current_dir / self.folder_path
        ).resolve()

        try:
            target_dir.relative_to(Path(project.project_dir) / "Assets")
        except ValueError:
            return False, f"'{self.folder_path}' is outside the project Assets folder."

        if not target_dir.exists() or not target_dir.is_dir():
            return False, f"Folder '{self.folder_path}' does not exist."

        try:
            target_dir.rmdir()
            return True, f"Folder '{self.folder_path}' removed successfully."
        except Exception as e:
            return False, f"Failed to remove folder '{self.folder_path}': {e}"

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RenameFolderHandler(CommandHandler):
    def __init__(self, args: Namespace) -> None:
        self.old_name = getattr(args, "folder_path", None)
        self.new_name = getattr(args, "new_name", None)

    def do(self) -> tuple[bool, str]:
        if not self.old_name or not self.new_name:
            return False, "'rename_folder' requires old and new folder names."

        project = get_project()
        old_dir = (
            Path(project.project_dir) / project.current_dir / self.old_name
        ).resolve()
        new_dir = (
            Path(project.project_dir) / project.current_dir / self.new_name
        ).resolve()

        try:
            old_dir.relative_to(Path(project.project_dir) / "Assets")
            new_dir.relative_to(Path(project.project_dir) / "Assets")
        except ValueError:
            return False, "Folder rename must be inside the project Assets folder."

        if not old_dir.exists() or not old_dir.is_dir():
            return False, f"Folder '{self.old_name}' does not exist."

        if new_dir.exists():
            return False, f"Folder '{self.new_name}' already exists."

        try:
            old_dir.rename(new_dir)
        except Exception as e:
            return (
                False,
                f"Failed to rename folder '{self.old_name}' to '{self.new_name}': {e}",
            )

        return True, f"Folder '{self.old_name}' renamed to '{self.new_name}'."

    def undo(self) -> tuple[bool, str]:
        if not self.old_name or not self.new_name:
            return False, "Nothing to undo."

        project = get_project()
        old_dir = (
            Path(project.project_dir) / project.current_dir / self.old_name
        ).resolve()
        new_dir = (
            Path(project.project_dir) / project.current_dir / self.new_name
        ).resolve()

        if not new_dir.exists() or not new_dir.is_dir():
            return False, f"Cannot undo: '{self.new_name}' does not exist."

        try:
            new_dir.rename(old_dir)
        except Exception as e:
            return (
                False,
                f"Failed to undo rename '{self.new_name}' -> '{self.old_name}': {e}",
            )

        return True, f"Undo: folder renamed back to '{self.old_name}'."


class ChangeFolderHandler(CommandHandler):
    def __init__(self, args: Namespace) -> None:
        self.folder_path = getattr(args, "folder_path", None)
        self.old_dir = get_project().current_dir

    def do(self) -> tuple[bool, str]:
        if not self.folder_path:
            return False, "'change_folder' requires a folder path argument."

        project = get_project()
        target_dir = (
            Path(project.project_dir)
            .joinpath(project.current_dir, self.folder_path)
            .resolve()
        )

        print(print(target_dir))

        try:
            target_dir.relative_to(Path(project.project_dir).joinpath("Assets"))
        except ValueError:
            return (
                False,
                f"'{self.folder_path}' is outside the project Assets folder.",
            )

        if not target_dir.exists():
            return False, f"folder '{self.folder_path}' does not exist."

        if not target_dir.is_dir():
            return False, f"'{self.folder_path}' is not a directory."

        project.current_dir = str(target_dir.relative_to(Path(project.project_dir)))
        return (
            True,
            f"Current directory set to '{target_dir.relative_to(Path(project.project_dir))}'",
        )

    def undo(self) -> tuple[bool, str]:
        temp = self.old_dir
        self.old_dir = self.folder_path
        self.folder_path = temp
        self.do()


class ListFolderHandler(CommandHandler):
    def __init__(self, args: Namespace) -> None:
        self.folder_path = getattr(args, "folder_path", None)

    def do(self) -> tuple[bool, str]:
        project = get_project()
        current_dir = Path(project.project_dir) / project.current_dir

        if self.folder_path is not None:
            current_dir = current_dir / self.folder_path

        if not current_dir.exists() or not current_dir.is_dir():
            return False, f"Current directory '{project.current_dir}' does not exist."

        folders = sorted([f.name for f in current_dir.iterdir() if f.is_dir()])
        files = sorted([f.name for f in current_dir.iterdir() if f.is_file()])

        if not folders and not files:
            return True, "(empty)"

        lines = []
        if folders:
            lines.append("Folders:")
            for f in folders:
                lines.append(f"  {f}")

        if files:
            lines.append("Files:")
            for f in files:
                lines.append(f"  {f}")

        pretty_output = "\n".join(lines)
        return True, pretty_output

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
