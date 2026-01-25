from dataclasses import dataclass, field
from typing import Callable


@dataclass
class CommandArgument:
    name: str
    help: str = ""
    c_type: type = str
    choices: list | None = None
    nargs: str | None = None


@dataclass
class CommandSpec:
    name: str
    help: str
    do_handler: Callable
    undo_handler: Callable
    aliases: list[str] = field(default_factory=list)
    arguments: list[CommandArgument] = field(default_factory=list)
