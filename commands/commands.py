from commands.command_spec import CommandArgument, CommandSpec
from commands.handlers.asset_handlers import (
    AddAssetHandler,
    MoveAssetHandler,
    RemoveAssetHandler,
    RenameAssetHandler,
)
from commands.handlers.cad_handlers import (
    RotateHandler,
    ScaleHandler,
    ShiftHandler,
)
from commands.handlers.favorite_handlers import (
    AddFavoriteHandler,
    RemoveFavoriteHandler,
)
from commands.handlers.folder_handlers import (
    AddFolderHandler,
    ChangeFolderHandler,
    ListFolderHandler,
    RemoveFolderHandler,
    RenameFolderHandler,
)
from commands.handlers.project_handlers import (
    NewProjectHandler,
    OpenProjectHandler,
    SaveProjectHandler,
)
from commands.handlers.scene_handlers import AddModelHandler, RemoveModelHandler
from commands.handlers.simulation_handlers import StartSimulationHandler
from commands.handlers.terminal_handlers import (
    ClearHandler,
    HelpHandler,
    PrintWorkingDirHandler,
)

COMMANDS = [
    CommandSpec(
        name="shift",
        help="Translate a model along one or more axes",
        command_handler=ShiftHandler,
        arguments=[
            CommandArgument(name="model_name", help="Name of the model to shift"),
            CommandArgument(name="--x", help="Shift along X axis", c_type=float),
            CommandArgument(name="--y", help="Shift along Y axis", c_type=float),
            CommandArgument(name="--z", help="Shift along Z axis", c_type=float),
        ],
    ),
    CommandSpec(
        name="rotate",
        help="Rotate a model along one or more axes (degrees)",
        command_handler=RotateHandler,
        arguments=[
            CommandArgument(name="model_name", help="Name of the model to rotate"),
            CommandArgument(name="--x", help="Rotation about X axis", c_type=float),
            CommandArgument(name="--y", help="Rotation about Y axis", c_type=float),
            CommandArgument(name="--z", help="Rotation about Z axis", c_type=float),
        ],
    ),
    CommandSpec(
        name="scale",
        help="Scale a model along one or more axes",
        command_handler=ScaleHandler,
        arguments=[
            CommandArgument(name="model_name", help="Name of the model to scale"),
            CommandArgument(name="--x", help="Scale factor for X axis", c_type=float),
            CommandArgument(name="--y", help="Scale factor for Y axis", c_type=float),
            CommandArgument(name="--z", help="Scale factor for Z axis", c_type=float),
        ],
    ),
    CommandSpec(
        name="add_asset",
        help="Add a new asset to the project",
        command_handler=AddAssetHandler,
        aliases=["rmasset"],
        arguments=[
            CommandArgument(name="model_path", help="Path to the asset file"),
            CommandArgument(
                name="--import_path",
                help="Optional destination path in project",
                c_type=str,
            ),
        ],
    ),
    CommandSpec(
        name="remove_asset",
        help="Remove an asset from the project",
        command_handler=RemoveAssetHandler,
        arguments=[
            CommandArgument(name="model_name", help="Name of the asset to remove"),
        ],
    ),
    CommandSpec(
        name="move_asset",
        help="Move an asset to a different folder",
        command_handler=MoveAssetHandler,
        aliases=["mv"],
        arguments=[
            CommandArgument(name="model_name", help="Name of the asset to move"),
            CommandArgument(name="destination", help="Target folder path"),
        ],
    ),
    CommandSpec(
        name="rename_asset",
        help="Rename an asset",
        command_handler=RenameAssetHandler,
        arguments=[
            CommandArgument(name="model_name", help="Current asset name"),
            CommandArgument(name="new_name", help="New asset name"),
        ],
    ),
    CommandSpec(
        name="add_folder",
        help="Create a new folder",
        command_handler=AddFolderHandler,
        aliases=["mkdir"],
        arguments=[
            CommandArgument(name="folder_path", help="Path of folder to create"),
        ],
    ),
    CommandSpec(
        name="remove_folder",
        help="Remove a folder",
        command_handler=RemoveFolderHandler,
        aliases=["rmdir"],
        arguments=[
            CommandArgument(name="folder_path", help="Path of folder to remove"),
        ],
    ),
    CommandSpec(
        name="rename_folder",
        help="Rename a folder",
        command_handler=RenameFolderHandler,
        arguments=[
            CommandArgument(name="folder_path", help="Existing folder path"),
            CommandArgument(name="new_name", help="New folder name"),
        ],
    ),
    CommandSpec(
        name="change_folder",
        help="Change the current working folder",
        command_handler=ChangeFolderHandler,
        aliases=["cd"],
        arguments=[
            CommandArgument(
                name="folder_path", help="Target folder path (relative or absolute)"
            ),
        ],
    ),
    CommandSpec(
        name="list_folder",
        help="List contents of a folder",
        command_handler=ListFolderHandler,
        aliases=["ls"],
        arguments=[
            CommandArgument(
                name="folder_path",
                help="Folder path to list (defaults to current folder)",
                default=".",
                nargs="?",
            ),
        ],
    ),
    CommandSpec(
        name="add_favorite",
        help="Add an asset or folder to favorites",
        command_handler=AddFavoriteHandler,
        arguments=[
            CommandArgument(name="target", help="Asset or folder to favorite"),
        ],
    ),
    CommandSpec(
        name="remove_favorite",
        help="Remove an item from favorites",
        command_handler=RemoveFavoriteHandler,
        arguments=[
            CommandArgument(name="target", help="Asset or folder to unfavorite"),
        ],
    ),
    CommandSpec(
        name="clear",
        help="Clear the terminal screen",
        command_handler=ClearHandler,
        aliases=["cls"],
        arguments=[],
    ),
    CommandSpec(
        name="help",
        help="Show available commands or detailed help for a command",
        command_handler=HelpHandler,
        arguments=[
            CommandArgument(name="command", help="Command name to get help for"),
        ],
    ),
    CommandSpec(
        name="start_simulation",
        help="Start a simulation",
        command_handler=StartSimulationHandler,
        aliases=["sim"],
        arguments=[
            CommandArgument(name="scene_id", help="ID of the scene to simulate"),
            CommandArgument(
                name="azimuth",
                help="Azimuth angle for the simulation in degrees",
                c_type=float,
            ),
            CommandArgument(
                name="elevation",
                help="Elevation angle for the simulation in degrees",
                c_type=float,
            ),
            CommandArgument(
                name="frequency",
                help="Frequency of the simulation in GHz",
                c_type=float,
            ),
            CommandArgument(
                name="--rays_per_wavelength",
                help="Rays per wavelength for the simulation (default: 3)",
                c_type=int,
                default=3,
            ),
            CommandArgument(
                name="--max_bounces",
                help="Maximum number of bounces for the simulation (default: 3)",
                c_type=int,
                default=3,
            ),
        ],
    ),
    CommandSpec(
        name="print_working_dir",
        help="Print the current working directory within the project",
        command_handler=PrintWorkingDirHandler,
        aliases=["pwd", "dir"],
        arguments=[],
    ),
    CommandSpec(
        name="add_model",
        help="Add an instance of an asset as a model to the scene",
        command_handler=AddModelHandler,
        arguments=[
            CommandArgument(
                name="asset_name",
                help="Name of the asset in the current folder to instantiate",
            ),
            CommandArgument(
                name="--translation",
                help="Translation of the model as X Y Z",
                c_type=float,
                nargs=3,
                default=(0.0, 0.0, 0.0),
            ),
            CommandArgument(
                name="--scale",
                help="Scale of the model as X Y Z",
                c_type=float,
                nargs=3,
                default=(1.0, 1.0, 1.0),
            ),
        ],
    ),
    CommandSpec(
        name="remove_model",
        help="Remove a model from the scene by UUID",
        command_handler=RemoveModelHandler,
        arguments=[
            CommandArgument(
                name="model_uuid",
                help="UUID of the model to remove",
            ),
        ],
    ),
    CommandSpec(
        name="new_project",
        help="Create a new project at the specified directory",
        command_handler=NewProjectHandler,
        aliases=["project_new"],
        arguments=[
            CommandArgument(
                name="path",
                help="Directory path where the new project will be created",
            ),
        ],
    ),
    CommandSpec(
        name="open_project",
        help="Open an existing project directory",
        command_handler=OpenProjectHandler,
        aliases=["project_open"],
        arguments=[
            CommandArgument(
                name="path",
                help="Path to an existing project directory",
            ),
        ],
    ),
    CommandSpec(
        name="save_project",
        help="Save the current project (optionally as a new file)",
        command_handler=SaveProjectHandler,
        aliases=["save"],
        arguments=[
            CommandArgument(
                name="path",
                help="Optional path for save-as",
                nargs="?",
                default=None,
            ),
        ],
    ),
]
