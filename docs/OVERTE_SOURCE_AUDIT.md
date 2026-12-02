# Overte Source Asset Audit

**Date:** 2026-12-02  
**Target:** Overte source repository and official content references  
**Status:** Initial repository-reference audit; binary asset extraction and license verification are not yet complete.

## 1. Executive result

The Overte source repository contains an authoritative list of built-in avatar bookmarks. It identifies seven avatar candidates:

| Avatar | Model/FST reference | Preview reference | Audit status |
|---|---|---|---|
| Woody | `qrc:///meshes/defaultAvatar_full.fst` | `https://content.overte.org/Bazaar/Avatars/woody/img/icon.png` | In-app Qt resource path found; underlying resource file and dependencies not yet resolved |
| Kim | `https://content.overte.org/Bazaar/Avatars/Kim/fbx/Kim.fst` | `https://content.overte.org/Bazaar/Avatars/Kim/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |
| Mason | `https://content.overte.org/Bazaar/Avatars/Mason/fbx/Mason.fst` | `https://content.overte.org/Bazaar/Avatars/Mason/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |
| Mike | `https://content.overte.org/Bazaar/Avatars/Mike/fbx/Mike.fst` | `https://content.overte.org/Bazaar/Avatars/Mike/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |
| Sean | `https://content.overte.org/Bazaar/Avatars/Sean/fbx/Sean.fst` | `https://content.overte.org/Bazaar/Avatars/Sean/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |
| Summer | `https://content.overte.org/Bazaar/Avatars/Summer/fbx/Summer.fst` | `https://content.overte.org/Bazaar/Avatars/Summer/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |
| Tanya | `https://content.overte.org/Bazaar/Avatars/Tanya/fbx/Tanya.fst` | `https://content.overte.org/Bazaar/Avatars/Tanya/img/icon.png` | Official CDN FST URL referenced; payload not yet fetched |

**Important:** these are confirmed references in the source configuration, not yet seven confirmed, downloaded, inspected, or redistributable avatar packages. No gender, mesh topology, texture resolution, skin quality, or license is inferred from the avatar names.

## 2. Repository evidence

### 2.1 Built-in avatar bookmark configuration

File: `overte-org/overte/interface/resources/avatar/bookmarks/avatarbookmarks.json`

The file contains the Woody, Kim, Mason, Mike, Sean, Summer, and Tanya entries, including each avatar URL and preview image URL.

Source: https://github.com/overte-org/overte/blob/master/interface/resources/avatar/bookmarks/avatarbookmarks.json

### 2.2 Woody resource resolution

File: `overte-org/overte/libraries/avatars/src/AvatarData.cpp`

The `AvatarData::defaultFullAvatarModelUrl()` function constructs the resource URL using:

```cpp
PathUtils::resourcesUrl("/meshes/defaultAvatar_full.fst")
```

This confirms that the Woody bookmark's `qrc` reference points into Overte's application resource namespace. It does **not** by itself identify the source file or prove whether the resource is stored as a normal file, generated resource bundle, or build-time resource.

Source: https://github.com/overte-org/overte/blob/master/libraries/avatars/src/AvatarData.cpp

### 2.3 Test asset reference

File: `overte-org/overte/tests/networking/src/ResourceTests.cpp`

The networking tests request:

`https://testing-assets.overte.org/networking/defaultAvatar_full.fst`

This is a useful independent test fixture reference for the extractor's remote-FST test corpus. The test's comment calls it a Mery FST file; do not automatically equate this fixture with the current Woody avatar without comparing the downloaded bytes and dependencies.

Source: https://github.com/overte-org/overte/blob/master/tests/networking/src/ResourceTests.cpp

### 2.4 Official content repository

Repository: https://github.com/overte-org/overte-content

The repository README states that:
- it contains content projects used by Overte worlds;
- hosted content is served from `https://content.overte.org/`;
- per-item licensing is specified in each item's `package.json`;
- licenses used include Apache-2.0, CC0, and CC-BY.

The source repository's avatar bookmark URLs use the same official content host. However, the content repository's top-level README is not proof that a particular avatar package has a particular license. Each package's own metadata and included license files must be checked.

## 3. Avatar pipeline facts relevant to extraction

Overte's avatar documentation specifies glTF, GLB, and FBX as supported avatar model formats. An avatar package may include an FST file, model, textures, scripts, and related resources.

The Overte Avatar Exporter source contains a humanoid-to-Overte joint mapping and exporter checks. The checked source includes mappings for hips, spine, chest, head, neck, eyes, arms, legs, feet, toes, and finger joints. It also defines an upper limit of 256 user bones and validates required humanoid mappings.

This exporter is useful as a reference for skeleton naming and conversion, but it does not create a universal skin UV layout and does not imply that two avatars share compatible topology or UVs.

Sources:
- https://docs.overte.org/en/latest/create/avatars/package-avatar.html
- https://docs.overte.org/en/latest/create/avatars/avatar-standards.html
- https://github.com/overte-org/overte/blob/master/tools/unity-avatar-exporter/Assets/Editor/AvatarExporter/AvatarExporter.cs

## 4. Findings for HiFi Skin Extractor

### Confirmed

- The Overte source repository exposes an explicit built-in avatar inventory through `avatarbookmarks.json`.
- Six listed avatars reference individual FST packages on the official Overte content host.
- Woody uses an application resource URL, which requires a separate Qt resource-resolution step.
- Overte's exporter source contains concrete humanoid joint mapping and validation logic.
- The official content repository documents per-package license metadata in `package.json`.

### Not yet verified

- The actual bytes and SHA-256 hashes of the seven candidate FST files.
- Whether each FST points to FBX, glTF, or GLB.
- Whether model files contain complete geometry, UVs, skin weights, skeleton, morph targets, and animation.
- Which textures are skin/body/head textures versus clothing, eyes, hair, or other materials.
- Texture dimensions, channel layout, color space, and material assignments.
- Package-level license terms for each avatar.
- Whether Woody's FST and all dependencies can be extracted from the built application resource bundle or a corresponding source resource directory.

## 5. Extractor work required

1. Add a source-reference importer for the Overte avatar bookmark JSON format.
2. Treat each FST URL as a package root and resolve its model, texture, script, and animation dependencies recursively.
3. Support both external HTTP(S) assets and local Qt resource paths supplied from a user-selected Overte installation/build directory. Do not attempt to bypass access controls.
4. Store provenance per file: repository, commit/ref, original URL or resource path, retrieval timestamp, SHA-256, and license evidence.
5. Parse FST key/value metadata and retain all original fields, including unknown fields.
6. Decode glTF/GLB accessors and buffers to extract actual positions, normals, UVs, indices, JOINTS, WEIGHTS, inverse bind matrices, morph targets, and animation data.
7. Add FBX deep extraction through an optional backend (for example, Assimp or Blender batch mode); do not make Blender a mandatory runtime dependency for ordinary users.
8. Classify skin textures primarily through model material references and mesh assignments, not filenames alone.
9. Preserve original texture bytes and dimensions. Do not downscale source textures during extraction; optimization belongs to a later conversion/export stage.
10. Produce a human-reviewable asset manifest and a license report. Do not label a package as redistributable until its package-specific license is checked.

## 6. Acceptance criteria for the next audit stage

A candidate avatar is not considered extracted and validated until the pipeline has:
- retrieved the FST and all referenced dependencies;
- resolved the model and all material texture references;
- identified mesh primitives and UV sets;
- decoded vertex skinning attributes and skeleton hierarchy;
- recorded morph targets and animation references where present;
- computed SHA-256 for every retrieved file;
- captured package-level license evidence;
- generated a report with unresolved references and warnings.

At least two distinct avatar packages should pass this complete inspection before we claim that Overte provides a reusable sample set for NGVW.

## 7. References

- Overte avatar bookmarks: https://github.com/overte-org/overte/blob/master/interface/resources/avatar/bookmarks/avatarbookmarks.json
- Overte AvatarData resource lookup: https://github.com/overte-org/overte/blob/master/libraries/avatars/src/AvatarData.cpp
- Overte networking test asset reference: https://github.com/overte-org/overte/blob/master/tests/networking/src/ResourceTests.cpp
- Overte Unity Avatar Exporter: https://github.com/overte-org/overte/blob/master/tools/unity-avatar-exporter/Assets/Editor/AvatarExporter/AvatarExporter.cs
- Overte content repository and license policy: https://github.com/overte-org/overte-content
- Avatar package documentation: https://docs.overte.org/en/latest/create/avatars/package-avatar.html
- Avatar standards: https://docs.overte.org/en/latest/create/avatars/avatar-standards.html
