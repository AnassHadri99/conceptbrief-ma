# Small LCM architectures for a single 16 GB GPU (Kaggle P100/T4, Colab T4).
#
# How to use: append this block to
#   third_party/large_concept_model/lcm/models/base_lcm/archs.py
# (the @lcm_arch decorator registers the architecture when that module is imported).
# Based on `base_lcm_1_6B` from facebookresearch/large_concept_model (MIT).

from lcm.models.base_lcm.builder import (
    BaseLCModelConfig,
    LCMFrontendConfig,
    ProjectionConfig,
    TransformerConfig,
    lcm_arch,
)


@lcm_arch("base_lcm_small_ma")
def base_lcm_small_ma() -> BaseLCModelConfig:
    """~115M-parameter MSE LCM: 12 layers, model_dim 768 (vs 32 x 2048 for 1.6B)."""
    model_dim: int = 768
    return BaseLCModelConfig(
        max_seq_len=512,  # concepts, i.e. sentences per document
        model_dim=model_dim,
        sonar_embed_dim=1024,
        sonar_normalizer_name="dummy_sonar_normalizer",  # replace by a fitted normalizer (week 3)
        frontend=LCMFrontendConfig(),
        lcm=TransformerConfig(
            final_dropout_p=0.0,
            attention_dropout_p=0.0,
            dropout_p=0.1,
            mha_output_proj_bias=True,
            ffn_inner_dim=model_dim * 4,
            num_attn_heads=12,
            num_layers=12,
            pos_embedding_style="rope",
            use_swiglu=True,
            layer_normalization_style="rms",
        ),
        postnet=ProjectionConfig(),
    )


@lcm_arch("base_lcm_tiny_ma")
def base_lcm_tiny_ma() -> BaseLCModelConfig:
    """~15M-parameter variant for smoke tests and CPU debugging."""
    model_dim: int = 384
    return BaseLCModelConfig(
        max_seq_len=256,
        model_dim=model_dim,
        sonar_embed_dim=1024,
        sonar_normalizer_name="dummy_sonar_normalizer",
        frontend=LCMFrontendConfig(),
        lcm=TransformerConfig(
            ffn_inner_dim=model_dim * 4,
            num_attn_heads=6,
            num_layers=6,
            pos_embedding_style="rope",
            use_swiglu=True,
            layer_normalization_style="rms",
        ),
        postnet=ProjectionConfig(),
    )
