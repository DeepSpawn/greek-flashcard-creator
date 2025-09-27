import json
import unittest
from pathlib import Path

from bestiary.logeion import parse_logeion_detail_json


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class TestLogeionParsing(unittest.TestCase):
    def load_json(self, name: str):
        return json.loads((FIXTURES / name).read_text(encoding="utf-8"))

    def test_parse_api_kuon(self):
        data = self.load_json("api_kuon.json")
        primary, all_defs = parse_logeion_detail_json(data)
        self.assertIsNotNone(all_defs, "Should produce concatenated definitions")
        text = (all_defs or "").lower()
        self.assertTrue(
            any(word in text for word in ["dog", "hound"]),
            f"Expected dog-like gloss in: {text[:200]}…",
        )
        if primary:
            self.assertLessEqual(len(primary.split()), 5)

    def test_parse_api_leon(self):
        data = self.load_json("api_leon.json")
        primary, all_defs = parse_logeion_detail_json(data)
        self.assertIsNotNone(all_defs)
        text = (all_defs or "").lower()
        self.assertIn("lion", text)
        if primary:
            self.assertIn("lion", primary.lower())


if __name__ == "__main__":
    unittest.main()
