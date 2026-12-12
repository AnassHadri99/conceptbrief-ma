# lcm_extension

Files that extend [facebookresearch/large_concept_model](https://github.com/facebookresearch/large_concept_model) (MIT)
for a single 16 GB GPU. They are copied into the upstream checkout at `third_party/large_concept_model`.

| File | Goes to | Purpose |
| --- | --- | --- |
| `archs_small.py` | append to `lcm/models/base_lcm/archs.py` | registers `base_lcm_small_ma` (~115M) and `base_lcm_tiny_ma` (~15M) |
| `recipes/mse_small_ma.yaml` | `recipes/train/pretrain/` | single-GPU MSE pre-training recipe |

Datacard: declare `conceptbrief_pretrain` in `lcm/datacards/datacards.yaml`, pointing at the Parquet
files written by `scripts/02_prepare_data.py`. Check the column names expected by the datacard schema
against the upstream example before the first run.

Train (one GPU):

```bash
cd third_party/large_concept_model
CUDA_VISIBLE_DEVICES=0 torchrun --standalone --nnodes=1 --nproc-per-node=1 \
    -m lcm.train launcher=standalone \
    +pretrain=mse_small_ma \
    ++trainer.output_dir="checkpoints/small_ma" \
    +trainer.use_submitit=false
```

Parameter counts above are estimates (per layer: 4d² attention + 3·d·4d SwiGLU ≈ 9.4M at d=768); print the real number in the first run.
