import json
import struct
import tempfile
import unittest
from pathlib import Path

from hifi_skin_extractor.gltf import inspect_gltf


class GltfTests(unittest.TestCase):
    def test_extract_external_image_and_inventory_uv_skin(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "skin.png").write_bytes(b"fake-png-data")
            doc = {"asset": {"version": "2.0"}, "images": [{"uri": "skin.png"}],
                "textures": [{"source": 0}],
                "materials": [{"name": "Body", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}],
                "accessors": [{"count": 24}],
                "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 0}}]}],
                "nodes": [{"name": "Root"}, {"name": "Hips", "children": [2]}, {"name": "Head"}],
                "skins": [{"joints": [1, 2], "skeleton": 0}]}
            (root / "avatar.gltf").write_text(json.dumps(doc), encoding="utf-8")
            result = inspect_gltf(root / "avatar.gltf", root / "out")
            self.assertEqual(result["meshes"][0]["primitives"][0]["uv_sets"], ["TEXCOORD_0"])
            self.assertEqual(result["skins"][0]["joint_names"], ["Hips", "Head"])
            self.assertEqual(result["images"][0]["roles"], ["base_color"])
            self.assertTrue(Path(result["images"][0]["extracted_path"]).is_file())

    def test_glb_json_chunk(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            doc = json.dumps({"asset": {"version": "2.0"}}).encode()
            doc += b" " * ((4 - len(doc) % 4) % 4)
            total = 12 + 8 + len(doc)
            glb = struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(doc), b"JSON") + doc
            path = root / "minimal.glb"
            path.write_bytes(glb)
            result = inspect_gltf(path, root / "out")
            self.assertEqual(result["asset"]["version"], "2.0")


if __name__ == "__main__":
    unittest.main()
