"""CLI reads only stdin or one explicitly requested regular local file."""
import argparse
import json
import stat
import sys
from pathlib import Path

from .core import Assessment, ChangeRequest, InputError, MAX_INPUT_BYTES, assess_json


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    assess_parser = sub.add_parser("assess", help="assess supplied JSON documentation")
    assess_parser.add_argument("file", nargs="?", default="-", help="regular JSON file or - for stdin")
    schema = sub.add_parser("schema", help="emit a versioned JSON schema")
    schema.add_argument("kind", choices=["input", "output"])
    args = parser.parse_args(argv)
    if args.command == "schema":
        model = ChangeRequest if args.kind == "input" else Assessment
        print(json.dumps(model.model_json_schema(), indent=2))
        return 0
    try:
        if args.file == "-":
            raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        else:
            path = Path(args.file)
            if not stat.S_ISREG(path.stat().st_mode):
                raise InputError("Input must be a regular file")
            with path.open("rb") as file:
                raw = file.read(MAX_INPUT_BYTES + 1)
        result = assess_json(raw)
    except (InputError, OSError):
        print('{"error":"invalid_or_unreadable_input"}', file=sys.stderr)
        return 2
    print(result.model_dump_json(indent=2))
    return 1 if result.required_gap_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
