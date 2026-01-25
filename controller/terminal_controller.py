import argparse
import shlex
import io
import contextlib


class TerminalController:
    def __init__(self):
        self.parser = argparse.ArgumentParser(prog="SBR", description="SBR Simulation Terminal", add_help=False)
        self.subparsers = self.parser.add_subparsers(dest="command", help="Available commands")

        # help command
        help_parser = self.subparsers.add_parser("help", help="Show help message for commands")
        help_parser.add_argument("cmd", nargs="?", help="Specific command to show help for")

        # clear command
        self.subparsers.add_parser(
            "clear",
            aliases=["cls"],
            help="Clear the terminal (alias: cls)"
        )

        # shift command
        shift_parser = self.subparsers.add_parser("shift", help="Shift a model by meters")
        shift_parser.add_argument("model", help="Name of the model to shift")
        shift_parser.add_argument("x_label", choices=["x"], help="'x' label")
        shift_parser.add_argument("x", type=float, help="X offset in meters")
        shift_parser.add_argument("y_label", choices=["y"], help="'y' label")
        shift_parser.add_argument("y", type=float, help="Y offset in meters")
        shift_parser.add_argument("z_label", choices=["z"], help="'z' label")
        shift_parser.add_argument("z", type=float, help="Z offset in meters")

        # rotate command
        rotate_parser = self.subparsers.add_parser("rotate", help="Rotate a model by degrees")
        rotate_parser.add_argument("model", help="Name of the model to rotate")
        rotate_parser.add_argument("x_label", choices=["x"], help="'x' label")
        rotate_parser.add_argument("x", type=float, help="X rotation in degrees")
        rotate_parser.add_argument("y_label", choices=["y"], help="'y' label")
        rotate_parser.add_argument("y", type=float, help="Y rotation in degrees")
        rotate_parser.add_argument("z_label", choices=["z"], help="'z' label")
        rotate_parser.add_argument("z", type=float, help="Z rotation in degrees")

        # import_mesh command
        import_mesh_parser = self.subparsers.add_parser("import_mesh", help="Import a mesh file into a scene")
        import_mesh_parser.add_argument("scene_id", help="ID of the scene")
        import_mesh_parser.add_argument("file_path", help="Path to the mesh file")

        # new_scene command
        self.subparsers.add_parser("new_scene", help="Create a new simulation scene")

        # simulate command
        simulate_parser = self.subparsers.add_parser("simulate", help="Start simulation for a scene")
        simulate_parser.add_argument("scene_id", help="ID of the scene to simulate")

    def process_command(self, cmd_line: str):
        try:
            # Handle shlex value error if odd quotes
            args_list = shlex.split(cmd_line)
        except ValueError as e:
            return f"Error: {str(e)}"

        if not args_list:
            return ""

        # Handle "help" manually to make it more terminal-friendly
        if args_list[0] == "help":
            if len(args_list) > 1:
                return self.get_help(args_list[1])
            return self.get_help()

        # Custom help flag handling
        if "--help" in args_list or "-h" in args_list:
            cmd = args_list[0]
            return self.get_help(cmd)

        # Buffer for output
        f = io.StringIO()
        with contextlib.redirect_stdout(f), contextlib.redirect_stderr(f):
            try:
                # We need to handle potential parsing issues without sys.exit
                args, unknown = self.parser.parse_known_args(args_list)
                
                if unknown:
                    # If there are unknown args, try full parse to trigger standard error reporting
                    self.parser.parse_args(args_list)

                if args.command in ["clear", "cls"]:
                    return "__CLEAR__"
                
                if args.command == "shift":
                    return f"shifted model {args.model} by x={args.x}m, y={args.y}m, z={args.z}m"
                
                if args.command == "rotate":
                    return f"rotated model {args.model} by x={args.x}deg, y={args.y}deg, z={args.z}deg"
                
                if args.command == "import_mesh":
                    return f"imported {args.file_path} into scene {args.scene_id}"
                
                if args.command == "new_scene":
                    import uuid
                    scene_id = str(uuid.uuid4())[:8]
                    return f"new scene created {scene_id}"
                
                if args.command == "simulate":
                    return f"simulating scene {args.scene_id}"
                
                return f"Command executed: {args.command}"
            except SystemExit:
                # argparse calls sys.exit() on error or help
                return f.getvalue().strip()
            except Exception as e:
                return f"Error: {str(e)}"

    def get_help(self, cmd=None):
        if not cmd:
            return self.parser.format_help()
        
        # Find the subparser for the command
        subparser_actions = [
            action for action in self.parser._actions 
            if isinstance(action, argparse._SubParsersAction)
        ]
        
        for action in subparser_actions:
            if cmd in action.choices:
                return action.choices[cmd].format_help()
        
        return f"Unknown command: {cmd}"
