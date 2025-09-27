import csv
from pathlib import Path
from typing import List

from .model import VocabEntry


def generate_csvs(entries: List[VocabEntry], media_dir: Path, image_csv: Path, def_csv: Path, tag: str) -> None:
    with image_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for e in entries:
            primary = e.primary_english or ""
            img_filename = f"{e.ascii_basename}.png"
            img_field = f"<img src='{img_filename}'>"
            w.writerow([e.greek_full, primary, img_field, tag])

    with def_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        for e in entries:
            all_defs = e.all_definitions or ""
            w.writerow([e.greek_full, all_defs, tag])

