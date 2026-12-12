"""Extractive baseline in concept space (Maximal Marginal Relevance).

Picks the source concepts that are central to the report but not redundant.
It needs no training, so the demo works from week 1, and it is the fallback
if the small LCM is not good enough at the week-4 decision point.
"""

from __future__ import annotations

import numpy as np

from conceptbrief.planners.base import ConceptPlanner
from conceptbrief.trace import cosine_matrix


class ExtractivePlanner(ConceptPlanner):
    def __init__(self, diversity: float = 0.3):
        self.diversity = diversity
        self.last_indices: list[int] = []

    def select(self, source_emb: np.ndarray, max_concepts: int = 5) -> list[int]:
        n = len(source_emb)
        if n == 0:
            return []
        k = min(max_concepts, n)
        centroid = source_emb.mean(axis=0, keepdims=True)
        relevance = cosine_matrix(source_emb, centroid)[:, 0]
        pairwise = cosine_matrix(source_emb, source_emb)
        chosen: list[int] = [int(np.argmax(relevance))]
        while len(chosen) < k:
            redundancy = pairwise[:, chosen].max(axis=1)
            score = (1 - self.diversity) * relevance - self.diversity * redundancy
            score[chosen] = -np.inf
            chosen.append(int(np.argmax(score)))
        return sorted(chosen)  # keep the report's original order

    def plan(self, source_emb: np.ndarray, max_concepts: int = 5) -> np.ndarray:
        self.last_indices = self.select(source_emb, max_concepts)
        return source_emb[self.last_indices]
