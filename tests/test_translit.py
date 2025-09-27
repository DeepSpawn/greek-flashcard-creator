import unittest

from bestiary.translit import greek_to_ascii_slug


class TestTransliteration(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(greek_to_ascii_slug("λέων"), "leon")
        self.assertEqual(greek_to_ascii_slug("κύων"), "kyon")
        self.assertEqual(greek_to_ascii_slug("ἵππος"), "ippos")


if __name__ == "__main__":
    unittest.main()

