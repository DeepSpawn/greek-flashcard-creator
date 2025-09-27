import unicodedata


def strip_diacritics(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def greek_to_ascii_slug(word: str) -> str:
    w = strip_diacritics(word.lower())
    table = {
        "ά": "a", "α": "a",
        "β": "b",
        "γ": "g",
        "δ": "d",
        "έ": "e", "ε": "e",
        "ζ": "z",
        "η": "e",
        "θ": "th",
        "ί": "i", "ι": "i",
        "κ": "k",
        "λ": "l",
        "μ": "m",
        "ν": "n",
        "ξ": "x",
        "ό": "o", "ο": "o",
        "π": "p",
        "ρ": "r",
        "ς": "s", "σ": "s",
        "τ": "t",
        "ύ": "y", "υ": "y",
        "φ": "ph",
        "χ": "ch",
        "ψ": "ps",
        "ώ": "o", "ω": "o",
        "ʼ": "", "'": "",
        "᾽": "",
    }
    out = []
    for ch in w:
        out.append(table.get(ch, ch))
    slug = "".join(out)
    safe = []
    for ch in slug:
        if ch.isalnum():
            safe.append(ch)
        elif ch in ["-", "_"]:
            safe.append(ch)
        elif ch.isspace() or ch == ",":
            safe.append("-")
    cleaned = "".join(safe)
    while "--" in cleaned:
        cleaned = cleaned.replace("--", "-")
    return cleaned.strip("-") or "word"

