import unittest

from bestiary.images import build_prompt


class TestPrompt(unittest.TestCase):
    def test_prompt_contains_terms(self):
        p = build_prompt("lion")
        self.assertIn("lion", p)
        self.assertIn("red-figure", p)


if __name__ == "__main__":
    unittest.main()

