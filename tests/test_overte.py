import unittest

from hifi_skin_extractor.overte import (
    OverteSourceError,
    _safe_relative,
    parse_avatar_index,
    parse_fst_text,
)


class OverteSourceTests(unittest.TestCase):
    def test_parse_avatar_index(self):
        index = {
            "Kim": {"location": "/Avatars/Kim"},
            "Mason": {"location": "/Avatars/Mason"},
            "Bad": {"location": "/Avatars/../private"},
            "Malformed": {},
        }
        self.assertEqual(
            parse_avatar_index(index),
            [
                {"name": "Kim", "location": "/Avatars/Kim"},
                {"name": "Mason", "location": "/Avatars/Mason"},
            ],
        )

    def test_fst_repeated_keys_are_preserved(self):
        values = parse_fst_text(
            "name = Kim\ntype = body+head\n"
            "joint = jointEyeLeft = LeftEye\n"
            "joint = jointEyeRight = RightEye\n"
            "bs = JawOpen = mouth_open = 0.5\n"
        )
        self.assertEqual(values["name"], ["Kim"])
        self.assertEqual(len(values["joint"]), 2)
        self.assertEqual(values["bs"], ["JawOpen = mouth_open = 0.5"])

    def test_reject_path_traversal(self):
        for path in ("../escape", "/absolute/file", "textures/../../outside"):
            with self.subTest(path=path):
                with self.assertRaises(OverteSourceError):
                    _safe_relative(path)

    def test_accept_package_relative_path(self):
        self.assertEqual(_safe_relative("fbx/Kim.fbx"), "fbx/Kim.fbx")


if __name__ == "__main__":
    unittest.main()
