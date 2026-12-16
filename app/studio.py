"""ConceptBrief Studio: the demo web app (FastAPI + one HTML page).

    PYTHONPATH=src uvicorn app.studio:app --port 8000      # then open http://127.0.0.1:8000

CPU stack by default (research demo, non-commercial weights): SONAR text encoder (HF port),
extractive concept planner, NLLB-200 to decode the chosen concepts, factory glossary.
CB_BACKEND=sonar uses the official SONAR decoder instead (needs fairseq2).
"""

from __future__ import annotations

import os
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from conceptbrief.encode import ConceptCodec
from conceptbrief.normalize.langid import sonar_code
from conceptbrief.pipeline import ConceptBrief

WEB = Path(__file__).parent / "web" / "index.html"
TARGETS = {"fr": "fra_Latn", "en": "eng_Latn", "ar": "arb_Arab"}

app = FastAPI(title="ConceptBrief Studio")


@lru_cache(maxsize=1)
def engine() -> ConceptBrief:
    backend = os.environ.get("CB_BACKEND", "hf")
    translator = None
    if backend == "hf":
        from conceptbrief.translate import NLLBTranslator

        translator = NLLBTranslator()
    return ConceptBrief(ConceptCodec(backend=backend), use_sat=False, translator=translator)


class Req(BaseModel):
    report: str
    target: str = "fr"
    k: int = 4
    glossary: bool = True


def _project(vectors: np.ndarray) -> np.ndarray:
    """Real SONAR vectors -> 2-D (PCA), scaled to [0, 1]."""
    v = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    c = v - v.mean(0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    xy = c @ vt[:2].T
    lo, hi = xy.min(0), xy.max(0)
    return (xy - lo) / np.where(hi - lo == 0, 1, hi - lo)


@app.post("/api/brief")
def brief(req: Req) -> dict:
    eng = engine()
    eng.glossary = req.glossary
    t0 = time.time()
    b = eng.summarize(req.report, target_lang=TARGETS[req.target], max_concepts=req.k)
    seconds = time.time() - t0
    src = eng.codec.encode(b.source_sentences, [sonar_code(l) for l in b.source_langs])
    out = eng.codec.encode(b.summary, TARGETS[req.target])
    xy = _project(np.vstack([src, out])).round(4).tolist()
    n = len(src)
    return {
        "seconds": round(seconds, 2),
        "sources": [
            {"text": raw, "lang": lang, "glossary": hits, "selected": i in b.selected, "xy": xy[i]}
            for i, (raw, lang, hits) in enumerate(zip(b.raw_sentences, b.raw_langs, b.glossary_hits))
        ],
        "summary": [
            {"text": t[:1].upper() + t[1:], "sources": l.source_indices, "scores": [round(s, 3) for s in l.scores],
             "xy": xy[n + j]}
            for j, (t, l) in enumerate(zip(b.summary, b.links))
        ],
    }


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return WEB.read_text(encoding="utf-8")
