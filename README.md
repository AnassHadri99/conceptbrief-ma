<p align="center"><img src="assets/banner-github.png" alt="ConceptBrief-MA: Next-Concept Modeling for Moroccan factory reports" width="100%"></p>

# ConceptBrief-MA

**Next-Concept Modeling for Moroccan factory reports.** Turn shift, maintenance and non-conformity notes written in
French, Darija, Arabizi or Arabic into a structured French (or Arabic) brief, where every line points back to the
sentences it came from.

> LLMs predict the next *token*. ConceptBrief-MA plans a summary one *idea* at a time, in a language-agnostic
> concept space, so the same report gives the same brief whether it was written in French or in Darija.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AnassHadri99/conceptbrief-ma/blob/main/notebooks/01_sonar_darija_check.ipynb) · `demo GIF here` · `Hugging Face Space link here` · `2-min video link here`

**Status:** week 1 done (SONAR x Darija check, see [Results](#results)). The extractive concept planner works; the trained LCM planner arrives in weeks 3-4
([roadmap](docs/ROADMAP.md)).

## Demo: ConceptBrief Studio

![ConceptBrief Studio: a quality report written in English, German, French and Spanish becomes a French brief; every line is traced to its source sentence](assets/screenshots/studio-audit.png)

Real output, CPU only: SONAR concepts (HF encoder port) + extractive concept planner + NLLB-200 to decode the chosen
concepts (+ a factory glossary for Darija shop-floor terms). Input in any of SONAR's ~200 languages, brief in French or English.

```bash
pip install -e ".[hf,app]"
PYTHONPATH=src:. uvicorn app.studio:app --port 8000   # open http://127.0.0.1:8000 (downloads ~5 GB of models)
```

Same factory sentence in 6 languages lands in the same place in concept space: 48/48 sentences have a translation of
the same sentence as nearest neighbour (`scripts/04_concept_constellation.py`, `results/04_constellation.json`).

## Why

In Moroccan wiring-harness and electronics plants, technicians write incidents the way they speak:

```
Rapport équipe nuit, L2. La sertisseuse wa9fa. wa9fna 45 d9i9a. بدلنا البييس. Lmochkil mazal, kantsennaw lpiece de rechange.
```

Managers, auditors and foreign customers need a clean report. Doing it by hand is slow and loses information.

## How it works

```
report (fr / ar / darija / arabizi)
  1. normalize   Arabizi -> Arabic script, language ID per sentence, factory glossary      [this repo]
  2. segment     one sentence = one concept (SaT)                                           [reused]
  3. encode      SONAR: each sentence -> 1024-d concept vector (ary_Arab, arb_Arab, fra_Latn) [reused]
  4. plan        concept planner: small LCM (next-concept prediction) or extractive MMR     [this repo]
  5. decode      SONAR decoder: concepts -> French or Arabic sentences                     [reused]
  6. trace       each output sentence linked to its source sentences (cosine similarity)   [this repo]
```

Built on [facebookresearch/large_concept_model](https://github.com/facebookresearch/large_concept_model) (MIT) and
[facebookresearch/SONAR](https://github.com/facebookresearch/SONAR).

| Part | Reused | Added here |
| --- | --- | --- |
| Concepts | SONAR encoder/decoder, SaT | Darija quality check on FLORES+ (`scripts/01_sonar_darija_check.py`) |
| Input | - | Arabizi normalizer, Darija/MSA/French language ID, fr-darija factory glossary |
| Model | LCM MSE recipe, trainer, datacards | `base_lcm_small_ma` (~115M) + single-GPU recipe (`lcm_extension/`) |
| Data | Wikipedia prep script | Darija corpora pipeline, synthetic Moroccan factory reports |
| Output | - | Traceability, Gradio demo, FastAPI service |
| Evaluation | ROUGE | LCM vs token LLM, fr/darija consistency, latency |

## Quick start

```bash
git clone https://github.com/AnassHadri99/conceptbrief-ma && cd conceptbrief-ma
pip install -e ".[dev]" && pytest            # normalizer, planner, tracing: no GPU needed

# SONAR (GPU): install torch + fairseq2 matching your CUDA first, see the SONAR README
pip install -e ".[sonar,segment,app]"
python scripts/01_sonar_darija_check.py      # does SONAR understand Darija? (FLORES+, gated: accept terms first)
                                             # or, no install: notebooks/01_sonar_darija_check.ipynb on Colab
python scripts/03_make_synthetic_reports.py --n 3000
python app/gradio_app.py
```

Training the LCM uses the upstream repo checked out under `third_party/large_concept_model`; see
[`lcm_extension/README.md`](lcm_extension/README.md). Note the upstream repo pins `fairseq2==0.3.0rc1` while recent
`sonar-space` wants `fairseq2>=0.5.2`: keep one environment per stage, or embed with the `hf` backend.

## Repository layout

```
src/conceptbrief/   normalize/ (arabizi, langid) · segment · encode (SONAR) · planners/ · trace · pipeline
lcm_extension/      small LCM architecture + single-GPU recipe for the upstream repo
scripts/            01 SONAR darija check · 02 data -> Parquet concepts · 03 synthetic factory reports
app/ api/           Gradio demo · FastAPI /brief
data/               fr-darija factory glossary
notebooks/          step-by-step Colab notebooks (week 1: SONAR x Darija)
docs/               roadmap, dataset card
tests/              pytest, runs on CPU with a fake codec
```

## Results

### Week 1: does SONAR understand Darija? Yes, at the sentence level.

Cross-lingual retrieval error (xsim) on FLORES+ `dev` (997 sentences): for each sentence, is its nearest neighbour
in the other language its true translation? Lower is better. Encoder: SONAR text encoder
(`cointegrated/SONAR_200_text_encoder` port), [notebook](notebooks/01_sonar_darija_check.ipynb).

![SONAR x Darija](results/01_sonar_darija_check.png)

| Direction | xsim error |
| --- | --- |
| Darija (`ary_Arab`) -> French | 0.5 % (about 5 / 997) |
| Darija -> Modern Standard Arabic | 0.4 % (about 4 / 997) |
| Modern Standard Arabic -> French | 0.0 % |
| French -> English (reference) | 0.0 % |

Takeaway: a Darija sentence and its French translation land on almost the same concept vector, so a concept model
can plan in one space for both languages. Limits: FLORES+ is clean, Arabic-script, edited text; real factory notes
are code-switched and often in Arabizi, which is what weeks 5-6 test.

### Next

_Week 6: ROUGE-L vs a token LLM (Atlas-Chat-2B), fr/darija consistency, latency, and failure cases._

## Limits and licenses

- **Research demonstrator.** The SONAR text encoder and decoder are released by Meta under a **non-commercial**
  license. A company deployment needs a commercial license or a different encoder; the `ConceptCodec` interface is
  there so it can be swapped.
- Code in this repo: MIT. Upstream LCM code: MIT.
- Darija datasets used for training (Goud-sum, Atlaset, DODa) are for research; check each license before reuse.
- The factory reports in `scripts/03_make_synthetic_reports.py` are **synthetic**.

## Credits

Large Concept Models (Meta FAIR), SONAR (Meta FAIR), SaT/wtpsplit, AtlasIA and the DODa team for Darija resources.
Author: Anass, AI engineering student (INE).
