"""End-to-end pipeline: report -> normalized concepts -> plan -> decode -> trace."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from conceptbrief.normalize import detect_language, normalize_arabizi
from conceptbrief.normalize.langid import sonar_code
from conceptbrief.planners import ConceptPlanner, ExtractivePlanner
from conceptbrief.segment import split_sentences
from conceptbrief.trace import TraceLink, trace


@dataclass
class Brief:
    source_sentences: list[str]
    source_langs: list[str]
    summary: list[str]
    links: list[TraceLink] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = ["## Synthèse", ""]
        for link, sent in zip(self.links, self.summary):
            refs = ", ".join(f"[{j + 1}]" for j in link.source_indices) or "-"
            lines.append(f"- {sent} _(sources : {refs})_")
        lines += ["", "## Phrases source", ""]
        lines += [f"{i + 1}. ({lang}) {s}" for i, (s, lang) in enumerate(zip(self.source_sentences, self.source_langs))]
        return "\n".join(lines)


class ConceptBrief:
    def __init__(self, codec, planner: ConceptPlanner | None = None, use_sat: bool = True):
        self.codec = codec
        self.planner = planner or ExtractivePlanner()
        self.use_sat = use_sat

    def prepare(self, report: str) -> tuple[list[str], list[str]]:
        """Split, detect language, normalize Arabizi. Returns (sentences, langs)."""
        sentences, langs = [], []
        for s in split_sentences(report, use_sat=self.use_sat):
            lang = detect_language(s)
            if lang in ("arabizi", "fra", "eng"):
                s = normalize_arabizi(s)  # code-switched sentences: only Darija tokens change
            sentences.append(s)
            langs.append(lang)
        return sentences, langs

    def summarize(self, report: str, target_lang: str = "fra_Latn", max_concepts: int = 5) -> Brief:
        sentences, langs = self.prepare(report)
        src_emb = self.codec.encode(sentences, [sonar_code(l) for l in langs])
        plan_emb = self.planner.plan(src_emb, max_concepts=max_concepts)
        summary = self.codec.decode(plan_emb, target_lang=target_lang)
        # Re-encode the decoded text so tracing measures what the reader actually sees.
        out_emb = self.codec.encode(summary, target_lang)
        links = trace(np.asarray(out_emb), src_emb)
        return Brief(sentences, langs, summary, links)
