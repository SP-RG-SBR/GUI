from __future__ import annotations

import argparse
import contextlib
import io
import shlex
from typing import Callable

from commands.command_spec import CommandSpec
from commands.commands import COMMANDS
from commands.handlers.base_handler import CommandHandler


class CommandController:
    def __init__(self) -> None:
        self.parser = argparse.ArgumentParser(
            prog="SBR",
            description="SBR Simulation Terminal",
            add_help=False,
        )

        self.subparsers = self.parser.add_subparsers(
            dest="command",
            metavar="<command>",
        )

        self._handlers: dict[str, Callable] = {}

        self._register_commands(COMMANDS)

    def _register_commands(self, commands: list[CommandSpec]) -> None:
        for cmd in commands:
            subparser = self.subparsers.add_parser(
                cmd.name,
                help=cmd.help,
                aliases=cmd.aliases,
                add_help=True,
            )

            for arg in cmd.arguments:
                kwargs: dict = {
                    "help": arg.help,
                    "type": arg.c_type,
                    "default": arg.default,
                }

                if arg.choices is not None:
                    kwargs["choices"] = arg.choices

                if arg.nargs is not None:
                    kwargs["nargs"] = arg.nargs

                subparser.add_argument(arg.name, **kwargs)

            self._handlers[cmd.name] = cmd.command_handler
            for alias in cmd.aliases:
                self._handlers[alias] = cmd.command_handler

    def process_command(self, cmd_line: str) -> tuple[bool, str]:
        try:
            args_list = shlex.split(cmd_line)
        except ValueError as exc:
            return False, f"Error parsing command: {exc}"

        if not args_list:
            return False, ""

        output_buffer = io.StringIO()

        with (
            contextlib.redirect_stdout(output_buffer),
            contextlib.redirect_stderr(output_buffer),
        ):
            try:
                args = self.parser.parse_args(args_list)

                handler_class = self._handlers.get(args.command)
                if handler_class is None:
                    return False, f"Unknown command: {args.command}"

                # Run handler
                handler_instance: CommandHandler = handler_class(args)
                return handler_instance.do()

            except SystemExit:
                usage_text = output_buffer.getvalue().strip()
                if not usage_text:
                    usage_text = "Invalid command usage"
                return (False, usage_text)
