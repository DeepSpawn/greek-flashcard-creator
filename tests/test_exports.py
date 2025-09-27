import tempfile
import unittest
from pathlib import Path

from bestiary.model import VocabEntry
from bestiary.exports import generate_csvs


class TestExports(unittest.TestCase):
    def test_csv_outputs(self):
        entries = [
            VocabEntry("λέων, -οντος, ὁ", "λέων", "leon", "lion", "lion; big cat"),
            VocabEntry("κύων, -ωνος, ὁ", "κύων", "kyon", "dog", "dog; hound"),
        ]
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            img_csv = d / "image_cards.csv"
            def_csv = d / "definition_cards.csv"
            generate_csvs(entries, d / "media", img_csv, def_csv, "animal_vocab")
            img = img_csv.read_text(encoding="utf-8")
            defs = def_csv.read_text(encoding="utf-8")
            self.assertIn("<img src='leon.png'>", img)
            self.assertIn("lion", img)
            self.assertIn("dog; hound", defs)


if __name__ == "__main__":
    unittest.main()

