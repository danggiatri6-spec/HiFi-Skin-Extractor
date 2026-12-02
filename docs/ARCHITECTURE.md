# Architecture and MVP decisions

## Goal

A standalone, independent repository that inventories legally accessible HiFi-family avatar packages and extracts skin/material image assets for later conversion into the NGVW target avatar pipeline. The first implementation target is Overte.

## Pipeline

1. Recursively inventory FST descriptors, glTF/GLB/FBX/OBJ models and common texture files.
2. Parse FST key/value fields and resolve safe in-root references.
3. Parse glTF 2.0 JSON or GLB JSON/BIN chunks.
4. Map material texture slots to image sources and copy image bytes without recompression.
5. Inventory mesh attributes and UV set identifiers, node hierarchy, skin joint lists, morph target counts and animation metadata.
6. Emit machine-readable JSON with source paths, SHA-256, classification candidates and warnings.

## Key decisions

- **Independent repository:** no dependency on Overte source checkout, NGVW or UVW project trees.
- **Overte first:** implement and validate actual Overte avatar packages before broadening to Vircadia/Tivoli.
- **UV conversion is downstream:** preserve source UV metadata, but do not reject assets because their UV layout differs from the eventual unified avatar UV.
- **Preserve source evidence:** original files are not modified; extracted images are byte-for-byte copies.
- **No false certainty:** filename/material-name classification is marked heuristic and requires review.
- **No external runtime dependencies in MVP:** Python standard library only, to make initial validation and later Windows packaging simpler.
- **Safe paths:** external image and FST references must remain under the selected scan root; remote URIs are not downloaded.

## Non-goals for 0.1

Texture baking, UV remapping, mesh conversion, skeleton retargeting, avatar rendering, DRM circumvention, and a graphical interface.

## Next engineering gate

Run against at least two real Overte avatar packages (including one with a textured skinned mesh), compare report entries against the source package manually, and add sanitized regression fixtures before declaring extraction coverage reliable.
