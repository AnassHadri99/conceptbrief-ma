"""Planner backed by a Large Concept Model trained with facebookresearch/large_concept_model.

Filled in during weeks 3-4. The interface is fixed now so the app and the
evaluation do not change when the model arrives.

Plan:
1. Train `base_lcm_small_ma` (see lcm_extension/archs_small.py) with the MSE recipe.
2. Fine-tune on (report sentences -> summary sentences) pairs.
3. Here: load the checkpoint via the LCM model card, feed the source concepts
   followed by the "End of text." separator concept, and generate summary
   concepts autoregressively until the stop concept or `max_concepts`.
"""

from __future__ import annotations

import numpy as np

from conceptbrief.planners.base import ConceptPlanner


class LCMPlanner(ConceptPlanner):
    def __init__(self, model_card: str, device: str = "cuda"):
        self.model_card = model_card
        self.device = device
        raise NotImplementedError(
            "LCMPlanner arrives in week 3-4. Use ExtractivePlanner until then."
        )

    def plan(self, source_emb: np.ndarray, max_concepts: int = 5) -> np.ndarray:  # pragma: no cover
        raise NotImplementedError
