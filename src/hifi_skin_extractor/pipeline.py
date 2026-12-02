"""Orchestration for scanning and extracting supported avatar packages."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from .classify import classify_path
from .fst import parse_fst, referenced_files
from .gltf import GltfError, inspect_gltf
from .scanner import scan_assets


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_scan(input_dir: Path, output_dir: Path) -> dict:
    inventory = scan_assets(input_dir)
    output_dir = output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    root = Path(inventory["root"])
    processed_models = set()
    avatars, warnings, extracted_source_textures = [], [], []

    # Preserve every discovered standalone texture too: FST packages sometimes
    # reference textures through engine-specific material maps that need review.
    for record in inventory["files"]:
        source = Path(record["path"])
        record["sha256"] = _sha256(source)
        record["classification"] = classify_path(source)
        if record["kind"] == "texture":
            relative = Path(record["relative_path"])
            destination = output_dir / "textures" / "source" / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.resolve() != destination.resolve():
                shutil.copy2(source, destination)
            extracted_source_textures.append({
                "source": str(source), "extracted_path": str(destination),
                "sha256": record["sha256"], "size_bytes": source.stat().st_size,
                "classification": record["classification"]})

        if record["kind"] != "avatar_descriptor":
            continue
        fst = parse_fst(source)
        resolved = []
        for reference in referenced_files(fst):
            candidate = (source.parent / reference).resolve()
            try:
                candidate.relative_to(root)
            except ValueError:
                warnings.append(f"FST reference escapes scan root and was skipped: {source} -> {reference}")
                continue
            exists = candidate.is_file()
            resolved.append({"reference": reference, "exists": exists,
                             "resolved_path": str(candidate) if exists else None})
            if exists and candidate.suffix.lower() in {".gltf", ".glb"}:
                processed_models.add(candidate)
        avatars.append({"descriptor": str(source), "classification": classify_path(source),
                        "fst": fst, "references": resolved})

    models = []
    candidates = processed_models | {Path(r["path"]) for r in inventory["files"]
                                     if r["kind"] == "model" and Path(r["path"]).suffix.lower() in {".gltf", ".glb"}}
    for source in sorted(candidates):
        try:
            model = inspect_gltf(source, output_dir)
            model["sha256"] = _sha256(source)
            model["classification"] = classify_path(source)
            models.append(model)
        except (OSError, ValueError, GltfError, json.JSONDecodeError) as exc:
            warnings.append(f"Could not inspect {source}: {exc}")

    report = {"tool": "HiFi Skin Extractor", "version": "0.1.0",
              "input": inventory, "avatars": avatars, "models": models,
              "standalone_textures": extracted_source_textures,
              "warnings": warnings,
              "summary": {"avatar_descriptors": len(avatars), "inspected_gltf_models": len(models),
                          "extracted_images": sum(1 for m in models for i in m["images"] if "extracted_path" in i),
                          "copied_standalone_textures": len(extracted_source_textures),
                          "warnings": len(warnings)}}
    (output_dir / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report
