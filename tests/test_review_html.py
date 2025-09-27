import tempfile
import unittest
from pathlib import Path

from bestiary.model import VocabEntry
from bestiary.review import generate_review_html


class TestReviewHtml(unittest.TestCase):
    def test_html_includes_defs(self):
        entries = [
            VocabEntry(greek_full="λέων, -οντος, ὁ", greek_nominative="λέων", ascii_basename="leon", primary_english="lion", all_definitions="lion; large cat"),
            VocabEntry(greek_full="κύων, -ωνος, ὁ", greek_nominative="κύων", ascii_basename="kyon", primary_english="dog", all_definitions="dog; hound"),
        ]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "review.html"
            generate_review_html(out, entries, Path(d) / "media")
            html = out.read_text(encoding="utf-8")
            self.assertIn("Definition", html)
            self.assertIn("lion", html)
            self.assertIn("details", html)
            self.assertIn("value='leon'", html)


if __name__ == "__main__":
    unittest.main()

