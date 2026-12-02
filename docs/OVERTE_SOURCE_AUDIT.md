# Overte Source Asset Audit

**Audit date:** 2026-12-02  
**Repositories:** `overte-org/overte`, `overte-org/overte-content`  
**Status:** Public repository metadata and text manifests inspected. Binary model/texture payloads have not yet been downloaded and decoded by HiFi Skin Extractor.

## 1. Executive result

The official content repository contains real, packaged Avatar projects. The audit has moved beyond bookmark-only references: Kim, Mason, Summer, and the separate Woody package have verified FST descriptors, model-file entries, texture directories or embedded-resource candidates, and per-item license metadata.

The strongest initial test candidates are:

- **Kim (female):** FBX + GLB + Blender source + MHX2 source + 17 texture files. Its GLB is 44,433,772 bytes.
- **Mason (male):** FBX + Blender/MHX2 source + 13 texture files.
- **Summer (female):** FBX + 13 texture files.
- **Woody (mannequin/default):** FBX + FST, with a separate source-repository mannequin resource path and textures.

These are confirmed repository file entries and manifest contents. The binary geometry, actual UVs, skin weights, image dimensions, and material-to-image assignments still need to be decoded locally by the extractor.

## 2. Built-in avatar index and package inventory

### 2.1 Overte source bookmarks

File: `overte-org/overte/interface/resources/avatar/bookmarks/avatarbookmarks.json`

The current source bookmark file contains seven entries: Woody, Kim, Mason, Mike, Sean, Summer, and Tanya. Kim, Mason, Mike, Sean, Summer, and Tanya point to FST URLs under `content.overte.org/Bazaar/Avatars/`. The Woody entry points to `qrc:///meshes/defaultAvatar_full.fst`.

Source: https://github.com/overte-org/overte/blob/master/interface/resources/avatar/bookmarks/avatarbookmarks.json

### 2.2 Official content index

File: `overte-org/overte-content/Bazaar/Avatars/index.json`

The content index lists 18 projects: Amanda, Amber, BlackDress, BlackDress_glasses, ButchBunny, Femmebunny, FormalMan, Kim, Mason, Mike, PinkDress, Randy, Sam, Sean, Summer, Tanya, Tom, and Woody.

This is a broader search set than the seven built-in bookmark entries. It is a useful source for finding more Avatar packages, but not every item is necessarily a bare skin/body resource: some may be outfits or specialized avatars.

Source: https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/index.json

## 3. Verified sample packages

### 3.1 Kim

Package directory: `Bazaar/Avatars/Kim/`

Verified files and metadata:

- `resource.json`: name Kim, version 1.0.0, keywords Female / Avatar, main entry `fbx/Kim.fst`.
- `fbx/Kim.fst`: 3,239 bytes.
- `fbx/Kim.fbx`: 3,062,028 bytes.
- `fbx/Kim.glb`: 44,433,772 bytes.
- `artifacts/Kim.blend`: 13,222,172 bytes.
- `artifacts/Kim.mhx2`: 10,378,994 bytes.
- `fbx/textures/`: 17 image files.
- The artifacts directory also contains a `license.txt`.

The FST explicitly contains:
- `type = body+head`
- `filename = Kim.fbx`
- `texdir = textures`
- joint-name mappings for eyes, neck, hands, root/hips, head, and spine
- a long `jointIndex` map covering body, head, arms, legs, fingers, eyes, teeth, tongue and other rig elements
- `bs` mappings for jaw opening, smile, lips, cheek puff, brows, and eye blink

Texture inventory includes:
- likely base skin candidate: `young_lightskinned_female_diffuse3.png`
- eye, eyebrow, eyelash, teeth, tongue textures
- clothing/accessory textures for top, jeans, boots, flats, nails, braid and choker
- normal/specular-like maps for some clothing/accessory assets

The skin candidate is identified by filename and package context only. Its actual mesh/material assignment must be verified from the FBX/GLB before classifying it as the body or head skin map.

License evidence in `resource.json` and `artifacts/license.txt`:
- avatar model author Haptic Monkey: CC0
- lace choker, blouse, winter boots, tight jeans: CC BY 3.0 by punkduck

Do not apply the model's CC0 label to those separately credited clothing assets.

Sources:
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Kim
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Kim/resource.json
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Kim/fbx/Kim.fst
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Kim/artifacts/license.txt

### 3.2 Mason

Package directory: `Bazaar/Avatars/Mason/`

Verified files and metadata:

- `resource.json`: name Mason, version 1.0.0, keywords Male / Avatar, main entry `fbx/Mason.fst`.
- `fbx/Mason.fst`: 3,255 bytes.
- `fbx/Mason.fbx`: 3,916,876 bytes.
- `fbx/textures/`: 13 image files.
- `artifacts/Mason.blend`: 28,925,660 bytes.
- `artifacts/Mason.mhx2`: 13,519,001 bytes.
- `artifacts/Mason2.blend`: 8,524,676 bytes.
- `artifacts/license.txt` is present.

The FST explicitly declares `type = body+head`, `filename = Mason.fbx`, and `texdir = textures`. It includes joint indices and face blendshape mappings similar to Kim's format.

Texture inventory includes:
- likely skin candidate: `middleage_darkskinned_female_diffuse.png` (the filename's gender wording conflicts with the package's Male keyword; do not infer the actual mapped skin surface without inspecting the model)
- eyes, eyebrows, eyelashes, teeth, tongue
- suit diffuse/normal/AO maps, shoes diffuse/normal, shorts and sunglasses

This filename mismatch is a useful regression case: classification must use material assignment and geometry context, not name or avatar gender alone.

License evidence:
- model: CC0 by Haptic Monkey
- glasses: CC BY 3.0 by Elvaerwyn

Sources:
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Mason
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Mason/resource.json
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Mason/fbx/Mason.fst
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Mason/artifacts/license.txt

### 3.3 Summer

Package directory: `Bazaar/Avatars/Summer/`

Verified files and metadata:

- `resource.json`: name Summer, version 1.0.0, keywords Female / Avatar, main entry `fbx/Summer.fst`.
- `fbx/Summer.fst`: 3,245 bytes.
- `fbx/Summer.fbx`: 4,112,684 bytes.
- `fbx/textures/`: 13 image files.
- `artifacts/license.txt` is present.

Texture inventory includes:
- likely skin candidate: `young-caucasion-female-EHSPC-001.png`
- eyes, eyebrows, eyelashes, teeth, tongue
- trousers and normal map, shoes, hair, and other material maps

License evidence in the package metadata:
- avatar author/model: CC0 by Haptic Monkey
- several clothing/accessory elements are separately attributed under CC BY 3.0, CC BY 4.0, or CC0

The license text file and resource metadata should both be preserved in the extracted package. Resolve spelling and attribution inconsistencies with the original files rather than silently normalizing them.

Sources:
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Summer
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Summer/resource.json
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Summer/fbx/Summer.fst
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/Summer/artifacts/license.txt

### 3.4 Woody versus the built-in mannequin resource

There are two distinct things that must not be conflated:

1. The bookmark entry named `Woody` points to `qrc:///meshes/defaultAvatar_full.fst`.
2. The FST actually stored at `interface/resources/meshes/defaultAvatar_full.fst` declares `name = mannequin` and `filename = mannequin/mannequin.fbx`. Its associated source directory contains base-color and normal maps, eye textures, KTX compressed variants, and texture metadata files.
3. Separately, `overte-content/Bazaar/Avatars/woody/` is a content package with `resource.json`, `fbx/woody.fst`, and `fbx/woody.fbx`.

Therefore, the display label Woody in the bookmark does not prove that its qrc target is the separately packaged Woody model. The extractor must preserve the exact descriptor and resolved model identity, rather than trusting the bookmark display name.

The separate Woody package's `resource.json` credits High Fidelity and lists Apache 2.0. Its FST declares `type = body+head`, `filename = woody.fbx`, `texdir = textures`, joint indices, and several face blendshape mappings. The current package tree listing did not show a `fbx/textures` directory, so texture availability/embedding remains unresolved.

Sources:
- https://github.com/overte-org/overte/blob/master/interface/resources/meshes/defaultAvatar_full.fst
- https://github.com/overte-org/overte/tree/master/interface/resources/meshes/mannequin
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/woody
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/woody/resource.json
- https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/woody/fbx/woody.fst

## 4. Important architecture conclusions

1. **The real Overte content packages are the first practical asset corpus.** The source repository provides the bookmark index and built-in mannequin resources; the content repository provides separately packaged avatars and source artifacts.
2. **FST must be treated as a first-class package descriptor.** It links model file, texture directory, joint aliases, joint indices, and face blendshape mappings.
3. **FBX must be deeply parsed.** Kim, Mason and Summer are FBX packages; a glTF-only extractor cannot complete the initial Overte audit.
4. **GLB is also present.** Kim includes a 44.4 MB GLB, which can be used to cross-check the FBX representation. Its large size makes selective download important.
5. **Source artifacts matter.** Blend and MHX2 files may provide richer editable source information than the runtime FBX. They should be preserved as optional source artifacts, not treated as required runtime dependencies.
6. **Skin texture identification is not filename-safe.** Mason's Male package contains a texture filename mentioning female. Material links and mesh assignments must decide classification.
7. **Licensing is per asset, not just per package.** CC0 model attribution can coexist with CC BY clothing/accessory assets. Store license evidence per file or per credited component.
8. **Preserve original texture dimensions and bytes.** Do not resize source images during extraction. The later NGVW conversion stage can create optimized target textures.

## 5. Required extractor changes

### 5.1 Source repository importer

- Parse `avatarbookmarks.json` and `Bazaar/Avatars/index.json`.
- Resolve bookmark aliases separately from package names and descriptor names.
- Support public GitHub repository paths and official content URLs.
- Record repository, branch/commit, path, blob SHA, download URL, and retrieval timestamp.

### 5.2 Package downloader

- Treat each Avatar package directory as the download root.
- Retrieve `resource.json`, FST, referenced model, texture directory, and license files.
- Follow only package-local references by default; reject path traversal and unsafe schemes.
- Provide size limits and a dry-run manifest before large downloads.
- Make large optional artifacts (GLB, Blend, MHX2, backups) individually selectable.
- Preserve every original byte and compute SHA-256 after download.

### 5.3 FST parser

- Preserve repeated keys and their order, especially `joint`, `jointIndex`, `freeJoint`, and `bs`.
- Parse the FST structure into typed records without dropping unknown keys.
- Resolve `filename` relative to the descriptor and `texdir` relative to the package.
- Support repeated `bs = sourceShape = targetExpression = weight` entries.
- Validate that joint indices are unique and map to valid skeleton joints after model import.

### 5.4 Model and texture extraction

- FBX deep import through an optional Assimp or Blender batch backend.
- glTF/GLB accessor decoding for positions, normals, UVs, indices, JOINTS, WEIGHTS, inverse bind matrices, morph targets, and animations.
- Resolve FBX/glTF material references to actual texture files.
- Report per-mesh material assignments and per-texture role candidates.
- Record image dimensions, channels, bit depth, color space, format, and SHA-256.
- Keep original files and generated inspection outputs separate.

## 6. Current audit limitations

The following have **not** yet been done:
- downloaded and decoded FBX/GLB/Blend binary payloads;
- verified mesh count, polygon count, topology, UV layout, skeleton hierarchy, vertex weights, morph target count, or animation count;
- verified the actual dimensions and visual quality of candidate skin maps;
- confirmed whether candidate skin maps are assigned to head, body, or a combined mesh;
- established whether all asset subcomponents can be redistributed together under one license.

A file listing, filename, FST metadata, or license declaration is not a substitute for binary inspection.

## 7. Next acceptance gate

Use Kim and Mason as the first pair (female/male package metadata), with Summer as a second female cross-check.

A package passes only when the extractor:
1. downloads its descriptor, model, required textures, and license metadata;
2. records hashes and provenance;
3. imports the FBX and enumerates meshes/materials;
4. extracts UV channels, joints, weights, blendshapes, and animation metadata;
5. links each texture to the material and mesh that uses it;
6. identifies actual skin maps separately from clothes, eyes, hair, and accessories;
7. reports dimensions and flags textures above the preferred 2048-pixel target without modifying source files;
8. emits unresolved-reference and license warnings.

Do not claim that the skin maps are reusable in NGVW until this gate is passed.

## 8. References

- Overte source bookmarks: https://github.com/overte-org/overte/blob/master/interface/resources/avatar/bookmarks/avatarbookmarks.json
- Overte default FST: https://github.com/overte-org/overte/blob/master/interface/resources/meshes/defaultAvatar_full.fst
- Overte mannequin textures: https://github.com/overte-org/overte/tree/master/interface/resources/meshes/mannequin
- Overte content Avatar index: https://github.com/overte-org/overte-content/blob/master/Bazaar/Avatars/index.json
- Overte content repository license and hosting notes: https://github.com/overte-org/overte-content
- Kim package: https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Kim
- Mason package: https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Mason
- Summer package: https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Summer
- Woody package: https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/woody
- Avatar package documentation: https://docs.overte.org/en/latest/create/avatars/package-avatar.html
- Avatar standards: https://docs.overte.org/en/latest/create/avatars/avatar-standards.html
