# Hellenic Bestiary — Implementation Tasks

Status legend: [ ] pending, [~] in progress, [x] done

## Project Setup
- [x] Create task list and start plan
- [x] Scaffold Python entry script `generate_cards.py`
- [x] Add `requirements.txt` with dependencies
- [x] Ensure `.env` loading for `GOOGLE_API_KEY`
- [x] Create `media/` output directory if missing

## Input Processing
- [x] Read `words.txt`
- [x] Parse each line into:
  - [x] Nominative form (first word)
  - [x] Full original string (entire line)
- [x] Transliterate Greek nominative to ASCII-safe filename (e.g., λέων → leon)
- [ ] Validate input; skip/flag malformed lines

## Perseus Translation
- [x] Fetch entries for a given Greek word from Perseus (stub)
- [x] Parse HTML via Logeion (BeautifulSoup)
- [ ] Extract primary translation (prioritize animal-related terms; fallback to first)
- [ ] Concatenate all short definitions into a single string
- [ ] Handle network errors and missing entries gracefully
  - [x] Use browser-like UA and meta fallbacks
  - [x] Prefer Logeion JSON API (`/detail`) over HTML

## Prompt & Image Generation (Google AI)
- [x] Build prompt template using primary translation (stub)
- [x] Initialize Google AI client (Gemini image-capable model)
- [x] Generate image per word; save as `./media/<ascii_name>.png` (real call with fallback)
- [x] Handle rate limits / retries (exponential backoff)
- [x] CLI for model/size/retries/delay
- [x] Add debug logging to trace image generation flow

## Review Step
- [x] Generate local review page listing word + image + "Regenerate" checkbox
- [x] Serve review page on `localhost` and capture form submission
- [x] Regenerate selected images and overwrite
- [x] Show primary definition and expandable all-definitions on review page
- [x] Add inline edits for primary/all-defs and prompt override
- [x] Apply edits to subsequent regeneration and CSV export
- [x] Support multi-pass review loop with Finalize

## Export CSVs
- [x] Generate `image_cards.csv` with columns:
  - [ ] GreekFull
  - [ ] EnglishPrimary
  - [ ] Image (e.g., `<img src='hippos.png'>`)
  - [ ] Tags (default `animal_vocab`)
- [x] Generate `definition_cards.csv` with columns:
  - [ ] GreekFull
  - [ ] AllMeanings
  - [ ] Tags
- [x] Escape CSV correctly and ensure UTF-8

## CLI & UX
- [x] CLI options: `--words`, `--tag`, `--media-dir`, `--port`, `--open-review`, `--serve-review`
- [x] Clear console progress + final confirmation message

## Testing & Validation
- [x] Dry-run mode (skip network calls, write placeholders)
- [x] Unit tests for Logeion parsing (JSON fixtures)

## Future Enhancements (from spec)
- [ ] LLM fallback when Perseus fails
- [ ] Flask/FastAPI web app
- [ ] `.apkg` export via `genanki`

---

Progress log
- Initialized tasks and began scaffolding entry script.
- Implemented scaffold: parse words, transliterate, create placeholders, write review.html.
- Added stubs for Perseus and Google image generation.
- Implemented Logeion lookup integration, review server, regeneration, and CSV export.
