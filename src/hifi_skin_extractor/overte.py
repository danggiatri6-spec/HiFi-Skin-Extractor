"""Download a legally accessible Overte avatar package from its public GitHub content repo.

The downloader intentionally fetches only the package descriptor, the FST-selected
runtime model, the declared texture directory, and license metadata by default.
Large editable artifacts and alternate model exports are opt-in.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath
from typing import Any

DEFAULT_REPO = "overte-org/overte-content"
DEFAULT_BRANCH = "master"
USER_AGENT = "HiFi-Skin-Extractor/0.2.0"


class OverteSourceError(RuntimeError):
    """Raised when an Overte package cannot be safely resolved or fetched."""


def parse_avatar_index(data: str | bytes | dict[str, Any]) -> list[dict[str, str]]:
    """Parse Bazaar/Avatars/index.json into stable name/path records."""
    if isinstance(data, (str, bytes)):
        data = json.loads(data)
    if not isinstance(data, dict):
        raise ValueError("Avatar index must be a JSON object")
    result = []
    for name, item in data.items():
        if not isinstance(item, dict) or not isinstance(item.get("location"), str):
            continue
        location = item["location"].strip()
        if not location.startswith("/Avatars/") or ".." in PurePosixPath(location).parts:
            continue
        result.append({"name": str(name), "location": location})
    return result


def parse_fst_text(text: str) -> dict[str, list[str]]:
    """Parse FST key/value lines while preserving repeated values and order."""
    result: dict[str, list[str]] = {}
    for raw in text.lstrip("\ufeff").splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", ";", "//")) or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if key:
            result.setdefault(key, []).append(value.strip('"'))
    return result


def _safe_relative(value: str) -> str:
    path = PurePosixPath(value.replace("\\", "/"))
    if path.is_absolute() or not path.parts or any(part in ("", ".", "..") for part in path.parts):
        raise OverteSourceError(f"Unsafe package-relative path: {value!r}")
    return str(path)


def _request(url: str, *, json_response: bool = False, timeout: int = 45) -> bytes | Any:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {
        "api.github.com", "raw.githubusercontent.com"
    }:
        raise OverteSourceError(f"Refusing non-approved download host: {parsed.hostname}")
    request = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json" if json_response else "application/octet-stream",
    })
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = response.read()
    except (OSError, urllib.error.URLError, urllib.error.HTTPError) as exc:
        raise OverteSourceError(f"Download failed for {url}: {exc}") from exc
    if json_response:
        try:
            return json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise OverteSourceError(f"Invalid JSON response from {url}") from exc
    return payload


def _contents(repo: str, branch: str, path: str) -> list[dict[str, Any]]:
    encoded = urllib.parse.quote(path, safe="/")
    url = (f"https://api.github.com/repos/{repo}/contents/{encoded}"
           f"?ref={urllib.parse.quote(branch, safe='')}")
    result = _request(url, json_response=True)
    if not isinstance(result, list):
        raise OverteSourceError(f"Expected a directory listing at {url}")
    return result


def _walk_files(repo: str, branch: str, directory: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for item in _contents(repo, branch, directory):
        item_type, path = item.get("type"), item.get("path")
        if not isinstance(path, str):
            continue
        if item_type == "dir":
            records.extend(_walk_files(repo, branch, path))
        elif item_type == "file":
            records.append(item)
    return records


def download_avatar_package(
    package_path: str,
    output_dir: Path,
    *,
    repo: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    include_artifacts: bool = False,
    include_all_files: bool = False,
    max_file_mb: int = 128,
) -> dict[str, Any]:
    """Download the runtime package and provenance manifest for one Overte avatar.

    package_path is a repository path such as Bazaar/Avatars/Kim.
    Binary source artifacts are skipped unless include_artifacts=True.
    """
    package_path = _safe_relative(package_path)
    output_dir = output_dir.expanduser().resolve()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise OverteSourceError("Repository must be owner/name")
    if max_file_mb < 1:
        raise ValueError("max_file_mb must be at least 1")

    package_entries = _contents(repo, branch, package_path)
    by_name = {item.get("name"): item for item in package_entries}
    resource_entry = by_name.get("resource.json") or by_name.get("package.json")
    if not resource_entry:
        raise OverteSourceError(f"No resource.json or package.json in {package_path}")

    resource_bytes = _request(resource_entry["download_url"])
    resource = json.loads(resource_bytes.decode("utf-8"))
    main = resource.get("main")
    if not isinstance(main, str):
        raise OverteSourceError("Package metadata has no string 'main' entry")
    fst_relative = _safe_relative(main)
    fst_path = f"{package_path}/{fst_relative}"
    fst_bytes = _request(
        f"https://raw.githubusercontent.com/{repo}/{urllib.parse.quote(branch, safe='')}/"
        f"{urllib.parse.quote(fst_path, safe='/')}"
    )
    fst_values = parse_fst_text(fst_bytes.decode("utf-8-sig", errors="replace"))
    model_name = (fst_values.get("filename") or [None])[0]
    texdir = (fst_values.get("texdir") or [None])[0]
    if not model_name:
        raise OverteSourceError(f"FST does not declare filename: {fst_path}")
    model_relative = _safe_relative(model_name)
    model_path = f"{PurePosixPath(fst_path).parent}/{model_relative}"
    selected_paths = {resource_entry["path"], fst_path, model_path}

    # One recursive metadata walk supplies all file entries; binary bytes are fetched
    # only for selected paths, never for the entire package.
    all_entries = _walk_files(repo, branch, package_path)
    entries_by_path = {item.get("path"): item for item in all_entries}

    if texdir:
        texture_relative = _safe_relative(texdir)
        texture_path = f"{PurePosixPath(fst_path).parent}/{texture_relative}"
        for item in all_entries:
            item_path = item.get("path", "")
            if item_path.startswith(texture_path + "/"):
                selected_paths.add(item_path)

    # Full-corpus mode preserves every file in the package.
    if include_all_files:
        selected_paths.update(item.get("path") for item in all_entries if item.get("path"))

    # Always retain package-level license evidence, including separate artifact license files.
    for item in all_entries:
        item_path = item.get("path", "")
        name = PurePosixPath(item_path).name.lower()
        if name in {"license", "license.txt", "license.md", "copying"}:
            selected_paths.add(item_path)
        if include_artifacts and "/artifacts/" in item_path:
            selected_paths.add(item_path)

    files: list[dict[str, Any]] = []
    for path in sorted(selected_paths):
        entry = entries_by_path.get(path)
        if entry is None:
            raise OverteSourceError(f"Referenced package file is missing from repository: {path}")
        size = int(entry.get("size") or 0)
        if size > max_file_mb * 1024 * 1024:
            files.append({"path": path, "status": "skipped_size_limit", "size_bytes": size})
            continue
        download_url = entry.get("download_url")
        if not isinstance(download_url, str):
            raise OverteSourceError(f"No download URL for {path}")
        payload = _request(download_url)
        destination = output_dir / Path(*PurePosixPath(path).relative_to(package_path).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        files.append({
            "path": path,
            "local_path": str(destination),
            "size_bytes": len(payload),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "git_blob_sha": entry.get("sha"),
            "download_url": download_url,
            "status": "downloaded",
        })

    manifest = {
        "tool": "HiFi Skin Extractor",
        "source": {"repository": repo, "branch": branch, "package_path": package_path},
        "avatar": {"name": resource.get("name"), "version": resource.get("version"),
                   "type": resource.get("type"), "main": main},
        "fst": {"path": fst_path, "values": fst_values,
                "model": model_path, "texture_directory": texdir},
        "license_metadata": {
            "author": resource.get("author"),
            "sublicense": resource.get("sublicense", []),
            "license_files": [f for f in files if PurePosixPath(f["path"]).name.lower()
                              in {"license", "license.txt", "license.md", "copying"}],
        },
        "files": files,
        "summary": {
            "downloaded_files": sum(f["status"] == "downloaded" for f in files),
            "skipped_files": sum(f["status"] != "downloaded" for f in files),
            "downloaded_bytes": sum(f.get("size_bytes", 0) for f in files
                                    if f["status"] == "downloaded"),
        },
        "limitations": [
            "This command downloads and inventories source files; it does not decode FBX geometry.",
            "Texture role candidates still require model material/mesh inspection.",
            "Original files are preserved byte-for-byte; no image resizing or recompression is performed.",
            "License metadata must be reviewed per credited component before redistribution.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "package-report.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return manifest
