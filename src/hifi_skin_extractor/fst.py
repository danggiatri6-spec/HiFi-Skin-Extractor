"""Parser for HiFi FST avatar descriptor files."""
from pathlib import Path


def parse_fst(path: Path) -> dict:
    """Parse simple key=value FST records, retaining repeated keys."""
    values: dict[str, list[str]] = {}
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except OSError as exc:
        return {"path": str(path), "values": {}, "errors": [str(exc)]}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith(("#", ";", "//")) or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"')
        if key:
            values.setdefault(key, []).append(value)
    normalized = {k: v[0] if len(v) == 1 else v for k, v in values.items()}
    return {"path": str(path), "values": normalized, "errors": []}


def referenced_files(fst: dict) -> list[str]:
    """Return likely file references from common FST fields."""
    values = fst.get("values", {})
    refs: list[str] = []
    for key in ("filename", "texdir"):
        value = values.get(key)
        if isinstance(value, str) and value:
            refs.append(value)
    material_map = values.get("materialMap", [])
    if isinstance(material_map, str):
        material_map = [material_map]
    for item in material_map:
        if isinstance(item, str):
            for token in item.replace("=", " ").split():
                if any(token.lower().endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".tga", ".ktx", ".webp")):
                    refs.append(token.strip('"'))
    return list(dict.fromkeys(refs))
