"""SONAR concept encoder/decoder wrapper.

LICENSE WARNING: the SONAR text encoder and decoder weights are released by
Meta under a NON-COMMERCIAL license. This project is a research demonstrator.

Two backends:
- "sonar": official `sonar-space` pipelines (encoder + decoder). Needs fairseq2.
- "hf": `cointegrated/SONAR_200_text_encoder` port for `transformers`
  (encoder only, same embeddings). Handy on Colab when fairseq2 versions clash.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np

ENCODER = "text_sonar_basic_encoder"
DECODER = "text_sonar_basic_decoder"
HF_ENCODER = "cointegrated/SONAR_200_text_encoder"


class ConceptCodec:
    def __init__(self, backend: str = "sonar", device: str | None = None):
        import torch

        self.backend = backend
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self._enc = None
        self._dec = None

    # ---------- encoder ----------
    def _load_encoder(self):
        if self._enc is not None:
            return
        if self.backend == "sonar":
            from sonar.inference_pipelines.text import TextToEmbeddingModelPipeline

            self._enc = TextToEmbeddingModelPipeline(
                encoder=ENCODER, tokenizer=ENCODER, device=self.device
            )
        elif self.backend == "hf":
            from transformers import AutoTokenizer
            from transformers.models.m2m_100.modeling_m2m_100 import M2M100Encoder

            self._tok = AutoTokenizer.from_pretrained(HF_ENCODER)
            self._enc = M2M100Encoder.from_pretrained(HF_ENCODER).to(self.device).eval()
        else:
            raise ValueError(f"unknown backend {self.backend!r}")

    def encode(self, sentences: Sequence[str], langs: Sequence[str] | str) -> np.ndarray:
        """Embed sentences -> (n, 1024) float32. `langs` = SONAR codes (e.g. ary_Arab)."""
        self._load_encoder()
        if isinstance(langs, str):
            langs = [langs] * len(sentences)
        out = np.zeros((len(sentences), 1024), dtype=np.float32)
        # SONAR takes one source_lang per call: group sentences by language.
        for lang in sorted(set(langs)):
            idx = [i for i, l in enumerate(langs) if l == lang]
            batch = [sentences[i] for i in idx]
            out[idx] = self._encode_one_lang(batch, lang)
        return out

    def _encode_one_lang(self, batch: list[str], lang: str, batch_size: int = 32) -> np.ndarray:
        import torch

        if self.backend == "sonar":
            emb = self._enc.predict(batch, source_lang=lang, batch_size=batch_size)
            return emb.detach().cpu().float().numpy()
        self._tok.src_lang = lang
        chunks = []
        with torch.inference_mode():
            for start in range(0, len(batch), batch_size):
                enc = self._tok(
                    batch[start : start + batch_size], return_tensors="pt", padding=True, truncation=True, max_length=512
                ).to(self.device)
                hidden = self._enc(**enc).last_hidden_state
                mask = enc.attention_mask.unsqueeze(-1).float()
                chunks.append(((hidden * mask).sum(1) / mask.sum(1)).cpu().float().numpy())
        return np.concatenate(chunks) if chunks else np.zeros((0, 1024), dtype=np.float32)

    # ---------- decoder ----------
    def decode(self, embeddings: np.ndarray, target_lang: str = "fra_Latn", max_seq_len: int = 256) -> list[str]:
        """Concept vectors -> sentences in `target_lang` (official backend only)."""
        if self.backend != "sonar":
            raise RuntimeError("Decoding needs the official 'sonar' backend.")
        import torch

        if self._dec is None:
            from sonar.inference_pipelines.text import EmbeddingToTextModelPipeline

            self._dec = EmbeddingToTextModelPipeline(
                decoder=DECODER, tokenizer=ENCODER, device=self.device
            )
        emb = torch.as_tensor(embeddings, dtype=torch.float32, device=self.device)
        return self._dec.predict(emb, target_lang=target_lang, max_seq_len=max_seq_len)
