"""Bulk retrieval of the complete indexed Overte Avatar content corpus."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import quote

from .overte import (
    DEFAULT_BRANCH, DEFAULT_REPO, OverteSourceError, _request,
    download_avatar_package, parse_avatar_index,
)


def download_all_avatar_packages(
    output_dir: Path,
    *,
    repo: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    max_file_mb: int = 512,
) -> dict[str, Any]:
    """Download every file in every package listed by the official Avatar index."""
    url = (
        f"https://raw.githubusercontent.com/{repo}/"
        f"{quote(branch, safe='')}/Bazaar/Avatars/index.json"
    )
    packages = parse_avatar_index(_request(url, timeout=60))
    if not packages:
        raise OverteSourceError("The official Avatar index contains no valid packages")

    output_dir = output_dir.expanduser().resolve()
    results: list[dict[str, Any]] = []
    for item in packages:
        name = item["name"]
        package_path = "Bazaar" + item["location"]
        destination = output_dir / name
        try:
            try:
                report = download_avatar_package(
                    package_path, destination, repo=repo, branch=branch,
                    include_artifacts=True, include_all_files=True,
                    max_file_mb=max_file_mb,
                )
            except OverteSourceError:
                # The upstream index uses "Woody" but the directory is lowercase.
                if name.lower() != "woody":
                    raise
                package_path = "Bazaar/Avatars/woody"
                report = download_avatar_package(
                    package_path, destination, repo=repo, branch=branch,
                    include_artifacts=True, include_all_files=True,
                    max_file_mb=max_file_mb,
                )
            results.append({
                "name": name, "package_path": package_path,
                "status": "complete" if not report["summary"]["skipped_files"] else "partial",
                "summary": report["summary"],
                "report": str(destination / "package-report.json"),
            })
            print(f"[{results[-1]['status'].upper()}] {name}: {report['summary']}", flush=True)
        except (OSError, ValueError, OverteSourceError) as exc:
            print(f"[FAILED] {name} ({package_path}): {exc}", file=sys.stderr, flush=True)
            results.append({
                "name": name, "package_path": package_path,
                "status": "failed", "error": str(exc),
            })

    summary = {
        "packages_total": len(results),
        "packages_complete": sum(x["status"] == "complete" for x in results),
        "packages_partial": sum(x["status"] == "partial" for x in results),
        "packages_failed": sum(x["status"] == "failed" for x in results),
        "files_downloaded": sum(x.get("summary", {}).get("downloaded_files", 0) for x in results),
        "bytes_downloaded": sum(x.get("summary", {}).get("downloaded_bytes", 0) for x in results),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    corpus = {
        "tool": "HiFi Skin Extractor",
        "source": {"repository": repo, "branch": branch, "index": "Bazaar/Avatars/index.json"},
        "summary": summary,
        "packages": results,
        "policy": {
            "preserve_original_bytes": True,
            "resize_or_recompress_textures": False,
            "include_all_package_files": True,
        },
    }
    (output_dir / "corpus-report.json").write_text(
        json.dumps(corpus, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return corpus
