def do_shift_handler(args):
    return f"shifted model {args.model} by x={args.x}m, y={args.y}m, z={args.z}m"


def undo_shift_handler(args):
    return f"shifted model {args.model} by x={args.x}m, y={args.y}m, z={args.z}m"


def do_rotate_handler(args):
    return f"rotated model {args.model} by x={args.x}deg, y={args.y}deg, z={args.z}deg"


def undo_rotate_handler(args):
    return f"rotated model {args.model} by x={args.x}deg, y={args.y}deg, z={args.z}deg"
