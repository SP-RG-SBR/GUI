from pathlib import Path

from commands.handlers.base_handler import CommandHandler
from model.project import get_project


class ClearHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (True, "__CLEAR__")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class PrintWorkingDirHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        project = get_project()
        return (
            True,
            Path(project.project_dir)
            .joinpath(project.current_dir)
            .resolve()
            .as_posix(),
        )

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class HelpHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
