"""Week 2: segment documents and pre-compute SONAR concepts into Parquet.

One row per document: the sentences and their 1024-d embeddings, which is
what the LCM trainer reads through its datacards.

Examples:
    # Darija news (Goud-sum): article -> sentences, langs auto-detected
    python scripts/02_prepare_data.py --dataset Goud/Goud-sum --text-field article --out data/parquet/goud --limit 50000

    # Synthetic industrial reports from scripts/03_make_synthetic_reports.py
    python scripts/02_prepare_data.py --jsonl data/synthetic/reports.jsonl --text-field report --out data/parquet/reports
"""

from __future__ import annotations

import argparse
import json
import os

import numpy as np

from conceptbrief.encode import ConceptCodec
from conceptbrief.normalize import detect_language, normalize_arabizi
from conceptbrief.normalize.langid import sonar_code
from conceptbrief.segment import split_sentences

# Column names follow the upstream LCM convention; verify against
# third_party/large_concept_model/lcm/datacards/datacards.yaml.
TEXT_COL = "text_sentences"
EMB_COL = "text_sentences_sonar_emb"


def iter_docs(args):
    if args.jsonl:
        with open(args.jsonl) as f:
            for i, line in enumerate(f):
                if args.limit and i >= args.limit:
                    break
                yield json.loads(line)[args.text_field]
    else:
        from datasets import load_dataset

        ds = load_dataset(args.dataset, split=args.split)
        for i, row in enumerate(ds):
            if args.limit and i >= args.limit:
                break
            yield row[args.text_field]


def main() -> None:
    import pandas as pd

    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset")
    ap.add_argument("--jsonl")
    ap.add_argument("--split", default="train")
    ap.add_argument("--text-field", default="text")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--shard-size", type=int, default=2000)
    ap.add_argument("--backend", default="sonar", choices=["sonar", "hf"])
    ap.add_argument("--no-sat", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    assert args.dataset or args.jsonl, "give --dataset or --jsonl"

    os.makedirs(args.out, exist_ok=True)
    codec = ConceptCodec(backend=args.backend)
    rows, shard = [], 0

    def flush():
        nonlocal rows, shard
        if rows:
            pd.DataFrame(rows).to_parquet(os.path.join(args.out, f"shard_{shard:05d}.parquet"))
            print(f"shard {shard}: {len(rows)} docs")
            rows, shard = [], shard + 1

    for doc in iter_docs(args):
        sents, langs = [], []
        for s in split_sentences(doc, use_sat=not args.no_sat):
            lang = detect_language(s)
            sents.append(normalize_arabizi(s) if lang in ("arabizi", "fra", "eng") else s)
            langs.append(sonar_code(lang))
        if len(sents) < 2:
            continue
        emb = codec.encode(sents, langs).astype(np.float32)
        rows.append({TEXT_COL: sents, EMB_COL: [e.tolist() for e in emb], "langs": langs})
        if len(rows) >= args.shard_size:
            flush()
    flush()


if __name__ == "__main__":
    main()
