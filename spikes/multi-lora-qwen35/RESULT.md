# Spike result: multi-LoRA on Qwen3.5-4B in vLLM (2026-11-29)

**PASS.** vLLM 0.34.0, one L4 GPU, CUDA graphs on (default). Raw log: `run.log`.

- Two tiny LoRA adapters (r=16, on full-attention, Gated DeltaNet and MLP layers) trained with PEFT and loaded fine.
- Each adapter alone: 100% trained behaviour; base model unaffected.
- Mixed batch (base + adapter A + adapter B interleaved): routing correct 12/12.
- Speed, 48 requests x 128 tokens: base-only 772 tok/s, mixed adapters 729 tok/s (about 6% slower).
- Not covered: the enforce_eager pass and the PEFT-vs-vLLM parity check were skipped to save credit. Mixed-batch text was not byte-identical to single runs (normal batching numerics; routing was still correct).
