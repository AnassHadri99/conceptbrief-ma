import numpy as np

from conceptbrief.planners.extractive import ExtractivePlanner
from conceptbrief.trace import trace


def _clustered(seed=0):
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=1024), rng.normal(size=1024)
    # 3 near-duplicates of topic a, 2 of topic b
    rows = [a + 0.05 * rng.normal(size=1024) for _ in range(3)] + [b + 0.05 * rng.normal(size=1024) for _ in range(2)]
    return np.stack(rows).astype(np.float32)


def test_extractive_covers_both_topics_without_duplicates():
    emb = _clustered()
    p = ExtractivePlanner(diversity=0.5)
    idx = p.select(emb, max_concepts=2)
    assert len(idx) == 2
    assert {i < 3 for i in idx} == {True, False}  # one from each topic


def test_extractive_keeps_document_order_and_bounds():
    emb = _clustered()
    idx = ExtractivePlanner().select(emb, max_concepts=10)
    assert idx == sorted(idx) and len(idx) == 5
    assert ExtractivePlanner().select(emb[:0], 3) == []


def test_trace_points_to_matching_sources():
    emb = _clustered()
    links = trace(emb[[0, 4]], emb, top_k=3, min_score=0.9)
    assert set(links[0].source_indices) == {0, 1, 2}
    assert set(links[1].source_indices) <= {3, 4} and 4 in links[1].source_indices
