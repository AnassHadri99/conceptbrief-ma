import importlib.util
import json
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gen", ROOT / "scripts" / "03_make_synthetic_reports.py")
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)


def test_reports_are_deterministic_and_complete():
    a = gen.make_report(random.Random(1))
    b = gen.make_report(random.Random(1))
    assert a == b
    assert a["synthetic"] is True
    assert a["report"] and a["summary"].startswith("Incident")
    json.dumps(a, ensure_ascii=False)
