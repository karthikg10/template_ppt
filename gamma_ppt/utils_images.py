from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.parse import urlparse

import requests

CACHE_DIR = Path(".image_cache")
CACHE_DIR.mkdir(exist_ok=True)


def resolve_image(src: str) -> Path | None:
    src = src.strip()
    if src.startswith("image_prompt:"):
        return None

    p = Path(src)
    if p.exists():
        return p

    if src.startswith("http://") or src.startswith("https://"):
        key = hashlib.md5(src.encode("utf-8")).hexdigest()
        ext = Path(urlparse(src).path).suffix.lower() or ".png"
        out = CACHE_DIR / f"{key}{ext}"
        if out.exists():
            return out
        r = requests.get(src, timeout=30)
        r.raise_for_status()
        out.write_bytes(r.content)
        return out

    return None
