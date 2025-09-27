from pathlib import Path
from typing import List

from .model import VocabEntry
from .translit import greek_to_ascii_slug
from .util import debug


def parse_words_file(words_path: Path) -> List[VocabEntry]:
    entries: List[VocabEntry] = []
    for i, raw in enumerate(words_path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        first = line.split(",")[0].strip()
        first = first.split()[0] if first else line.split()[0]
        if not first:
            debug(f"Warning: could not parse nominative on line {i}: {line}")
            first = line
        ascii_base = greek_to_ascii_slug(first)
        entries.append(
            VocabEntry(greek_full=line, greek_nominative=first, ascii_basename=ascii_base)
        )
    return entries

