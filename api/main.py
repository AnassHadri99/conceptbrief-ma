"""FastAPI service (week 7): POST /brief -> structured summary with traceability."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from conceptbrief.encode import ConceptCodec
from conceptbrief.pipeline import ConceptBrief

app = FastAPI(title="ConceptBrief-MA", version="0.1.0")
engine = ConceptBrief(ConceptCodec(backend="sonar"))


class BriefRequest(BaseModel):
    report: str
    target_lang: str = "fra_Latn"
    max_concepts: int = 5


class BriefLine(BaseModel):
    text: str
    sources: list[int]
    scores: list[float]


class BriefResponse(BaseModel):
    summary: list[BriefLine]
    source_sentences: list[str]
    source_langs: list[str]


@app.post("/brief", response_model=BriefResponse)
def brief(req: BriefRequest) -> BriefResponse:
    b = engine.summarize(req.report, target_lang=req.target_lang, max_concepts=req.max_concepts)
    return BriefResponse(
        summary=[BriefLine(text=t, sources=l.source_indices, scores=l.scores) for t, l in zip(b.summary, b.links)],
        source_sentences=b.source_sentences,
        source_langs=b.source_langs,
    )
