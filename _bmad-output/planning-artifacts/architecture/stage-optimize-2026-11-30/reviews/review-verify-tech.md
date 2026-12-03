# Review: technical claim verification, Optimize stage spine (2026-12-03)

Method: ~9 web calls. Limits: the TRL docs fetched are the `main` docs, not a pinned 1.19.0 page; no PEFT/TRL GitHub issue tracker search succeeded for Qwen3.5 + DPO. "Not found" below means not found, not proven absent. No source gave a measured DPO wall-clock for a 4B model on Modal.

Verdict: the DPO config claims (loss list, weights, ld_alpha, adapter-disabled reference) are broadly correct, but the spine commits to unverified items (Gated DeltaNet LoRA targets, a 1.19.0 pin, cost, GGUF of a multimodal arch, Wilson at small N) that need a spike before being frozen.

## Findings

### F1 - HIGH - "LoRA on all linear layers" on Qwen3.5-4B
- Item: OP-5 Training settings.
- Issue: Qwen3.5-4B is a multimodal model (has a vision encoder; model card loads via `AutoModelForMultimodalLM`; arch reported as `Qwen3_5ForConditionalGeneration`). PEFT `all-linear` will also wrap vision-tower linears and possibly the tied embedding/MTP head parts; it will not be limited to the text decoder. Layout is 8 x (3 Gated DeltaNet + 1 gated attention), so q/k/v/o-only targets hit only ~25% of token mixers. DeltaNet projections are named `in_proj_qkv`, `in_proj_z`, `in_proj_b`, `in_proj_a`, `out_proj` (a public Qwen3.5-4B adapter config targets these). Docs: TRL rejects PEFT adapters targeting `lm_head` (tied vocab here, so `all-linear` exclusion matters).
- Evidence: https://huggingface.co/Qwen/Qwen3.5-4B ; https://huggingface.co/jeeejeee/qwen35-4b-text-only-sql-lora/blob/main/adapter_config.json ; https://arxiv.org/pdf/2605.26045 ; https://huggingface.co/docs/trl/main/en/dpo_trainer (Compatibility and constraints)
- Fix: freeze an explicit regex in `optimize.yaml` limited to `model.language_model.layers.*` covering `q_proj,k_proj,v_proj,o_proj,gate_proj,up_proj,down_proj,in_proj_qkv,in_proj_z,out_proj` (decide on `in_proj_a/b`: tiny, optional); exclude vision tower and lm_head. Add a startup assertion that the count of wrapped modules in both layer types is nonzero. Say "text decoder" in the spine, not "all linear".

### F2 - HIGH - No evidence found on TRL DPO + PEFT + Qwen3.5 stability; fast-path dependency unverified
- Item: OP-5, Stack.
- Issue: no GitHub issue or report of DPOTrainer on Qwen3.5 was found, so "works" is unproven either way. The model card needs development-build transformers and does not mention flash-linear-attention / causal-conv1d; Gated DeltaNet layers typically fall back to a slow torch path without them (not confirmed from a source here). Also `padding_free` is currently disabled in TRL ("warns and falls back"), so no flatten speedup. Docs say a string-loaded model defaults to float32 unless `model_init_kwargs dtype` is set, which would double memory and time.
- Evidence: https://huggingface.co/Qwen/Qwen3.5-4B ; https://huggingface.co/docs/trl/main/en/dpo_trainer
- Fix: add a 1-hour smoke test in the lab (10 pairs, 5 steps, LoRA, bf16, with and without fla/causal-conv1d) as a gate on the Stack row. Pin transformers, peft, fla, causal-conv1d versions alongside TRL; set `model_init_kwargs={"dtype": bfloat16}`.

### F3 - MEDIUM - TRL "1.19.0" pin not verifiable; fields exist on current docs
- Item: Stack.
- Issue: the current `main` docs confirm `loss_type: list[str]`, `loss_weights`, `ld_alpha`, `beta` in `DPOConfig`, but the docs reference a 2026-07 paper (UDPO), i.e. main is newer than a guaranteed 1.19.0 snapshot. I could not confirm 1.19.0 specifically, nor the 1.x API stability (e.g. `padding_free` temporarily unavailable, `precompute_ref_log_probs` semantics).
- Evidence: https://huggingface.co/docs/trl/main/en/dpo_trainer
- Fix: check `pip index versions trl` and read the 1.19.0 tag's `dpo_config.py`; pin in a lockfile and run a config-parse test in CI.

### F4 - MEDIUM - Recipe B (`['sigmoid','sft']` + weights) plus `ld_alpha`: each is supported, the combination is undocumented
- Item: OP-5 recipes A/B.
- Issue: docs show `loss_type` list with `loss_weights` (example `["sigmoid","bco_pair","sft"]`, `[0.8,0.2,1.0]`), `sft` is plain NLL on chosen, and the docs list no restriction between `ld_alpha` and any loss type or list. But the docs do not state whether ld_alpha applies to the logps feeding `sft`. If `loss_weights` is omitted, weights default to 1.0 each, so sft is weighted equally to DPO, which dominates the gradient on 100 pairs. Note the docs say the default LR is 1e-6 and recommend about 1e-5 for adapters; frozen LRs should respect this. Also `f_divergence_type` non-default is allowed for sigmoid and sft only.
- Evidence: https://huggingface.co/docs/trl/main/en/dpo_trainer (Multi-loss combinations; DPOConfig params)
- Fix: set explicit `loss_weights` (e.g. `[1.0, 0.1-0.3]`) in the spec for B; for recipe A keep `ld_alpha` and decide whether B also uses it (state it, since A vs B should differ by one variable). Add a unit test that instantiates DPOConfig for A, B, C and runs 2 steps.

### F5 - MEDIUM - Reference model handling
- Item: OP-5 (implicit).
- Issue: correct as designed: with `ref_model=None` and a PEFT policy, the trainer uses the initial policy (adapter disabled), so no second copy is loaded. Caveats from docs: `ref_model` cannot itself be a PeftModel; `sync_ref_model` is unsupported with PEFT; `precompute_ref_log_probs` is available to save memory.
- Evidence: https://huggingface.co/docs/trl/main/en/dpo_trainer
- Fix: state "ref = adapter-disabled base, no `sync_ref_model`" in the spine. Note the reference must be the shipped base/shared model: if DPO is trained on a base that was already SFT'd/merged, say which.

### F6 - HIGH - Time/cost for 100-300 pairs is not evidenced; spine has only a cap, not an estimate
- Item: OP-5 Budget, TG-11/AD-26.
- Issue: no published measurement for DPO of a 4B LoRA on Modal was found. Reported Modal list prices (third-party aggregators, not live-verified): L4 ~$0.80/h, A10 ~$1.10/h, H100 ~$3.95/h. Back-of-envelope (my estimate, unmeasured): 300 pairs x 3 epochs, ~1k tokens per sequence, 2 sequences + ref forward, gradient checkpointing on: roughly 5-30 min per recipe on H100, longer on L4/A10 and much longer if Gated DeltaNet falls back to the torch path (F2). So 3 recipes plus dev scoring plus rehearsal is likely a few dollars, but cold-start, image build, model download and dev-set generation per candidate likely dominate. "Pruned cheapest-first" is undefined without per-recipe cost estimates.
- Evidence: https://modal.com/pricing ; https://dupple.com/learn/modal-pricing
- Fix: make the lab spike measure and record sec/step and peak VRAM per GPU class, and store them in `optimize.yaml` as the budget estimator. Use one function container for all three recipes to share the model download. Verify live Modal prices at implementation.

### F7 - HIGH - Small-N DPO risk is not addressed (100 pairs minimum)
- Item: OP-4 minimum, OP-5.
- Issue: no source gives a validated pair-count threshold. Literature and practitioner guidance: likelihood displacement (chosen log-probs fall while loss falls) is a known failure; overfitting by suppressing rejected completions; beta around 0.1 default, below ~0.05 collapse risk, above ~0.3 little change (book preview, low confidence); about 1 epoch often enough for small preference sets (low confidence); an NLL anchor on chosen (recipe B) is the commonly recommended mitigation. With 100 pairs and batch 8, an epoch is ~12 steps; 3 default epochs is ~36 steps, so overfit and noise-fit risk is real, and small gains on the dev set may be noise (see F9). Recipe C "higher beta" is sensible; defaults of 3 epochs are not.
- Evidence: https://arxiv.org/html/2502.07599v1 (DPO-Shift) ; https://dev.to/ji_ai/dpo-likelihood-displacement-why-chosen-responses-get-rarer-118a ; https://www.manning.com/preview/llm-customization-and-fine-tuning/chapter-8 ; https://arxiv.org/pdf/2502.14560 ; https://arxiv.org/pdf/2603.20100
- Fix: freeze 1-2 epochs for N<300 (override TRL's 3.0 default), beta grid 0.1/0.3 (C = 0.3), LR about 5e-6 to 1e-5 with LoRA, early stop on `rewards/accuracies` plateau, and log `logps/chosen` drift; auto-reject a candidate whose chosen logps drop sharply. Consider N-dependent thresholds: below some N, skip DPO and flag "DPO skipped, too few pairs" (the dev-only gating in OP-5 already guards the outcome, but cost is wasted).

### F8 - MEDIUM - Merge and GGUF Q8_0 conversion
- Item: OP-6, AD-8.
- Issue: no confirmed merged-LoRA Gated DeltaNet bug found, but related reported hazards: (a) converter failure "BPE pre-tokenizer was not recognized" after fine-tuning Qwen3.5-4B (tokenizer files must be those of the exact base revision); (b) Qwen3.5 is registered as `Qwen3_5ForConditionalGeneration`, so some tooling (Unsloth Studio) treats it as VLM and its merge path wrote nothing; workaround reported: convert bf16 GGUF with llama.cpp first, then quantize; (c) Gated DeltaNet support in llama.cpp landed via recent PRs (e.g. 19139, 20416 mentioned), so pin llama.cpp to a recent commit; (d) vision projector (mmproj) is a separate GGUF, so a text-only ship needs no mmproj, but the vision tower must be handled consistently when merging; (e) merge in bf16 then quantize to Q8_0 (not merge into a quantized base).
- Evidence: https://discuss.huggingface.co/t/the-bpe-pre-tokenizer-was-not-recognized/175714 ; https://github.com/unslothai/unsloth/issues/4893 ; https://huggingface.co/AesSedai/Qwen3.5-35B-A3B-GGUF/discussions/6 ; https://github.com/ggml-org/llama.cpp/issues/20651
- Fix: pin llama.cpp commit; pipeline = PEFT `merge_and_unload` in bf16 -> `convert_hf_to_gguf.py` bf16 -> `llama-quantize Q8_0`; add an automatic parity test (merged GGUF vs adapter-on HF on ~50 dev prompts: greedy token agreement or score within tolerance) as a hard gate before OP-6/OP-7. Also the rehearsal already runs the shipped tuple, which is the right place to catch conversion damage; make that explicit.

### F9 - HIGH - Wilson 95% lower bound as the rehearsal criterion
- Item: OP-7 pass condition.
- Issue: Wilson is a sound interval for binomial proportions, including small n and rates near 0 or 1 (better than Wald), so the choice of method is sensible. Problems are in how it is used: (1) with a per-category n of, say, 30-50 cases, the lower bound sits far below the point estimate (about 0.84 at 45/50 with 95%; about 0.73 at 28/30), so "lower bound clears every threshold" requires either a very high true rate or large n and will fail good bots; (2) one-sided at 95% across ~7+ categories and up to 4 holdout looks is a multiple-comparison and repeated-use problem, and reusing the holdout up to 4 times adds adaptive overfitting, so passing the rehearsal is not a calibrated predictor of the gate; (3) it only makes sense if rehearsal thresholds equal gate thresholds and the gate uses a comparable statistical rule. (Reasoned from standard statistics; not cited from a source in this run.)
- Evidence: standard method; none retrieved in this run (not cited).
- Fix: fix a minimum n per category in the test-gen spec so the achievable lower bound can clear the threshold (compute required n = f(threshold)); use a one-sided 90 or 95% bound deliberately and say so; state the expected false-fail rate; consider failing the rehearsal only when the upper bound is below threshold, or using the lower bound of a looser (e.g. 80%) interval, and report both bounds. Document the holdout-reuse limit as a bias risk, not just a count.

### F10 - LOW - Refusal-balanced pairs and `rewards/accuracies`
- Item: OP-4.
- Issue: not a verification item; just note DPO's weakest property for short refusal vs answer pairs is length/format shortcut (hence ld_alpha is a good choice). Retained.
- Fix: none required.

## Sources
- https://huggingface.co/docs/trl/main/en/dpo_trainer
- https://huggingface.co/Qwen/Qwen3.5-4B
- https://huggingface.co/jeeejeee/qwen35-4b-text-only-sql-lora/blob/main/adapter_config.json
- https://arxiv.org/pdf/2605.26045
- https://discuss.huggingface.co/t/the-bpe-pre-tokenizer-was-not-recognized/175714
- https://github.com/unslothai/unsloth/issues/4893
- https://huggingface.co/AesSedai/Qwen3.5-35B-A3B-GGUF/discussions/6
- https://dupple.com/learn/modal-pricing
- https://arxiv.org/html/2502.07599v1
- https://dev.to/ji_ai/dpo-likelihood-displacement-why-chosen-responses-get-rarer-118a
- https://www.manning.com/preview/llm-customization-and-fine-tuning/chapter-8
