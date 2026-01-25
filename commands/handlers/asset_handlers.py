from commands.handlers.base_handler import CommandHandler


class AddAssetHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RemoveAssetHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class MoveAssetHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class RenameAssetHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        return (False, "Not Implemented")

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
