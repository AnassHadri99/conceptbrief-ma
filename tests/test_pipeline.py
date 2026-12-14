import hashlib

import numpy as np

from conceptbrief.pipeline import ConceptBrief


class FakeCodec:
    """Deterministic stand-in for SONAR so the pipeline runs without a GPU."""

    def __init__(self):
        self.seen_langs = []

    def encode(self, sentences, langs):
        self.seen_langs.append(langs)
        out = []
        for s in sentences:
            seed = int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
            out.append(np.random.default_rng(seed).normal(size=1024))
        return np.stack(out).astype(np.float32)

    def decode(self, emb, target_lang="fra_Latn", max_seq_len=256):
        return [f"phrase {i}" for i in range(len(emb))]


REPORT = (
    "Rapport équipe nuit, L2. La sertisseuse wa9fa. "
    "بدلنا البييس. Lmochkil mazal, kantsennaw lpiece de rechange."
)


def test_prepare_normalizes_arabizi_and_detects_langs():
    cb = ConceptBrief(FakeCodec(), use_sat=False, glossary=False)
    sents, langs = cb.prepare(REPORT)
    assert len(sents) == 4
    assert langs[0] == "fra" and langs[2] == "ary"
    assert "مازال" in sents[3]


def test_summarize_end_to_end():
    codec = FakeCodec()
    brief = ConceptBrief(codec, use_sat=False, glossary=False).summarize(REPORT, max_concepts=2)
    assert len(brief.summary) == 2 == len(brief.links)
    assert "ary_Arab" in codec.seen_langs[0]
    md = brief.to_markdown()
    assert md.startswith("## Synthèse") and "Phrases source" in md
