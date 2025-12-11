from __future__ import annotations

import argparse
import sys

from . import iterloads, dumps, loads


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="LeanJSON command-line utility (pretty-print and NDJSON support)"
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="-",
        help="Input file path or '-' for stdin (default: '-')",
    )
    parser.add_argument(
        "--ndjson",
        action="store_true",
        help="Treat input as NDJSON (one JSON document per line)",
    )
    parser.add_argument(
        "--indent",
        type=int,
        default=2,
        help="Indent level for pretty-printed output (default: 2)",
    )
    parser.add_argument(
        "--sort-keys",
        action="store_true",
        help="Sort object keys in output",
    )

    args = parser.parse_args(argv)

    if args.file == "-":
        text = sys.stdin.read()
    else:
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read()

    if args.ndjson:
        for obj in iterloads(text, ndjson=True):
            sys.stdout.write(dumps(obj, indent=args.indent, sort_keys=args.sort_keys))
            sys.stdout.write("\n")
    else:
        obj = loads(text)
        out = dumps(obj, indent=args.indent, sort_keys=args.sort_keys)
        sys.stdout.write(out)
        sys.stdout.write("\n")


if __name__ == "__main__":  # pragma: no cover - CLI entry
    main()
