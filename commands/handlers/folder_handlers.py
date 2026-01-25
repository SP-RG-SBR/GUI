from argparse import Namespace
from pathlib import Path

from commands.handlers.base_handler import CommandHandler
from model.project import get_project


class AddFolderHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RemoveFolderHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RenameFolderHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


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
