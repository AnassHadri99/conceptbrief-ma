from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class ConceptPlanner(ABC):
    """Takes source concepts (n, 1024) and returns summary concepts (k, 1024).

    Implementations:
    - ExtractivePlanner: baseline that works today, no training.
    - LCMPlanner: the trained Large Concept Model (weeks 3-4).
    """

    @abstractmethod
    def plan(self, source_emb: np.ndarray, max_concepts: int = 5) -> np.ndarray: ...
