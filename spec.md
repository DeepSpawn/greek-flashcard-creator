Application Specification: "Hellenic Bestiary" Anki Card Generator
1. Overview
A Python script that ingests a text file of Ancient Greek animal vocabulary, translates the words using the Perseus Digital Library, generates stylized images using Google's AI (Gemini image-capable model), facilitates a user review step, and finally exports two Anki-compatible CSV files.

2. Core Workflow
Initialization: The user prepares a words.txt file and a .env file with their Google API key.

Execution: The user runs the main Python script from their terminal (python generate_cards.py).

Phase 1: Processing & Generation:

The script parses words.txt.

For each Greek word, it queries the Perseus API for English translations.

It isolates the primary animal-related translation and constructs a prompt.

It calls a Google Gemini image-capable model to generate a stylized image for each word. All images are saved to a ./media/ output folder.

Phase 2: User Review:

Once all images are generated, the script creates a local review.html file and opens it in the user's default web browser.

This page displays each Greek word alongside its generated image and provides:
- Editable fields for Primary translation and All definitions.
- A Prompt override field (pre-filled with the prompt used to generate the current image).
- A "Regenerate" checkbox per row to re-generate the image using updated values.
- Two submit buttons: "Save + Review Again" to loop another review pass, and "Finalize and Export" to end review.

The user reviews the images, checks the boxes for any they want to redo, and clicks a "Submit" button on the HTML page.

Phase 3: Finalization & Export:

The script processes translation and prompt corrections and regenerates the selected images, overwriting the old ones. The review process can repeat until the user clicks Finalize, after which CSVs are generated.

It then generates two final output files in the root directory: image_cards.csv and definition_cards.csv.

A confirmation message is printed to the console, and the script terminates.

3. Component Breakdown
3.1. Input Processing

Source File: A plain text file named words.txt.

Format: One vocabulary entry per line. Example: λέων, -οντος, ὁ.

Parsing Logic: For each line, the script must:

Extract the nominative singular form (the first word, e.g., λέων) for use in API calls and image filenames.

Retain the full, original string (e.g., λέων, -οντος, ὁ) for use in the Anki card fields.

3.2. Translation Module (Perseus API)

Target: The Perseus Digital Library's word lookup tools. This will likely be accomplished by making HTTP requests to the appropriate Perseus URL and parsing the resulting HTML/XML, as a formal JSON API may not be available.

Logic:

For a given word (e.g., δράκων), fetch all dictionary entries.

Identify the Primary Translation by selecting the first definition or prioritizing one with keywords like 'serpent', 'animal', etc. This will be used for the image card.

Compile a Full Definitions List by concatenating all short definitions into a single text string (e.g., "1. serpent 2. dragon 3. a specific constellation"). This will be used for the text-only card.

3.3. Image Generation Module (Google AI)

API: Google AI (Gemini image-capable model, e.g., `gemini-2.5-flash-image-preview`).

Prompt Template: The prompt should be structured to achieve the desired style. For example:

An illustration of a {primary_translation}, in the style of an ancient Greek red-figure vase painting, black background, simple form.

Output: Images will be saved to a ./media/ directory.

File Naming: To ensure Anki compatibility and avoid conflicts, filenames should be simple and derived from the Greek word, e.g., leon.png, hippos.png.

3.4. Anki Export Module
The script will generate two separate CSV files.

File 1: image_cards.csv

Purpose: Creates the two primary, image-based flashcards.

Anki Note Type Fields: GreekFull, EnglishPrimary, Image, Tags

CSV Columns:

Full Greek entry (e.g., "ἵππος, -ου, ὁ")

Primary English translation (e.g., "horse")

Image reference field (e.g., "<img src='hippos.png'>"")

Tags (e.g., "animal_vocab")

File 2: definition_cards.csv

Purpose: Creates the secondary, text-only definition card.

Anki Note Type Fields: GreekFull, AllMeanings, Tags

CSV Columns:

Full Greek entry (e.g., "δράκων, -οντος, ὁ")

Concatenated string of all definitions.

Tags (e.g., "animal_vocab")

4. Technical Stack & Configuration
Language: Python 3.x

Key Libraries:

google-genai: For interacting with Gemini models that return images.

requests & beautifulsoup4: For querying and parsing the Perseus website.

python-dotenv: For managing API keys.

csv: For writing the output files.

Configuration: A .env file in the root directory with an API key.

# .env
GOOGLE_API_KEY="your-api-key-here"
5. Future Enhancements
LLM Translation: Integrate a fallback to an LLM (like Gemini or GPT) if a Perseus entry is not found or is unsatisfactory.

Web Interface: Rebuild the script as a simple Flask or FastAPI web application for a more user-friendly interface.

.apkg Export: Add a library like genanki to allow for direct export to a self-contained Anki package, bundling the media and notes into a single file.
