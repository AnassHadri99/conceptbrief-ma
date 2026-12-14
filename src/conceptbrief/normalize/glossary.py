"""Factory glossary: rewrite known Darija shop-floor phrases into French.

Applied before Arabizi normalization, on both spellings (Arabizi and Arabic
script). Longest phrases first, so "lmachine wa9fa" wins over "wa9fa".
Domain terms ("lpiece", "sertissage") are where general translation models fail
most, so a small curated glossary is the cheapest quality gain.
"""

from __future__ import annotations

import csv
import re
from functools import lru_cache
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[3] / "data" / "glossary_fr_darija.csv"


@lru_cache(maxsize=4)
def load_glossary(path: str | None = None) -> list[tuple[re.Pattern, str]]:
    rows = list(csv.DictReader(open(path or DEFAULT, encoding="utf-8")))
    pairs = []
    for r in rows:
        for src in (r["darija_arabizi"], r["darija_arabe"]):
            if src:
                pairs.append((src.strip(), r["fr"].strip()))
    pairs.sort(key=lambda p: -len(p[0]))
    out = []
    for src, fr in pairs:
        # word boundaries that also work for Arabic script and digits inside Arabizi
        pat = re.compile(rf"(?<![\w]){re.escape(src)}(?![\w])", re.IGNORECASE)
        out.append((pat, fr))
    return out


def apply_glossary(sentence: str, path: str | None = None) -> tuple[str, list[str]]:
    """Return (rewritten sentence, list of glossary terms that matched)."""
    hits = []
    for pat, fr in load_glossary(path):
        if pat.search(sentence):
            hits.append(fr)
            sentence = pat.sub(fr, sentence)
    return sentence, hits
