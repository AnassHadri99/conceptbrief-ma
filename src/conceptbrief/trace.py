"""Traceability: link every summary concept to the source sentences it comes from.

This is what makes the output auditable for a quality manager: each line of the
French summary points to the original (Darija/Arabizi/French) sentences.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _unit(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.clip(norm, 1e-8, None)


def cosine_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """(n, d) x (m, d) -> (n, m) cosine similarities."""
    return _unit(a) @ _unit(b).T


@dataclass
class TraceLink:
    summary_index: int
    source_indices: list[int]
    scores: list[float]


def trace(summary_emb: np.ndarray, source_emb: np.ndarray, top_k: int = 2, min_score: float = 0.5) -> list[TraceLink]:
    """For each summary concept, the top-k source sentences above `min_score`."""
    sims = cosine_matrix(summary_emb, source_emb)
    links = []
    for i, row in enumerate(sims):
        order = np.argsort(-row)[:top_k]
        keep = [int(j) for j in order if row[j] >= min_score]
        links.append(TraceLink(i, keep, [float(row[j]) for j in keep]))
    return links
