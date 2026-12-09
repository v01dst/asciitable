"""CLI: python -m asciitable [file.csv|file.json|-] [--style ...] [--max-width N]"""

import argparse
import sys
from pathlib import Path

from .table import render_table, rows_from_json, table_from_csv


def main(argv=None):
    p = argparse.ArgumentParser(prog="asciitable", description=__doc__)
    p.add_argument("file", nargs="?", default="-", help="CSV/JSON file, or '-' for stdin (CSV)")
    p.add_argument("--style", default="ascii", choices=["ascii", "markdown", "unicode"])
    p.add_argument("--max-width", type=int, default=None, help="cap column width (min 4)")
    args = p.parse_args(argv)
    try:
        if args.file == "-":
            text = sys.stdin.read()
            is_json = text.lstrip().startswith("[")
        else:
            text = Path(args.file).read_text(encoding="utf-8")
            is_json = args.file.lower().endswith(".json")
        if is_json:
            print(render_table(rows_from_json(text), style=args.style, max_width=args.max_width))
        else:
            print(table_from_csv(text, style=args.style, max_width=args.max_width))
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
