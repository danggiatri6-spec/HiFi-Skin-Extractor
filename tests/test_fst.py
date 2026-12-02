import tempfile
import unittest
from pathlib import Path

from hifi_skin_extractor.fst import parse_fst, referenced_files


class FstTests(unittest.TestCase):
    def test_parse_and_resolve_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "avatar.fst"
            path.write_text('filename = model.glb\ntexdir = textures\nmaterialMap = skin = head.png\n', encoding="utf-8")
            parsed = parse_fst(path)
            self.assertEqual(parsed["values"]["filename"], "model.glb")
            self.assertIn("model.glb", referenced_files(parsed))
            self.assertIn("head.png", referenced_files(parsed))


if __name__ == "__main__":
    unittest.main()
