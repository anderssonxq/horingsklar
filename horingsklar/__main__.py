"""python -m horingsklar run|verify"""
import argparse
import json
import sys
from pathlib import Path

from .common import Failure, StopControl
from .pipeline import run
from .verify import verify


def main(argv=None):
    parser = argparse.ArgumentParser(description="Høringsklar: offline norske kontrollutkast")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("run")
    create.add_argument("packet", type=Path)
    create.add_argument("--clock", required=True, help="ISO 8601 reference datetime with offset")
    create.add_argument("--out", type=Path, default=Path("runs"))
    create.add_argument("--stop-file", type=Path)
    check = commands.add_parser("verify")
    check.add_argument("directory", type=Path)
    check.add_argument("--stop-file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "run":
            directory, status, code = run(args.packet, args.out, args.clock, StopControl(args.stop_file))
            print(json.dumps({"directory": str(directory), "status": status, "failure_code": code}, ensure_ascii=True))
            return 2 if status == "rejected" else 0
        print(json.dumps(verify(args.directory, StopControl(args.stop_file)), ensure_ascii=True))
        return 0
    except Failure as exc:
        print(json.dumps({"verified": False, "code": str(exc)}))
        return 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print(json.dumps({"verified": False, "code": "artifact_or_output_error"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
