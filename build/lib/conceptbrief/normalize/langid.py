"""Lightweight language/script detection mapped to SONAR language codes.

Heuristic on purpose: it only has to pick the SONAR `source_lang` for each
sentence. Replace with a trained LID (e.g. AtlasIA darija-lid) if needed.
"""

from __future__ import annotations

import re

from conceptbrief.normalize.arabizi import is_arabizi_token

SONAR_CODES = {
    "fra": "fra_Latn",
    "eng": "eng_Latn",
    "arb": "arb_Arab",  # Modern Standard Arabic
    "ary": "ary_Arab",  # Moroccan Darija
}

# Frequent Darija words in Arabic script that MSA does not use.
DARIJA_MARKERS = {
    "ديال", "راه", "راها", "بزاف", "واش", "دابا", "كاين", "كاينة", "ماشي", "هاد",
    "هادي", "والو", "شي", "غير", "باش", "مازال", "واخا", "ماكاينش", "خدامة", "واقفة",
}

MSA_MARKERS = {"الذي", "التي", "تم", "قد", "هذا", "هذه", "بسبب", "إلى", "أن", "لقد", "حيث"}

ENGLISH_MARKERS = {"the", "and", "is", "was", "with", "machine's", "of", "to", "line"}

_ARABIC_CHAR = re.compile(r"[؀-ۿ]")
_LATIN_CHAR = re.compile(r"[A-Za-z]")
_WORD = re.compile(r"[\w']+", re.UNICODE)


def detect_language(sentence: str) -> str:
    """Return a short code: 'ary', 'arb', 'fra', 'eng' or 'arabizi'.

    'arabizi' means: normalize with `normalize_arabizi` first, then it is 'ary'.
    """
    arabic = len(_ARABIC_CHAR.findall(sentence))
    latin = len(_LATIN_CHAR.findall(sentence))
    words = _WORD.findall(sentence)

    if arabic > latin:
        # Factory notes in Arabic script are mostly Darija: default to ary_Arab,
        # switch to MSA only when MSA function words appear without Darija markers.
        darija = any(w in DARIJA_MARKERS for w in words)
        msa = any(w in MSA_MARKERS for w in words)
        return "arb" if msa and not darija else "ary"

    arabizi_words = sum(is_arabizi_token(w) for w in words)
    if words and arabizi_words / len(words) >= 0.3:
        return "arabizi"
    lowered = {w.lower() for w in words}
    if len(lowered & ENGLISH_MARKERS) >= 2:
        return "eng"
    return "fra"


def sonar_code(lang: str) -> str:
    """Map detect_language output to the SONAR `source_lang`."""
    if lang == "arabizi":
        return SONAR_CODES["ary"]
    return SONAR_CODES[lang]
