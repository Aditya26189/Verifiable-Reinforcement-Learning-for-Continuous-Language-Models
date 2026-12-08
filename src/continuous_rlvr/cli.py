"""Command line entry point."""

import argparse
import json
from pathlib import Path

from .codec import write_json
from .provenance import local_inputs, preflight


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="crl", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="inspect environment without loading a model")
    doctor.add_argument("--out", type=Path)
    inventory = commands.add_parser("inventory", help="hash files in an input directory")
    inventory.add_argument("--inputs", type=Path, required=True)
    inventory.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = preflight() if args.command == "doctor" else local_inputs(args.inputs)
        if args.out:
            write_json(args.out, result)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as error:
        parser.exit(2, f"crl: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
