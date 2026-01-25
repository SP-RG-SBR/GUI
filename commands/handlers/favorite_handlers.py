from commands.handlers.base_handler import CommandHandler
from commands.handlers.utils import find_asset_in_current_dir
from model.project import get_project


class AddFavoriteHandler(CommandHandler):
    def __init__(self, args):
        self.target = args.target
        self._previous_state: bool | None = None

    def do(self) -> tuple[bool, str]:
        asset = find_asset_in_current_dir(get_project(), self.target)
        if not asset:
            return (False, f"Asset '{self.target}' not found in current directory.")

        self._previous_state = asset.is_favorite
        asset.is_favorite = True

        return True, f"Asset '{asset.name}' added to favorites."

    def undo(self) -> tuple[bool, str]:
        if self._previous_state is None:
            return False, "Nothing to undo."

        asset = find_asset_in_current_dir(get_project(), self.target)
        if not asset:
            return False, "Asset no longer exists."

        asset.is_favorite = self._previous_state
        return True, f"Asset '{asset.name}' favorite reverted."


class RemoveFavoriteHandler(CommandHandler):
    def __init__(self, args):
        self.target = args.target
        self._previous_state: bool | None = None

    def do(self) -> tuple[bool, str]:
        asset = find_asset_in_current_dir(get_project(), self.target)
        if not asset:
            return (False, f"Asset '{self.target}' not found in current directory.")

        self._previous_state = asset.is_favorite
        asset.is_favorite = False

        return True, f"Asset '{asset.name}' removed from favorites."

    def undo(self) -> tuple[bool, str]:
        if self._previous_state is None:
            return False, "Nothing to undo."

        asset = find_asset_in_current_dir(get_project(), self.target)
        if not asset:
            return False, "Asset no longer exists."

        asset.is_favorite = self._previous_state
        return True, f"Asset '{asset.name}' favorite reverted."
