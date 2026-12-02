# Format support matrix

| Format | Discovery | Deep inventory | Texture extraction | Notes |
|---|---:|---:|---:|---|
| FST | Yes | Partial | References only | Parses common key/value fields; engine-specific materialMap forms need fixtures |
| glTF 2.0 | Yes | Yes | Yes | External/data URI images; accessor/UV/skin/animation metadata |
| GLB 2.0 | Yes | Yes | Yes | JSON and first embedded BIN buffer image bufferViews |
| FBX | Yes | No | No | Listed for follow-up; no Blender dependency in MVP |
| OBJ | Yes | No | No | Listed for follow-up |

## glTF limitations

This version inventories accessor metadata but does not decode vertex/index buffers. For GLB embedded image extraction, the image bufferView must refer to the first embedded BIN buffer. External buffer payloads are not decoded in this version.

The parser intentionally skips remote image URIs and references that escape the selected asset root. Unsupported or missing sources are represented in the report.
