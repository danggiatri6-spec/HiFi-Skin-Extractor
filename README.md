# HiFi Skin Extractor

Standalone tool for inspecting and extracting legally accessible HiFi / Overte avatar assets.

**First target:** Overte avatar packages. The project has two workflows:
- local inspection: FST discovery + glTF 2.0 / GLB inventory and referenced image extraction;
- public Overte package retrieval: download the FST-selected model, declared texture directory, resource metadata and license files from the official public content repository.

> This is an asset-inspection and extraction utility, not yet a skin-conversion or retargeting engine. Source UVs are preserved as metadata; they are not a compatibility requirement.

## Quick start

Requires Python 3.10+.

Install from a source checkout:

```bash
python -m pip install -e .
```

### Download an official Overte avatar package

```bash
hifi-skin-extractor fetch-overte-avatar Bazaar/Avatars/Kim -o ./overte/Kim
hifi-skin-extractor fetch-overte-avatar Bazaar/Avatars/Mason -o ./overte/Mason
```

The downloader reads the package `resource.json`, follows its `main` field to the FST, then follows the FST `filename` and `texdir` fields. It preserves original bytes, computes SHA-256, records Git blob IDs and writes `package-report.json`.

By default it downloads only:
- `resource.json` (or `package.json`);
- the FST-selected runtime model;
- files under the FST-declared texture directory;
- package license files, including `artifacts/license.txt` when present.

Large optional files such as GLB, Blender and MHX2 source artifacts are not downloaded by default. They can be included with:

```bash
hifi-skin-extractor fetch-overte-avatar Bazaar/Avatars/Kim -o ./overte/Kim-full --include-artifacts
```

To avoid unexpectedly large downloads, individual files above 128 MB are skipped by default. Change the limit explicitly with `--max-file-mb`. The command requires internet access to GitHub's public API and raw file host.

### Download the complete official Overte Avatar corpus

Retrieve every package in the live `Bazaar/Avatars/index.json` (the currently audited index lists 18 projects), including every file within each package rather than only the runtime model and declared texture directory:

```bash
hifi-skin-extractor fetch-all-overte-avatars -o ./overte-avatar-corpus
```

This preserves alternate model formats, editable source artifacts, all texture maps, metadata and license files. Each avatar gets a `package-report.json`; the root gets `corpus-report.json`. The default per-file limit is 512 MB and can be changed with `--max-file-mb`. A failed package is recorded while the remaining packages continue. Original texture bytes are retained without resizing or recompression.

### Scan a local avatar directory

```bash
hifi-skin-extractor scan "D:/Overte/avatars" --output "./hifi-extracted"
```

The output contains `report.json` and copied texture files under `textures/`.

## Supported input (current status)

| Format | Current behavior |
|---|---|
| .fst | Parse key/value records locally; remote package fetch follows `filename` and `texdir` |
| .gltf | Read JSON glTF, external/data-URI buffers and images |
| .glb | Read JSON/BIN chunks and embedded images |
| .fbx | Discover locally and download from Overte packages; deep geometry parsing is not implemented yet |
| .obj | Discover and report; deep extraction is not implemented yet |
| .blend, .mhx2 | Optional source artifacts; preserved when requested, not parsed |

## What is inventoried

- Meshes, primitives, vertex attributes and available UV set names/counts in glTF
- Materials, PBR base-color/metallic-roughness, normal, occlusion, emissive and extension texture references
- Embedded and external images, copied without recompression
- Skins, joint indices, inverse-bind-matrix accessor metadata, node hierarchy
- Morph targets and animation channel metadata
- Original paths, hashes, Git blob IDs and classification candidates
- FST repeated joint, jointIndex and blendshape records in the Overte package report

Classification labels (head/body/eyes/hair/clothing/other) are candidates, not final truth. Verify actual mesh/material assignments before production use.

## Important limitations

- The package downloader retrieves binary FBX/GLB and image files but does not yet decode FBX geometry, skin weights, UVs or material assignments.
- The local MVP does not decode or rewrite glTF mesh vertex/index data; it inventories glTF accessors and metadata.
- It does not convert source UVs to a target UV layout, bake textures, retarget skeletons, or guarantee avatar compatibility.
- Texture filename and avatar display name are never sufficient evidence of skin-map role. Material/mesh inspection is still required.
- The downloader walks package metadata but downloads only selected files. Optional GLB/Blend/MHX2 files can be large.
- A package-level CC0 author license does not automatically cover separately credited clothing/accessory assets.

## Legal and provenance

Only process assets you are authorized to access and use. The tool does not bypass DRM, encryption, authentication, or service protections. Keep original licenses and attribution with extracted assets. The Overte content repository documents package-level license metadata; inspect all per-item sublicense and license files before reuse or redistribution.

## Development

```bash
python -m unittest discover -s tests -v
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/FORMAT_SUPPORT.md](docs/FORMAT_SUPPORT.md), [docs/OVERTE_SOURCE_AUDIT.md](docs/OVERTE_SOURCE_AUDIT.md), and [CHANGELOG.md](CHANGELOG.md).
