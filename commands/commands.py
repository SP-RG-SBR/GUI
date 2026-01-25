from commands.command_spec import CommandArgument, CommandSpec
from commands.handlers import (
    do_rotate_handler,
    do_shift_handler,
    undo_rotate_handler,
    undo_shift_handler,
)

COMMANDS = [
    CommandSpec(
        name="shift",
        help="Shift a model by meters",
        do_handler=do_shift_handler,
        undo_handler=undo_shift_handler,
        arguments=[
            CommandArgument("model", help="Model name"),
            CommandArgument("x_label", choices=["x"]),
            CommandArgument("x", c_type=float),
            CommandArgument("y_label", choices=["y"]),
            CommandArgument("y", c_type=float),
            CommandArgument("z_label", choices=["z"]),
            CommandArgument("z", c_type=float),
        ],
    ),
    CommandSpec(
        name="rotate",
        help="Rotate a model by degrees",
        do_handler=do_rotate_handler,
        undo_handler=undo_rotate_handler,
        arguments=[
            CommandArgument("model"),
            CommandArgument("x_label", choices=["x"]),
            CommandArgument("x", c_type=float),
            CommandArgument("y_label", choices=["y"]),
            CommandArgument("y", c_type=float),
            CommandArgument("z_label", choices=["z"]),
            CommandArgument("z", c_type=float),
        ],
    ),
]
