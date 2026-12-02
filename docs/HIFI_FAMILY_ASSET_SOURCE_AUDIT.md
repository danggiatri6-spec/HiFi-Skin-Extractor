# HiFi Family Skin Asset Source Audit

**Date:** 2026-12-02  
**Status:** Preliminary source audit; no assets copied into this repository.

## Executive finding

There is a second useful source beyond the current Overte live avatar index: the public repository
[`overte-org/overte-content`](https://github.com/overte-org/overte-content), a fork of the Overte content corpus.
Its Git tree contains 18 avatar folders. Several contain original FBX/FST packages, source/artifact files,
and explicitly named human skin textures. This is a verified lead for expanding the extractor's corpus.

This is not evidence that every item is freely reusable. Each avatar and each bundled clothing/accessory
texture must be checked against its own metadata and license evidence before redistribution or conversion.

## Verified candidate assets

Repository tree:  
https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars

| Avatar | Evidence in repository | Preliminary assessment |
|---|---|---|
| Mike | `fbx/Mike.fbx`, `fbx/Mike.fst`; `skin_male_african_middleage.png`; `skin_male_african_middleage_NRM.png`; source artifacts | Strong male skin candidate. `resource.json` identifies author Haptic Monkey and license CC0. |
| Sean | `fbx/Sean.fbx`, `fbx/Sean.fst`; `young_lightskinned_male_diffuse2.png` | Strong male skin candidate. Resource metadata identifies Haptic Monkey / CC0; confirm full source and texture attribution before reuse. |
| Kim | FBX/FST plus source Blend/MHX2 artifacts; `young_lightskinned_female_diffuse3.png` | Strong female skin candidate. Artifact license says model CC0, while clothing/accessories have separate CC BY terms. |
| Tanya | FBX/FST plus source Blend/MHX2 artifacts; `young_darkskinned_female_diffuse.png` | Strong female skin candidate. Artifact license says model CC0; dress is separately CC BY 4.0. |
| Summer | FBX/FST plus source Blend/MHX2 artifacts; `young-caucasion-female-EHSPC-001.png` | Female skin candidate. Artifact license says model CC0; several clothing/accessory components have separate CC BY terms. |
| Mason | FBX/FST plus source Blend/MHX2 artifacts; `middleage_darkskinned_female_diffuse.png` | Texture is present, but its filename suggests a female skin texture bundled with a male avatar package. Must inspect material assignment before classifying. |

Useful exact folders:
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Mike
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Sean
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Kim
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Tanya
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Summer
- https://github.com/overte-org/overte-content/tree/master/Bazaar/Avatars/Mason

## License evidence inspected

- `Mike/resource.json`: author Haptic Monkey, author license field CC0. Its `artifacts/license.txt` is descriptive character text, not a separate legal license.
- `Sean/resource.json`: author Haptic Monkey, author license field CC0.
- `Kim/artifacts/license.txt`: model CC0 by Haptic Monkey; lace choker, blouse, winter boots, and tight jeans separately attributed under CC BY 3.0.
- `Tanya/artifacts/license.txt`: model CC0 by Haptic Monkey; dress CC BY 4.0 by Mindfront.
- `Summer/artifacts/license.txt`: model CC0 by Haptic Monkey; shirt, shoes, bracelet, trousers, and fingernails have separate CC BY attributions.
- `Mason/artifacts/license.txt`: model CC0 by Haptic Monkey; glasses CC BY 3.0 by Elvaerwyn.

Important: a model-level CC0 statement does not automatically relicense third-party clothing, hair, footwear, or other included components. The extractor must retain per-file and per-component attribution evidence. Do not infer a license from public downloadability alone.

## Technical implications for the extractor

1. Add an Overte-content repository source mode that walks the repository Git tree once, rather than recursively calling the Contents API for each folder.
2. Discover avatar packages from `Bazaar/Avatars/*/resource.json`, then resolve each `main` FST path and its referenced FBX/GLB and texture paths.
3. Include `artifacts/` only as an optional source-preservation tier. It may contain Blend, MHX2, license notes, and original texture sources not present in the runtime package.
4. Preserve original bytes, relative paths, SHA-256, source commit SHA, source URL, and license evidence. Do not resize, recompress, rename, or convert source textures during acquisition.
5. Add a later inspection stage that parses FBX/GLB materials and records which mesh/material uses each texture. A filename containing “skin” is a candidate label, not proof of actual head/body material assignment.
6. Report separate states: discovered, downloaded, structurally parsed, material-mapped, license-reviewed. Never call a file a reusable skin template until its material and UV usage are verified.

## Other HiFi-family sources checked

### Tivoli

The archived public repository `tivolicloud/unity-avatar-exporter` is an avatar export tool, not a corpus of human skin assets. Tivoli's documentation says users start with an avatar model in Unity, export an FST package, and upload their own model files to their account. Therefore this is useful for format compatibility, but not yet a verified public skin library.

- https://github.com/tivolicloud/unity-avatar-exporter
- https://tivolicloud.github.io/docs/avatars/unity-avatar-exporter/get-started/

### High Fidelity / Vircadia tooling

- `roxanneskelly/hifi-makehuman-skeleton` contains a High Fidelity MakeHuman skeleton and workflow instructions; its repository tree does not contain a ready-made human skin texture corpus.
- `Menithal/Blender-Metaverse-Addon` provides High Fidelity/Vircadia FBX/FST export and avatar conversion tooling; its repository is tooling and test fixtures, not a reusable skin library.

References:
- https://github.com/roxanneskelly/hifi-makehuman-skeleton
- https://github.com/Menithal/Blender-Metaverse-Addon

## Next verification tasks

1. Inspect the FST files for Mike, Sean, Kim, Tanya, Summer, and Mason to enumerate skeleton, blendshape, and texture references.
2. Parse their FBX/GLB files to establish mesh count, UV sets, material slots, and exact skin texture assignment.
3. Verify source image dimensions and color-space/normal-map roles without modifying source files.
4. Resolve the Femmebunny broken path in the current live-index downloader using the actual repository tree: the tree contains `Femmebunny.fst` with capital B, while the earlier failed run requested `Femmebunny.fst` under a different case/path. Do not hard-code a workaround until the package metadata is checked.
5. Implement the Git-tree based repository walker and rate-limit-aware retries before another full corpus run.

## Audit limitations

This is a repository-tree and metadata audit, not a completed 3D asset inspection. It does not yet prove that the candidate textures are assigned to the visible skin mesh, that head and body use the same UV layout, or that all upstream contributors permit unrestricted redistribution.


## Follow-up: FST metadata spot-check

The six candidate FST files (Mike, Sean, Kim, Tanya, Summer, Mason) were fetched and compared.

Observed in all six:
- `type = body+head`: the runtime package is declared as a combined body-and-head avatar, not separate head/body avatar packages.
- `filename = <avatar>.fbx` and `texdir = textures`.
- Standard HiFi joint mappings for eyes, neck, hands, hips, spine, and head.
- Facial blendshape mappings for jaw, lips, smile, brows, and eye blink.

Important quality warning:
- The Mike FST begins with `name = Sean`, although its resource metadata and file names identify Mike.
- The six FSTs contain highly similar jointIndex and blendshape mappings, including repeated mesh labels such as `Male_casualsuit06`, `Short02`, and `Body`. This may be legitimate shared rigging or copied metadata; it must be checked against the actual FBX node/material names.
- The FSTs do not themselves establish whether the face and body use one texture, separate textures, or shared UVs. The referenced FBX must be parsed.

Therefore these are verified combined-avatar packages with skin-texture candidates, but not yet verified separable head/body skin templates. The FST data alone is insufficient to claim UV compatibility with a future unified avatar.

