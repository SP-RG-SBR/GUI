from __future__ import annotations

import argparse
import contextlib
import io
import shlex
from typing import Callable

from commands.command_spec import CommandSpec
from commands.commands import COMMANDS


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
                }

                if arg.choices is not None:
                    kwargs["choices"] = arg.choices

                if arg.nargs is not None:
                    kwargs["nargs"] = arg.nargs

                subparser.add_argument(arg.name, **kwargs)

            self._handlers[cmd.name] = cmd.do_handler
            for alias in cmd.aliases:
                self._handlers[alias] = cmd.do_handler

    def process_command(self, cmd_line: str) -> str:
        try:
            args_list = shlex.split(cmd_line)
        except ValueError as exc:
            return f"Error: {exc}"

        if not args_list:
            return ""

        output_buffer = io.StringIO()

        with (
            contextlib.redirect_stdout(output_buffer),
            contextlib.redirect_stderr(output_buffer),
        ):
            try:
                args = self.parser.parse_args(args_list)

                handler = self._handlers.get(args.command)
                if handler is None:
                    return f"Unknown command: {args.command}"

                result = handler(args)
                return "" if result is None else str(result)

            except SystemExit:
                return output_buffer.getvalue().strip()
