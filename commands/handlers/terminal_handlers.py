from commands.handlers.base_handler import CommandHandler


class ClearHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (True, "__CLEAR__")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class HelpHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
