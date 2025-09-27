import tempfile
import unittest
from pathlib import Path

from bestiary.words import parse_words_file


class TestWordsParsing(unittest.TestCase):
    def test_parse(self):
        data = """
λέων, -οντος, ὁ
κύων, -ωνος, ὁ
        """.strip()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "words.txt"
            path.write_text(data, encoding="utf-8")
            entries = parse_words_file(path)
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[0].greek_nominative, "λέων")
            self.assertEqual(entries[1].ascii_basename, "kyon")


if __name__ == "__main__":
    unittest.main()

