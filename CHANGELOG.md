# Changelog

## 0.3.0
- Add bulk retrieval of every package in the official Overte Avatar index.
- Preserve all package files, including alternate model formats and editable artifacts.
- Add corpus-level report and continue after individual package failures.
- Preserve original texture bytes without resizing or recompression.


## 0.2.0 - Overte package retrieval

- Add public Overte content repository package downloader.
- Resolve package resource metadata to its main FST, then follow FST model and texture-directory references.
- Preserve repeated FST fields including joint indices and blendshape mappings.
- Download only selected runtime files by default; optional source artifacts are opt-in.
- Record Git blob IDs, SHA-256 hashes, license metadata and skipped-file reasons.
- Add path-traversal and download-host allowlist checks.
- Expand Overte source audit with verified Kim, Mason, Summer and Woody package references.

## 0.1.0 - Initial MVP

- Add local asset scanner and FST descriptor parser.
- Add glTF 2.0 JSON and GLB container inspection.
- Extract referenced and embedded image files without recompression.
- Inventory mesh attributes/UV sets, materials, skins, skeleton nodes, morph targets and animation metadata.
- Emit JSON reports with source paths, SHA-256, classification candidates and warnings.
- Add unit tests and GitHub Actions test workflow.
