import os
from pathlib import Path


def debug(msg: str) -> None:
    print(msg)


def ensure_media_dir(media_dir: Path) -> None:
    media_dir.mkdir(parents=True, exist_ok=True)


def load_env() -> None:
    try:
        from dotenv import load_dotenv  # type: ignore
    except Exception:
        load_dotenv = None
    if load_dotenv is not None:
        load_dotenv(override=False)


ROOT = Path(__file__).resolve().parent.parent

