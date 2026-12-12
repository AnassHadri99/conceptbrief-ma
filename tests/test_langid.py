import pytest

from conceptbrief.normalize.langid import detect_language, sonar_code


@pytest.mark.parametrize(
    "sentence,lang",
    [
        ("La machine est arrêtée depuis ce matin.", "fra"),
        ("الماشينة واقفة و المشكل مازال", "ary"),
        ("توقفت الآلة بسبب عطل كهربائي.", "arb"),
        ("lmachine wa9fa, lmochkil mazal", "arabizi"),
        ("The press was stopped and the line restarted.", "eng"),
    ],
)
def test_detect(sentence, lang):
    assert detect_language(sentence) == lang


def test_arabizi_maps_to_darija_code():
    assert sonar_code("arabizi") == "ary_Arab"
