import pytest

from conceptbrief.normalize.arabizi import is_arabizi_token, normalize_arabizi, transliterate_token


@pytest.mark.parametrize(
    "token,expected",
    [
        ("wa9fa", "واقفة"),
        ("m9tou3", "مقطوع"),
        ("3la", "على"),
        ("bzaf", "بزاف"),
        ("dyal", "ديال"),
        ("mazal", "مازال"),
        ("khdama", "خدامة"),
    ],
)
def test_transliterate(token, expected):
    assert transliterate_token(token) == expected


@pytest.mark.parametrize("token", ["machine", "fil", "connecteur", "2026", "12", "L2"])
def test_french_and_numbers_are_not_arabizi(token):
    assert not is_arabizi_token(token)


def test_mixed_sentence_keeps_french():
    assert normalize_arabizi("La machine wa9fa, fil m9tou3") == "La machine واقفة, fil مقطوع"


def test_arabic_script_untouched():
    s = "الماشينة واقفة"
    assert normalize_arabizi(s) == s


@pytest.mark.parametrize("token", ["kantsennaw", "kaychedch", "makaynch", "matsla7ch"])
def test_darija_verb_morphology(token):
    assert is_arabizi_token(token)
