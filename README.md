Hellenic Bestiary — Generate Anki cards from Greek animal vocab.

Quick start
- Get a Google AI Studio API key.
- Create a `.env` with:
  - `GOOGLE_API_KEY=your-api-key`
- Put entries in `words.txt` (one per line).

Run
`python generate_cards.py --use-logeion --serve-review --open-review`

Notes
- Images are generated via Google Gemini image-capable model (`--image-model` defaults to `gemini-2.5-flash-image-preview`).
- Review page lets you edit translations and set a prompt override; check Regenerate to apply changes to the image.
- You can iterate through multiple review passes. Use "Save + Review Again" to continue refining; click "Finalize and Export" to write the CSVs.
- Use `--dry-run` to skip network and create placeholders.
