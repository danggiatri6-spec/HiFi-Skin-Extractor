# Overte Full Avatar Corpus Extraction

**Source repository:** overte-org/overte-content  
**Index:** Bazaar/Avatars/index.json  
**Audited index size:** 18 package entries. The extractor reads the live index at execution time.

## Scope

The bulk command retrieves every file in each indexed package, not only the FST-selected runtime model and texture directory. It retains, when present:

- package descriptors and FST files;
- FBX, GLB, and alternate model exports;
- all skin, face, eye, hair, clothing, normal, roughness, metallic, AO, and auxiliary texture files;
- editable source artifacts such as Blend and MHX2;
- license, attribution, and other package metadata;
- all other package-local files.

Original bytes are preserved. Source images are not resized, recompressed, renamed, or converted.

## Command

```bash
python -m pip install -e .
hifi-skin-extractor fetch-all-overte-avatars -o ./overte-avatar-corpus
```

The default per-file limit is 512 MB. Override it with `--max-file-mb`. The command continues after an individual package failure and records the failure in the corpus report.

## Output

- One directory per indexed Avatar package, preserving its relative file structure.
- One `package-report.json` per package, containing hashes, source paths, license evidence, and download statuses.
- One root `corpus-report.json` with package totals and aggregate downloaded file/byte counts.

## Interpretation and limitations

- The index contains full avatars as well as outfit and specialized-avatar packages. It is not a list of 18 naked skin templates.
- A texture filename does not prove that it is a head or body skin. Material-to-mesh assignment still requires model decoding.
- The current extraction stage retrieves original FBX/GLB/source files but does not yet deeply decode FBX geometry, UV coordinates, skin weights, skeletons, or material assignments.
- License and attribution must be evaluated per file/component; do not assume one package-wide license.
- Only public GitHub resources are accessed. No DRM, encryption, authentication, or access-control bypass is performed.
