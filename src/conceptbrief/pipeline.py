"""End-to-end pipeline: report -> normalized concepts -> plan -> decode -> trace."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np

from conceptbrief.normalize import detect_language, normalize_arabizi
from conceptbrief.normalize.glossary import apply_glossary
from conceptbrief.normalize.langid import sonar_code
from conceptbrief.planners import ConceptPlanner, ExtractivePlanner
from conceptbrief.segment import split_sentences
from conceptbrief.trace import TraceLink, trace


_ARABIC = re.compile(r"[\u0600-\u06FF]")


@dataclass
class Brief:
    source_sentences: list[str]
    source_langs: list[str]
    summary: list[str]
    links: list[TraceLink] = field(default_factory=list)
    raw_sentences: list[str] = field(default_factory=list)
    glossary_hits: list[list[str]] = field(default_factory=list)
    selected: list[int] = field(default_factory=list)
    raw_langs: list[str] = field(default_factory=list)  # language as written, before glossary

    def to_markdown(self) -> str:
        lines = ["## Synthèse", ""]
        for link, sent in zip(self.links, self.summary):
            refs = ", ".join(f"[{j + 1}]" for j in link.source_indices) or "-"
            lines.append(f"- {sent} _(sources : {refs})_")
        lines += ["", "## Phrases source", ""]
        lines += [f"{i + 1}. ({lang}) {s}" for i, (s, lang) in enumerate(zip(self.source_sentences, self.source_langs))]
        return "\n".join(lines)


class ConceptBrief:
    def __init__(self, codec, planner: ConceptPlanner | None = None, use_sat: bool = True, translator=None,
                 glossary: bool = True):
        self.codec = codec
        self.planner = planner or ExtractivePlanner()
        self.use_sat = use_sat
        # Optional decode fallback (e.g. NLLBTranslator) for encoder-only codecs + extractive planner.
        self.translator = translator
        self.glossary = glossary
        self._raw: list[str] = []
        self._hits: list[list[str]] = []
        self._raw_langs: list[str] = []

    def prepare(self, report: str) -> tuple[list[str], list[str]]:
        """Split, detect language, normalize Arabizi. Returns (sentences, langs)."""
        sentences, langs = [], []
        self._raw, self._hits, self._raw_langs = [], [], []
        for raw in split_sentences(report, use_sat=self.use_sat):
            s, hits = apply_glossary(raw) if self.glossary else (raw, [])
            lang = detect_language(s)
            if lang in ("arabizi", "fra", "eng"):
                s = normalize_arabizi(s)  # code-switched sentences: only Darija tokens change
                if _ARABIC.search(s):
                    lang = "ary"  # Darija left after normalization: encode/translate as Darija
            sentences.append(s)
            langs.append(lang)
            self._raw.append(raw)
            self._hits.append(hits)
            self._raw_langs.append(detect_language(raw))
        return sentences, langs

    def summarize(self, report: str, target_lang: str = "fra_Latn", max_concepts: int = 5) -> Brief:
        sentences, langs = self.prepare(report)
        codes = [sonar_code(l) for l in langs]
        src_emb = self.codec.encode(sentences, codes)
        plan_emb = self.planner.plan(src_emb, max_concepts=max_concepts)
        if self.translator is not None and getattr(self.planner, "last_indices", None) is not None:
            idx = self.planner.last_indices
            summary = self.translator([sentences[i] for i in idx], [codes[i] for i in idx], target_lang)
        else:
            summary = self.codec.decode(plan_emb, target_lang=target_lang)
        # Re-encode the decoded text so tracing measures what the reader actually sees.
        out_emb = self.codec.encode(summary, target_lang)
        links = trace(np.asarray(out_emb), src_emb)
        return Brief(sentences, langs, summary, links, list(self._raw), list(self._hits),
                     list(getattr(self.planner, "last_indices", []) or []), list(self._raw_langs))
