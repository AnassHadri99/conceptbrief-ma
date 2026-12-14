"""Decode fallback: NLLB-200 translation of the selected source concepts.

The official SONAR decoder needs fairseq2, which is hard to install on CPU or
next to recent PyTorch. With the extractive planner the chosen concepts are
source sentences, so we can "decode" them by translating those sentences with
NLLB-200 (same language codes as SONAR). The output is then re-encoded with
SONAR for tracing, exactly like with the official decoder.

LICENSE: NLLB-200 weights are CC-BY-NC 4.0 (non-commercial), like SONAR.
"""

from __future__ import annotations

from typing import Sequence

NLLB = "facebook/nllb-200-distilled-600M"


class NLLBTranslator:
    def __init__(self, model: str = NLLB, device: str | None = None):
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.tok = AutoTokenizer.from_pretrained(model)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model).to(self.device).eval()

    def __call__(self, sentences: Sequence[str], src_langs: Sequence[str], target_lang: str = "fra_Latn") -> list[str]:
        import torch

        out = []
        with torch.inference_mode():
            for s, lang in zip(sentences, src_langs):
                if lang == target_lang:
                    out.append(s)
                    continue
                self.tok.src_lang = lang
                enc = self.tok(s, return_tensors="pt").to(self.device)
                gen = self.model.generate(
                    **enc,
                    forced_bos_token_id=self.tok.convert_tokens_to_ids(target_lang),
                    max_new_tokens=128,
                    num_beams=4,
                )
                out.append(self.tok.batch_decode(gen, skip_special_tokens=True)[0])
        return out
