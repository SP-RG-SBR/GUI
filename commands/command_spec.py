from dataclasses import dataclass, field

from commands.handlers.base_handler import CommandHandler


@dataclass
class CommandArgument:
    name: str
    help: str = ""
    c_type: type = str
    choices: list | None = None
    nargs: str | None = None
    default: any = None


@dataclass
class CommandSpec:
    name: str
    help: str
    command_handler: CommandHandler
    aliases: list[str] = field(default_factory=list)
    arguments: list[CommandArgument] = field(default_factory=list)
