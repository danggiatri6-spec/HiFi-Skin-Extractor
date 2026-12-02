# HiFi Skin Extractor

Standalone tool for inspecting and extracting legally accessible local HiFi / Overte avatar assets.

**First target:** Overte avatar packages. **Current MVP:** FST discovery + glTF 2.0 / GLB inventory and texture extraction. The tool records source UV sets, skeletons, skin joints, morph targets, animations and PBR material links so assets can be converted to a future target avatar format.

> This is an asset-inspection and extraction utility, not a skin-conversion or retargeting engine. Source UVs are preserved as metadata; they are not a compatibility requirement.

## Quick start

Requires Python 3.10+ (no third-party packages for the MVP):

```bash
python -m hifi_skin_extractor scan "D:/Overte/avatars" --output "./hifi-extracted"
```

Or from a source checkout:

```bash
python -m pip install -e .
hifi-skin-extractor scan "D:/Overte/avatars" -o "./hifi-extracted"
```

The output contains `report.json` and copied texture files under `textures/`. Avatar descriptor details are included in the report's `avatars` array.

## Supported input (MVP)

| Format | MVP behavior |
|---|---|
| .fst | Parse avatar descriptor and resolve referenced model |
| .gltf | Read JSON glTF, external/data-URI buffers and images |
| .glb | Read JSON/BIN chunks and embedded images |
| .fbx, .obj | Discover and report; deep extraction is not implemented yet |

## What is inventoried

- Meshes, primitives, vertex attributes and available UV set names/counts
- Materials, PBR base-color/metallic-roughness, normal, occlusion, emissive and extension texture references
- Embedded and external images, copied without recompression
- Skins, joint indices, inverse-bind-matrix accessor metadata, node hierarchy
- Morph targets and animation channel metadata
- Original paths, hashes and classification candidates

Classification labels (head/body/eyes/hair/clothing/other) are heuristic candidates. Review them before using an asset in production.

## Important limitations

- The MVP does not decode or rewrite mesh vertex/index data; it inventories glTF accessors and preserves original model files only by reference in the report.
- It does not convert source UVs to a target UV layout, bake textures, retarget skeletons, or guarantee avatar compatibility.
- FST material maps and engine-specific avatar behavior vary; unresolved references are reported rather than guessed.
- FBX deep parsing, a GUI, Windows standalone packaging and real-asset regression fixtures are planned follow-ups.

## Legal and provenance

Only process assets you are authorized to access and use. The tool does not bypass DRM, encryption, authentication, or service protections. Keep original licenses and attribution with extracted assets. See [docs/ASSET_PROVENANCE.md](docs/ASSET_PROVENANCE.md).

## Development

```bash
python -m unittest discover -s tests -v
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/FORMAT_SUPPORT.md](docs/FORMAT_SUPPORT.md), and [CHANGELOG.md](CHANGELOG.md).
