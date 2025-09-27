import time
import os
from pathlib import Path
from typing import Optional

from .util import debug


def build_prompt(primary_english: str) -> str:
    return (
        f"An illustration of a {primary_english}, in the style of an ancient Greek "
        f"red-figure vase painting, black background, simple form."
        f"The focus should be on the {primary_english}, no other embellishments"
    )


def write_placeholder_png(path: Path) -> None:
    png_bytes = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
        b"\x00\x00\x00\x0cIDAT\x08\x99c``\xf8\x0f\x00\x01\x01\x01\x00\x18\xdd\x8f\x89\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    path.write_bytes(png_bytes)


def _write_image_bytes(out_path: Path, data: bytes) -> None:
    out_path.write_bytes(data)


def generate_image_google(
    api_key: str,
    prompt: str,
    out_path: Path,
    *,
    model: str = "gemini-2.5-flash-image-preview",
    size: str = "1024x1024",
    retries: int = 2,
    delay: float = 1.0,
) -> None:
    """
    Generate an image using Google AI (Gemini) preview image model and save it to out_path.

    Uses the new google-genai SDK. Expects an API key via param or the
    GOOGLE_API_KEY environment variable.
    """
    debug(f"[img] generate → file={out_path.name} model={model} size={size}")
    if not api_key:
        api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        debug("[img] no GOOGLE_API_KEY; writing placeholder")
        write_placeholder_png(out_path)
        return

    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        try:
            debug(f"[img] attempt {attempt + 1}/{retries + 1}")

            # Lazy import of the Google AI SDK
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)  # type: ignore[call-arg]
            resp = client.models.generate_content(model=model, contents=[prompt])

            # Extract first image bytes from response
            data: Optional[bytes] = None
            candidates = getattr(resp, "candidates", None) or []
            if candidates:
                content = getattr(candidates[0], "content", None)
                parts = getattr(content, "parts", None) or []
                for part in parts:
                    # Prefer image first
                    inline = getattr(part, "inline_data", None)
                    if inline is not None:
                        data = getattr(inline, "data", None)
                        if data:
                            break
                # If we didn't find image bytes, ignore text parts for now

            if data:
                _write_image_bytes(out_path, data)
                debug(f"[img] wrote {out_path.name} ({len(data)} bytes)")
                return

            raise RuntimeError("No image data returned by Gemini response")
        except Exception as e:  # noqa: BLE001
            last_err = e
            debug(f"[img] error on attempt {attempt + 1}: {e}")
            if attempt < retries:
                time.sleep(delay * (2**attempt))
            else:
                break

    debug(f"[img] giving up; writing placeholder ({last_err})")
    write_placeholder_png(out_path)
