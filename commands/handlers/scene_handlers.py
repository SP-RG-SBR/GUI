import uuid

from commands.handlers.base_handler import CommandHandler
from commands.handlers.utils import find_asset_in_current_dir
from model.project import get_project
from model.scene import Model


class AddModelHandler(CommandHandler):
    def __init__(self, args):
        self.asset_name = args.asset_name
        self.translation = getattr(args, "translation", (0.0, 0.0, 0.0))
        self.rotation = getattr(args, "rotation", [])
        self.scale = getattr(args, "scale", (1.0, 1.0, 1.0))
        self.created_model: Model | None = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        asset = find_asset_in_current_dir(project, self.asset_name)
        if not asset:
            return False, f"Asset '{self.asset_name}' not found in current directory."

        model = Model(
            uuid=str(uuid.uuid4()),
            name=asset.name,
            asset=asset,
            translation=self.translation,
            rotations=self.rotation,
            scale=self.scale,
        )

        project.scene.models.append(model)
        self.created_model = model

        return True, f"Model '{model.name}' added to scene."

    def undo(self) -> tuple[bool, str]:
        if not self.created_model:
            return False, "Nothing to undo."

        project = get_project()
        if self.created_model in project.scene.models:
            project.scene.models.remove(self.created_model)
            return True, f"Model '{self.created_model.name}' removed from scene."
        return False, "Model already removed."


class RemoveModelHandler(CommandHandler):
    def __init__(self, args):
        self.model_uuid = getattr(args, "model_uuid", None)
        self.removed_model: Model | None = None

    def do(self) -> tuple[bool, str]:
        project = get_project()

        model = next(
            (m for m in project.scene.models if m.uuid == self.model_uuid), None
        )
        if not model:
            return False, f"Model with UUID '{self.model_uuid}' not found in scene."

        project.scene.models.remove(model)
        self.removed_model = model

        return True, f"Model '{model.name}' removed from scene."

    def undo(self) -> tuple[bool, str]:
        if not self.removed_model:
            return False, "Nothing to undo."

        project = get_project()
        project.scene.models.append(self.removed_model)
        return True, f"Model '{self.removed_model.name}' restored to scene."
