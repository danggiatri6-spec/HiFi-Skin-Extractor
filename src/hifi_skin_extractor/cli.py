"""Command-line interface."""
import argparse
import json
import sys
from pathlib import Path

from .overte import OverteSourceError, download_avatar_package
from .bulk import download_all_avatar_packages
from .pipeline import run_scan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hifi-skin-extractor",
        description="Inspect local HiFi / Overte avatar packages and download public Overte samples.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Scan a local avatar asset directory")
    scan.add_argument("input", type=Path, help="Directory containing .fst / model / texture files")
    scan.add_argument("-o", "--output", type=Path, default=Path("hifi-extracted"),
                      help="Output directory (default: ./hifi-extracted)")

    fetch = sub.add_parser("fetch-overte-avatar", help="Download one public avatar package from overte-content")
    fetch.add_argument("package", help="Repository package path, e.g. Bazaar/Avatars/Kim")
    fetch.add_argument("-o", "--output", type=Path, default=Path("overte-avatar"),
                       help="Destination directory")
    fetch.add_argument("--repo", default="overte-org/overte-content", help="GitHub owner/repository")
    fetch.add_argument("--branch", default="master", help="Git branch or tag")
    fetch.add_argument("--include-artifacts", action="store_true",
                       help="Also download optional Blender/MHX2/source artifact files")
    fetch.add_argument("--max-file-mb", type=int, default=128,
                       help="Skip individual files larger than this limit (default: 128 MB)")
    fetch_all = sub.add_parser(
        "fetch-all-overte-avatars",
        help="Download every file in every package in the official Overte Avatar index",
    )
    fetch_all.add_argument("-o", "--output", type=Path, default=Path("overte-avatar-corpus"))
    fetch_all.add_argument("--repo", default="overte-org/overte-content")
    fetch_all.add_argument("--branch", default="master")
    fetch_all.add_argument("--max-file-mb", type=int, default=512)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "scan":
            report = run_scan(args.input, args.output)
            print(json.dumps(report["summary"], indent=2))
            print(f"Report: {(args.output.expanduser().resolve() / 'report.json')}")
            return 0

        if args.command == "fetch-all-overte-avatars":
            report = download_all_avatar_packages(
                args.output, repo=args.repo, branch=args.branch,
                max_file_mb=args.max_file_mb,
            )
            print(json.dumps(report["summary"], indent=2))
            print(f"Corpus report: {(args.output.expanduser().resolve() / 'corpus-report.json')}")
            return 0 if report["summary"]["packages_failed"] == 0 else 1

        report = download_avatar_package(
            args.package,
            args.output,
            repo=args.repo,
            branch=args.branch,
            include_artifacts=args.include_artifacts,
            max_file_mb=args.max_file_mb,
        )
        print(json.dumps(report["summary"], indent=2))
        print(f"Package report: {(args.output.expanduser().resolve() / 'package-report.json')}")
        return 0
    except (OSError, ValueError, OverteSourceError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
