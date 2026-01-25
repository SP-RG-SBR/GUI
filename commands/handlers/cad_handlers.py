from commands.handlers.base_handler import CommandHandler


class ShiftHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RotateHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class ScaleHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
