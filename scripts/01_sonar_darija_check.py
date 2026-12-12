"""Week 1: does SONAR put Darija and French at the same place in concept space?

Measures cross-lingual retrieval error (xsim) on FLORES+ dev: for each Darija
sentence, is its nearest French embedding the correct translation?
Lower error = better. Compare ary_Arab with arb_Arab (MSA) as a reference.

Usage:
    python scripts/01_sonar_darija_check.py --pairs ary_Arab:fra_Latn arb_Arab:fra_Latn ary_Arab:arb_Arab

FLORES+ is gated on Hugging Face: accept its terms, then `huggingface-cli login`.
"""

from __future__ import annotations

import argparse
import json

import numpy as np

from conceptbrief.encode import ConceptCodec
from conceptbrief.trace import cosine_matrix


def load_flores(lang: str, split: str, limit: int) -> list[str]:
    from datasets import load_dataset

    ds = load_dataset("openlanguagedata/flores_plus", lang, split=split)
    # Sort by id so that line i is the same sentence in every language.
    rows = sorted(zip(ds["id"], ds["text"]))
    return [text for _, text in rows][:limit]


def xsim_error(src: np.ndarray, tgt: np.ndarray) -> float:
    sims = cosine_matrix(src, tgt)
    return float((sims.argmax(axis=1) != np.arange(len(src))).mean())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", nargs="+", default=["ary_Arab:fra_Latn", "arb_Arab:fra_Latn", "ary_Arab:arb_Arab"])
    ap.add_argument("--split", default="dev")
    ap.add_argument("--limit", type=int, default=997)
    ap.add_argument("--backend", default="sonar", choices=["sonar", "hf"])
    ap.add_argument("--out", default="results/01_sonar_darija_check.json")
    args = ap.parse_args()

    codec = ConceptCodec(backend=args.backend)
    cache: dict[str, np.ndarray] = {}
    results = {}
    for pair in args.pairs:
        a, b = pair.split(":")
        for lang in (a, b):
            if lang not in cache:
                cache[lang] = codec.encode(load_flores(lang, args.split, args.limit), lang)
        err = xsim_error(cache[a], cache[b])
        results[pair] = round(100 * err, 2)
        print(f"{pair:24s} xsim error = {100 * err:.2f}%")

    import os

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
