"""Command-line interface."""
import argparse
import json
import sys
from pathlib import Path

from .pipeline import run_scan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hifi-skin-extractor",
        description="Inspect local HiFi / Overte avatar packages and extract referenced textures.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="Scan an avatar asset directory")
    scan.add_argument("input", type=Path, help="Directory containing .fst / model / texture files")
    scan.add_argument("-o", "--output", type=Path, default=Path("hifi-extracted"),
                      help="Output directory (default: ./hifi-extracted)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = run_scan(args.input, args.output)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report["summary"], indent=2))
    print(f"Report: {(args.output.expanduser().resolve() / 'report.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
