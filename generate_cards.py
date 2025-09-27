#!/usr/bin/env python3

import argparse
import os
import sys
import textwrap
from pathlib import Path
from typing import List

from bestiary.model import VocabEntry
from bestiary.words import parse_words_file
from bestiary.images import build_prompt, generate_image_google, write_placeholder_png
from bestiary.logeion import fetch_logeion_definitions
from bestiary.review import generate_review_html, serve_review_and_get_regen
from bestiary.exports import generate_csvs
from bestiary.util import ensure_media_dir, load_env, debug, ROOT


def main(argv: List[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="generate_cards",
        description="Hellenic Bestiary — generate Anki cards from Greek animal vocab",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """
            Workflow:
              1) Parse words.txt
              2) Fetch definitions (optional)
              3) Generate images
              4) Review/regenerate
              5) Export CSVs
            """
        ),
    )
    p.add_argument("--words", type=Path, default=ROOT / "words.txt", help="Path to words.txt")
    p.add_argument("--media-dir", type=Path, default=ROOT / "media", help="Output media directory")
    p.add_argument("--review-html", type=Path, default=ROOT / "review.html", help="Path to write review HTML")
    p.add_argument("--tag", default="animal_vocab", help="Tag to include in CSV outputs")
    p.add_argument("--dry-run", action="store_true", help="Skip network calls; create placeholder images")
    p.add_argument("--use-logeion", action="store_true", help="Fetch definitions from Logeion for each word")
    p.add_argument("--open-review", action="store_true", help="Open review HTML in default browser")
    p.add_argument("--serve-review", action="store_true", help="Start local server and wait for submit")
    p.add_argument("--port", type=int, default=8765, help="Port for local review server")
    p.add_argument(
        "--image-model",
        default="gemini-2.5-flash-image-preview",
        help="Google AI image-capable model name",
    )
    p.add_argument("--image-size", default="1024x1024", help="Image size, e.g., 1024x1024")
    p.add_argument("--image-retries", type=int, default=2, help="Retries for image generation")
    p.add_argument("--image-delay", type=float, default=1.0, help="Initial delay for retries (exponential backoff)")
    args = p.parse_args(argv)

    load_env()

    if not args.words.exists():
        print(f"Error: words file not found: {args.words}", file=sys.stderr)
        return 2

    ensure_media_dir(args.media_dir)

    debug("Parsing words file…")
    entries = parse_words_file(args.words)
    debug(f"Found {len(entries)} entries")

    if args.use_logeion and not args.dry_run:
        debug("Fetching definitions from Logeion…")
        for e in entries:
            primary, all_defs = fetch_logeion_definitions(e.greek_nominative)
            e.primary_english = primary
            e.all_definitions = all_defs
            debug(f"  {e.greek_nominative} → {primary or '(no definition)'}")

    api_key = os.environ.get("GOOGLE_API_KEY", "")
    for e in entries:
        img_path = args.media_dir / f"{e.ascii_basename}.png"
        if not img_path.exists():
            base_prompt = e.prompt_override or build_prompt(e.primary_english or e.greek_nominative)
            prompt = base_prompt
            e.prompt_used = prompt
            debug(f"Generating image for {e.greek_nominative} → {img_path.name}")
            if args.dry_run:
                debug("[img] dry-run: writing placeholder")
                write_placeholder_png(img_path)
            else:
                generate_image_google(
                    api_key,
                    prompt,
                    img_path,
                    model=args.image_model,
                    size=args.image_size,
                    retries=args.image_retries,
                    delay=args.image_delay,
                )
        else:
            debug(f"Image exists, skipping: {img_path.name}")

    debug("Writing review.html…")
    generate_review_html(args.review_html, entries, args.media_dir)

    if args.open_review and not args.serve_review:
        try:
            import webbrowser

            webbrowser.open(args.review_html.as_uri())
        except Exception as ex:
            debug(f"Could not open browser: {ex}")

    if args.serve_review:
        first = True
        while True:
            if first and args.open_review:
                try:
                    import webbrowser
                    webbrowser.open(f"http://127.0.0.1:{args.port}/")
                except Exception:
                    pass
                first = False
            debug(f"Serving review on http://127.0.0.1:{args.port}/ (waiting for submit)…")
            regen_values, updates, finalize = serve_review_and_get_regen(args.media_dir, args.port)
            debug(f"Selections received: {regen_values}; updates: {list(updates.keys())}; finalize={finalize}")

            # Apply updates to entries (translations and prompt overrides)
            if updates:
                by_base = {e.ascii_basename: e for e in entries}
                for base, fields in updates.items():
                    e = by_base.get(base)
                    if not e:
                        continue
                    if "primary" in fields and fields["primary"].strip():
                        e.primary_english = fields["primary"].strip()
                    if "alldefs" in fields and fields["alldefs"].strip():
                        e.all_definitions = fields["alldefs"].strip()
                    if "prompt" in fields and fields["prompt"].strip():
                        e.prompt_override = fields["prompt"].strip()

            if regen_values:
                debug("Regenerating selected images…")
                for e in entries:
                    if e.ascii_basename in regen_values:
                        base_prompt = e.prompt_override or build_prompt(e.primary_english or e.greek_nominative)
                        prompt = base_prompt
                        e.prompt_used = prompt
                        out_path = args.media_dir / f"{e.ascii_basename}.png"
                        debug(f"Regenerating image: {out_path.name}")
                        if args.dry_run:
                            debug("[img] dry-run: writing placeholder")
                            write_placeholder_png(out_path)
                        else:
                            generate_image_google(
                                api_key,
                                prompt,
                                out_path,
                                model=args.image_model,
                                size=args.image_size,
                                retries=args.image_retries,
                                delay=args.image_delay,
                            )

            # Refresh review HTML with latest state for next pass
            generate_review_html(args.review_html, entries, args.media_dir)

            if finalize:
                break

    debug("Writing CSV outputs…")
    image_csv = ROOT / "image_cards.csv"
    def_csv = ROOT / "definition_cards.csv"
    generate_csvs(entries, args.media_dir, image_csv, def_csv, args.tag)

    debug("Done. Generated image_cards.csv, definition_cards.csv, and media/ images.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
