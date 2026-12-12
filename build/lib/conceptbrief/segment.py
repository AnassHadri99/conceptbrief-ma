"""Sentence segmentation: SaT (wtpsplit) when installed, regex fallback otherwise.

The LCM repo uses SaT too; one sentence = one concept.
"""

from __future__ import annotations

import re
from functools import lru_cache

# Split after . ! ? ؟ or a line break; keep decimals like 2.5 intact.
_SPLIT = re.compile(r"(?<=[.!?؟])\s+(?=\S)|\n+")


@lru_cache(maxsize=1)
def _load_sat():
    try:
        from wtpsplit import SaT  # type: ignore
    except ImportError:
        return None
    return SaT("sat-3l-sm")


def split_sentences(text: str, use_sat: bool = True) -> list[str]:
    """Split a report into sentences (concepts)."""
    sat = _load_sat() if use_sat else None
    if sat is not None:
        pieces = sat.split(text)
    else:
        pieces = _SPLIT.split(text)
    return [p.strip(" -•\t") for p in pieces if p and p.strip(" -•\t")]
