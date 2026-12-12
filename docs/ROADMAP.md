# Roadmap (8 weeks, ~12 h/week, one 16 GB GPU)

Each week ends with something visible on GitHub.

- [x] **Week 1: SONAR and Darija.** Done 2026-12-12: Darija -> French xsim error 0.5 % on FLORES+ dev. Install, encode/decode fr/ar/darija, run `notebooks/01_sonar_darija_check.ipynb` on Colab (or `scripts/01_sonar_darija_check.py`).
  Deliverable: score table in the README. LinkedIn post 1: "Does a Meta model understand Darija at the level of ideas?"
- [ ] **Week 2: data pipeline.** `scripts/02_prepare_data.py` on French/Arabic Wikipedia, Goud-sum and part of Atlaset
  (~1-2M sentences) into Parquet; declare the datacard. Deliverable: corpus statistics.
- [ ] **Week 3: train the small LCM.** `base_lcm_small_ma` with `lcm_extension/recipes/mse_small_ma.yaml`, fit the
  embedding normalizer, W&B curves. Deliverable: checkpoint + curves.
- [ ] **Week 4: summarization fine-tuning + decision point.** Fine-tune on Goud-sum and French summaries; implement
  `planners/lcm.py`. If generated concepts decode to vague sentences, ship LCM-guided extractive selection instead.
  LinkedIn post 2: what the small LCM gets right and wrong.
- [ ] **Week 5: Moroccan layer.** Arabizi normalizer v1 (train on DODa Arabizi/Arabic pairs, keep rules as fallback),
  glossary, 2,000-5,000 synthetic reports, ~100 reviewed by a line technician. Publish the dataset on Hugging Face.
- [ ] **Week 6: evaluation.** ROUGE-L, fr vs darija consistency (same report, same brief?), latency, comparison with
  a token LLM (Atlas-Chat-2B), human review of 50 cases. Report failures too.
- [ ] **Week 7: product.** Traceability in the UI, FastAPI, Gradio Space, demo GIF.
- [ ] **Week 8: launch.** Final README, model card, blog post, 2-minute video, main LinkedIn post.
