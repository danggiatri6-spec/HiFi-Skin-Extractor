"""Filesystem discovery for local avatar asset packages."""
from pathlib import Path

MODEL_EXTENSIONS = {".gltf", ".glb", ".fbx", ".obj"}
TEXTURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tga", ".webp", ".ktx", ".ktx2"}


def scan_assets(root: Path) -> dict:
    root = root.expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Input path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Input path is not a directory: {root}")
    records = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix == ".fst":
            kind = "avatar_descriptor"
        elif suffix in MODEL_EXTENSIONS:
            kind = "model"
        elif suffix in TEXTURE_EXTENSIONS:
            kind = "texture"
        else:
            continue
        records.append({"path": str(path), "relative_path": str(path.relative_to(root)),
                        "kind": kind, "extension": suffix})
    return {"root": str(root), "files": records,
            "counts": {kind: sum(1 for item in records if item["kind"] == kind)
                       for kind in ("avatar_descriptor", "model", "texture")}}
