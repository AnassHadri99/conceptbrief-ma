"""Rule-based Arabizi (Latin-script Darija) to Arabic-script transliteration.

SONAR knows Darija as `ary_Arab` (Arabic script). Factory notes are often typed
in Arabizi ("machine wa9fa, fil m9tou3"), so we convert Darija tokens to Arabic
script and leave French tokens untouched ("machine", "fil").

This is the v0 baseline: deterministic rules + a small lexicon. Week 5 of the
roadmap replaces/extends it with a model trained on DODa Arabizi <-> Arabic pairs.
"""

from __future__ import annotations

import re

# Exceptions and frequent function words whose spelling rules get wrong.
LEXICON: dict[str, str] = {
    "ana": "أنا",
    "nta": "نتا",
    "nti": "نتي",
    "howa": "هو",
    "huwa": "هو",
    "hia": "هي",
    "hiya": "هي",
    "hna": "هنا",
    "rah": "راه",
    "raha": "راها",
    "dyal": "ديال",
    "dial": "ديال",
    "bzaf": "بزاف",
    "chi": "شي",
    "shi": "شي",
    "walo": "والو",
    "daba": "دابا",
    "machi": "ماشي",
    "mashi": "ماشي",
    "wakha": "واخا",
    "3la": "على",
    "3lih": "عليه",
    "fih": "فيه",
    "mn": "من",
    "men": "من",
    "had": "هاد",
    "hadi": "هادي",
    "hadak": "هاداك",
    "ghir": "غير",
    "kayn": "كاين",
    "kayna": "كاينة",
    "makaynch": "ماكاينش",
    "mazal": "مازال",
    "baqi": "باقي",
    "ba9i": "باقي",
    "wach": "واش",
    "3ndna": "عندنا",
    "lyoum": "ليوم",
    "lbare7": "البارح",
    "bach": "باش",
    "7ta": "حتى",
    "m3a": "مع",
    # Technical words whose emphatic letters (ط ص ض) rules cannot guess
    "m9tou3": "مقطوع",
    "mtl9": "مطلق",
}

# Tokens that look Darija without Arabizi digits (no digit, but clearly not French).
DARIJA_HINTS = set(LEXICON) | {"tsala", "khdama", "khdam", "tay7", "wa9f", "wa9fa"}

DIGRAPHS: dict[str, str] = {
    "ch": "ش",
    "sh": "ش",
    "kh": "خ",
    "gh": "غ",
    "ou": "و",
    "th": "ث",
}

SINGLE: dict[str, str] = {
    "2": "ء",
    "3": "ع",
    "5": "خ",
    "6": "ط",
    "7": "ح",
    "8": "ه",
    "9": "ق",
    "b": "ب",
    "p": "ب",
    "t": "ت",
    "j": "ج",
    "d": "د",
    "r": "ر",
    "z": "ز",
    "s": "س",
    "f": "ف",
    "v": "ف",
    "q": "ق",
    "k": "ك",
    "g": "ڭ",
    "l": "ل",
    "m": "م",
    "n": "ن",
    "h": "ه",
    "w": "و",
    "y": "ي",
    "x": "كس",
    "c": "ك",
    "i": "ي",
    "o": "و",
    "u": "و",
}

ARABIZI_DIGITS = set("2356789")
# Line / machine / part codes such as L2, M12, P3: never Arabizi.
_CODE_RE = re.compile(r"^[A-Za-z]{1,2}\d+$")
# Darija verb morphology: present-tense prefixes (kantsennaw, kaychedch) and ma...ch negation.
_VERB_RE = re.compile(r"^(kan|kay|kat|tan|tay)[a-z0-9]{3,}$|^ma[a-z0-9]{2,}(ch|sh)$")
_TOKEN_RE = re.compile(r"[A-Za-z0-9']+|[^A-Za-z0-9']+")


def is_arabizi_token(token: str) -> bool:
    """True if a Latin token is Darija written in Arabizi.

    A token counts as Arabizi if it is in the Darija lexicon, or if it mixes
    letters with Arabizi digits (wa9fa, m9tou3, 3la). Pure numbers ("12", "2026")
    and French words are not Arabizi.
    """
    low = token.lower()
    if low in DARIJA_HINTS:
        return True
    if _CODE_RE.match(token):
        return False
    if _VERB_RE.match(low):
        return True
    has_letter = any(c.isalpha() for c in low)
    has_digit = any(c in ARABIZI_DIGITS for c in low)
    return has_letter and has_digit


def transliterate_token(token: str) -> str:
    """Transliterate one Arabizi token to Arabic script."""
    low = token.lower().replace("'", "")
    if low in LEXICON:
        return LEXICON[low]

    out: list[str] = []
    i = 0
    n = len(low)
    while i < n:
        pair = low[i : i + 2]
        ch = low[i]
        # Collapse doubled letters (ss, ll, aa): Arabic writes them once (shadda omitted).
        if i > 0 and ch == low[i - 1] and ch.isalpha():
            i += 1
            continue
        if pair in DIGRAPHS:
            out.append(DIGRAPHS[pair])
            i += 2
            continue
        if ch == "a":
            if i == n - 1 and n >= 4:
                out.append("ة")  # feminine ending: wa9fa -> واقفة
            else:
                out.append("ا")
        elif ch == "e":
            if i == 0:
                out.append("ا")  # initial e is usually a vowel carrier; otherwise schwa, dropped
        elif ch in SINGLE:
            out.append(SINGLE[ch])
        i += 1
    return "".join(out)


def normalize_arabizi(text: str) -> str:
    """Convert Arabizi tokens in a mixed sentence; keep French and Arabic tokens.

    >>> normalize_arabizi("La machine wa9fa, fil m9tou3")
    'La machine واقفة, fil مقطوع'
    """
    parts = _TOKEN_RE.findall(text)
    return "".join(
        transliterate_token(p) if p[0].isalnum() and is_arabizi_token(p) else p for p in parts
    )
