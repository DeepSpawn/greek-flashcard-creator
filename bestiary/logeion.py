from typing import Iterable, List, Optional, Tuple, Any, Dict


def _score_primary(defs: Iterable[str]) -> Optional[str]:
    animal_keywords = [
        "animal", "beast", "serpent", "dragon", "horse", "dog", "lion", "bird",
        "fish", "bull", "cow", "bear", "boar", "wolf", "fox", "goat", "ram",
        "sheep", "pig", "cat", "mouse", "deer", "elephant", "camel", "hippopotamus",
        "crocodile", "eagle", "hawk", "owl", "dolphin", "whale", "seal",
    ]
    best = None
    for d in defs:
        dt = d.strip().lower()
        if not dt:
            continue
        if any(kw in dt for kw in animal_keywords):
            return d.strip()
        if best is None:
            best = d.strip()
    return best


def parse_logeion_html(html: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        from bs4 import BeautifulSoup  # type: ignore
    except Exception:
        return None, None
    soup = BeautifulSoup(html, "html.parser")
    candidates: List[str] = []
    for el in soup.select(".shortdef"):
        t = el.get_text(" ", strip=True)
        if t:
            candidates.append(t)
    for el in soup.select("#lsj, section#lsj, [data-source='lsj'], [data-dictionary='lsj']"):
        t = el.get_text(" ", strip=True)
        if t:
            candidates.append(t)
    for sel in [".entry", "#content", "main", "header"]:
        for el in soup.select(f"{sel}"):
            t = el.get_text(" ", strip=True)
            if t and ";" in t:
                parts = [p.strip() for p in t.split(";") if p.strip()]
                for p in parts:
                    if 2 <= len(p.split()) <= 8:
                        candidates.append(p)
    for sel in ["meta[name='description']", "meta[property='og:description']"]:
        for el in soup.select(sel):
            content = (el.get("content") or "").strip()
            if content:
                candidates.append(content)
    glosses: List[str] = []
    seps = [";", ",", " · ", "·", " — ", "—"]
    for c in candidates:
        chunk = [c]
        for sep in seps:
            c2: List[str] = []
            for piece in chunk:
                c2.extend([s.strip() for s in piece.split(sep)])
            chunk = c2
        for g in chunk:
            if g and 1 <= len(g) <= 64 and not any(ch.isdigit() for ch in g[:4]):
                glosses.append(g)
    seen = set()
    uniq: List[str] = []
    for g in glosses:
        k = g.lower()
        if k not in seen:
            seen.add(k)
            uniq.append(g)
    if not uniq:
        return None, None
    primary = _score_primary(uniq)
    all_defs = "; ".join(uniq)
    return (primary, all_defs)


def parse_logeion_detail_json(data: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
    try:
        detail = data.get("detail") or {}
    except Exception:
        return None, None
    candidates: List[str] = []
    shortdefs = detail.get("shortdef") or []
    if isinstance(shortdefs, list):
        for s in shortdefs:
            if isinstance(s, str) and s.strip():
                candidates.append(s.strip())
    try:
        from bs4 import BeautifulSoup  # type: ignore
    except Exception:
        BeautifulSoup = None  # type: ignore
    dicos = detail.get("dicos") or []
    for d in dicos:
        name = (d.get("dname") or "").lower()
        if "lsj" in name:
            for html in d.get("es") or []:
                if not isinstance(html, str):
                    continue
                if BeautifulSoup:
                    text = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
                else:
                    text = html
                if text:
                    candidates.append(text)
    glosses: List[str] = []
    seps = [";", ",", " · ", "·", " — ", "—", ":", " - ", "–"]
    for c in candidates:
        chunk = [c]
        for sep in seps:
            c2: List[str] = []
            for piece in chunk:
                c2.extend([s.strip() for s in piece.split(sep)])
            chunk = c2
        for g in chunk:
            if g and 1 <= len(g) <= 64 and not any(ch.isdigit() for ch in g[:4]):
                glosses.append(g)
    seen = set()
    uniq: List[str] = []
    for g in glosses:
        k = g.lower()
        if k not in seen:
            seen.add(k)
            uniq.append(g)
    if not uniq:
        return None, None
    primary = _score_primary(uniq)
    all_defs = "; ".join(uniq)
    return (primary, all_defs)


def fetch_logeion_via_api(greek_word: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        import requests  # type: ignore
        from urllib.parse import quote
    except Exception:
        return None, None
    url = f"https://anastrophe.uchicago.edu/logeion-api/detail?w={quote(greek_word)}&type=normal"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        ),
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        if resp.status_code != 200:
            return None, None
        data = resp.json()
    except Exception:
        return None, None
    return parse_logeion_detail_json(data)


def fetch_logeion_via_html(greek_word: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        import requests  # type: ignore
        from urllib.parse import quote
    except Exception:
        return None, None
    url = f"https://logeion.uchicago.edu/{quote(greek_word)}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        if resp.status_code != 200:
            return None, None
        html = resp.text
    except Exception:
        return None, None
    return parse_logeion_html(html)


def fetch_logeion_definitions(greek_word: str) -> Tuple[Optional[str], Optional[str]]:
    primary, all_defs = fetch_logeion_via_api(greek_word)
    if primary or all_defs:
        return primary, all_defs
    return fetch_logeion_via_html(greek_word)

