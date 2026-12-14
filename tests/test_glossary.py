from conceptbrief.normalize.glossary import apply_glossary


def test_glossary_rewrites_both_scripts_longest_first():
    s, hits = apply_glossary("Lmochkil mazal, kantsennaw lpiece de rechange.")
    assert s.startswith("le problème persiste, on attend la pièce de rechange")
    s, _ = apply_glossary("بدلنا البييس.")
    assert s == "on a changé la pièce."


def test_glossary_leaves_unknown_text():
    s, hits = apply_glossary("La ligne tourne normalement.")
    assert hits == [] and s == "La ligne tourne normalement."
