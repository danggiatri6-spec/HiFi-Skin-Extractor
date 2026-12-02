"""Dependency-free glTF 2.0 / GLB inventory and image extraction."""
from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import struct
from pathlib import Path
from urllib.parse import unquote, urlparse


class GltfError(ValueError):
    pass


def _read_document(path: Path) -> tuple[dict, bytes | None]:
    raw = path.read_bytes()
    if path.suffix.lower() != ".glb":
        return json.loads(raw.decode("utf-8-sig")), None
    if len(raw) < 12 or raw[:4] != b"glTF":
        raise GltfError("Invalid GLB header")
    _, version, total = struct.unpack_from("<4sII", raw, 0)
    if version != 2 or total > len(raw):
        raise GltfError("Unsupported or truncated GLB container")
    offset, document, binary = 12, None, None
    while offset + 8 <= min(total, len(raw)):
        length, kind = struct.unpack_from("<I4s", raw, offset)
        offset += 8
        chunk = raw[offset:offset + length]
        if len(chunk) != length:
            raise GltfError("Truncated GLB chunk")
        offset += length
        if kind == b"JSON":
            document = json.loads(chunk.rstrip(b" \t\r\n\0").decode("utf-8"))
        elif kind == b"BIN\0":
            binary = chunk
    if document is None:
        raise GltfError("GLB has no JSON chunk")
    return document, binary


def _safe_output_name(name: str) -> str:
    name = Path(name.replace("\\", "/")).name
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name) or "image.bin"


def _image_bytes(image: dict, doc: dict, root: Path, binary: bytes | None) -> tuple[bytes | None, str]:
    if "uri" in image:
        uri = image["uri"]
        if uri.startswith("data:"):
            header, payload = uri.split(",", 1)
            data = base64.b64decode(payload) if ";base64" in header else unquote(payload).encode()
            return data, "data-uri"
        parsed = urlparse(uri)
        if parsed.scheme or parsed.netloc:
            return None, "remote-uri-skipped"
        candidate = (root / unquote(parsed.path)).resolve()
        try:
            candidate.relative_to(root.resolve())
        except ValueError:
            return None, "path-escapes-asset-root"
        if candidate.is_file():
            return candidate.read_bytes(), str(candidate)
        return None, "missing-external-image"
    if "bufferView" in image:
        view_index = image["bufferView"]
        views = doc.get("bufferViews", [])
        if not isinstance(view_index, int) or view_index < 0 or view_index >= len(views):
            return None, "invalid-bufferView"
        view = views[view_index]
        if view.get("buffer", 0) != 0 or binary is None:
            return None, "unsupported-image-buffer"
        start, length = view.get("byteOffset", 0), view.get("byteLength", 0)
        return binary[start:start + length], "glb-bufferView"
    return None, "no-image-source"


def _texture_image_index(texture_info: dict | None, textures: list) -> int | None:
    if not isinstance(texture_info, dict):
        return None
    index = texture_info.get("index")
    if not isinstance(index, int) or index < 0 or index >= len(textures):
        return None
    source = textures[index].get("source")
    return source if isinstance(source, int) else None


def inspect_gltf(path: Path, output_dir: Path) -> dict:
    doc, binary = _read_document(path)
    root = path.parent.resolve()
    textures = doc.get("textures", [])
    images = doc.get("images", [])
    materials = []
    image_roles: dict[int, list[str]] = {}
    for index, material in enumerate(doc.get("materials", [])):
        pbr = material.get("pbrMetallicRoughness", {})
        slots = {"base_color": pbr.get("baseColorTexture"),
                 "metallic_roughness": pbr.get("metallicRoughnessTexture"),
                 "normal": material.get("normalTexture"),
                 "occlusion": material.get("occlusionTexture"),
                 "emissive": material.get("emissiveTexture")}
        mapped = {}
        for role, info in slots.items():
            image_index = _texture_image_index(info, textures)
            if image_index is not None:
                mapped[role] = image_index
                image_roles.setdefault(image_index, []).append(role)
        materials.append({"index": index, "name": material.get("name", f"material_{index}"),
                          "alphaMode": material.get("alphaMode", "OPAQUE"),
                          "doubleSided": material.get("doubleSided", False),
                          "texture_images": mapped, "extensions": material.get("extensions", {})})

    extracted_images = []
    texture_dir = output_dir / "textures"
    for index, image in enumerate(images):
        data, source = _image_bytes(image, doc, root, binary)
        mime = image.get("mimeType") or mimetypes.guess_type(image.get("uri", ""))[0] or "application/octet-stream"
        ext = mimetypes.guess_extension(mime) or Path(image.get("uri", "")).suffix or ".bin"
        original_name = image.get("name") or (Path(urlparse(image.get("uri", "")).path).name if image.get("uri") else f"image_{index}{ext}")
        output_name = f"{path.stem}_{index}_{_safe_output_name(original_name)}"
        record = {"index": index, "name": original_name, "mimeType": mime,
                  "roles": sorted(set(image_roles.get(index, []))), "source": source}
        if data is not None:
            texture_dir.mkdir(parents=True, exist_ok=True)
            destination = texture_dir / output_name
            destination.write_bytes(data)
            record.update({"extracted_path": str(destination), "size_bytes": len(data),
                           "sha256": hashlib.sha256(data).hexdigest()})
        else:
            record["warning"] = source
        extracted_images.append(record)

    accessors = doc.get("accessors", [])
    meshes = []
    for mi, mesh in enumerate(doc.get("meshes", [])):
        primitives = []
        for pi, primitive in enumerate(mesh.get("primitives", [])):
            attrs = primitive.get("attributes", {})
            primitives.append({"index": pi, "mode": primitive.get("mode", 4),
                "material": primitive.get("material"),
                "attributes": {k: {"accessor": v,
                    "count": (accessors[v].get("count") if isinstance(v, int) and 0 <= v < len(accessors) else None)}
                    for k, v in attrs.items()},
                "uv_sets": sorted(k for k in attrs if k.startswith("TEXCOORD_")),
                "morph_target_count": len(primitive.get("targets", []))})
        meshes.append({"index": mi, "name": mesh.get("name", f"mesh_{mi}"), "primitives": primitives})

    nodes = doc.get("nodes", [])
    skins = []
    for si, skin in enumerate(doc.get("skins", [])):
        joint_ids = skin.get("joints", [])
        skins.append({"index": si, "name": skin.get("name", f"skin_{si}"),
            "skeleton_node": skin.get("skeleton"), "joint_node_indices": joint_ids,
            "joint_names": [nodes[j].get("name", f"node_{j}") for j in joint_ids
                            if isinstance(j, int) and 0 <= j < len(nodes)],
            "inverse_bind_matrices_accessor": skin.get("inverseBindMatrices")})
    animations = [{"index": i, "name": a.get("name", f"animation_{i}"),
                   "channels": len(a.get("channels", [])), "samplers": len(a.get("samplers", []))}
                  for i, a in enumerate(doc.get("animations", []))]
    return {"source_model": str(path), "asset": doc.get("asset", {}),
        "scene_count": len(doc.get("scenes", [])), "node_count": len(nodes),
        "nodes": [{"index": i, "name": n.get("name", f"node_{i}"), "children": n.get("children", []),
                   "mesh": n.get("mesh"), "skin": n.get("skin")} for i, n in enumerate(nodes)],
        "meshes": meshes, "materials": materials, "images": extracted_images,
        "skins": skins, "animations": animations, "accessor_count": len(accessors),
        "uv_policy": "Source UV metadata is retained for later target-UV conversion; UV compatibility is not required."}
