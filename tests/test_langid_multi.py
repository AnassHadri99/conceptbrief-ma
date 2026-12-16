from conceptbrief.normalize import detect_language


def test_detects_english_spanish_german():
    assert detect_language("Night shift, line 2: the crimping machine stopped for 45 minutes.") == "eng"
    assert detect_language("La máquina de la línea 3 está parada desde el turno de mañana.") == "spa"
    assert detect_language("Die Maschine auf Linie 4 steht seit der Frühschicht.") == "deu"
    assert detect_language("La sertisseuse est à l'arrêt depuis ce matin.") == "fra"
