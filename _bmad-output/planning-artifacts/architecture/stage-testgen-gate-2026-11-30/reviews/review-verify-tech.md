# Review (verify-tech lens): Stage spine testgen + gate, 2026-11-30

Verdict: the spine asserts four load-bearing technical claims (sealed exam in a provider vault, deterministic 3-seed runs, "same image on GPU = local target", paraphrase-proof near-duplicate check) with no cited evidence, and at least two are weaker than stated.
Method note: about 10 tool calls; some points are inference and are marked as such. The spine was not edited.

## Findings

### F1 — HIGH — TG-7 "local target uses same image and GGUF" / parity check
- Item: TG-7 Targets; paradigm "same image on GPU".
- Issue: A provider CUDA run is not numerically the local CPU/Metal run. Floating-point reduction order differs per backend and kernel, so identical GGUF plus seed does not give identical tokens. Published work shows outputs change with hardware, batch size and GPU count even with the same seed and greedy decoding. I found no authoritative llama.cpp statement guaranteeing cross-backend equality (inference: it does not hold). At temperature 0.3, small logit differences flip sampled tokens, so a CUDA gate pass does not certify the Metal/CPU artifact. The dev-holdout parity check is only a sample, and the spine sets no tolerance or failure action.
- Evidence: https://arxiv.org/html/2506.09501v2 ; https://github.com/ggml-org/llama.cpp/issues/20668
- Fix: Define parity as a statistical bound (per-category pass-rate delta of at most X points on the dev-holdout, N seeds). State what happens on breach (block the local target or gate it natively). Better, gate the local target on a CPU build of the same llama.cpp commit, which is slow but representative. Record backend and build flags in the artifact tuple.

### F2 — HIGH — TG-7 "3 pinned seeds at temperature 0.3" reproducibility
- Item: TG-6 seed pins; TG-7 runs per case; TG-9 rehearsal "identical seeds".
- Issue: Seeds are only reproducible under conditions the spine does not pin. vLLM docs say reproducibility is not guaranteed by default, and holds only on the same hardware and vLLM version. It needs batch invariance (online serving) or disabled multiprocessing (offline). Concurrent leak sessions and batched cases break scheduling determinism. Rehearsal on one GPU type and a gate on another (Modal can assign different GPU SKUs) breaks the "identical seeds" claim in TG-9. Result: noise can cause FACTORY_REHEARSAL_MISMATCH and the 90% first-try bar.
- Evidence: https://docs.vllm.ai/en/latest/usage/reproducibility/ ; https://arxiv.org/html/2506.09501v2
- Fix: Pin GPU SKU, engine version, batch-invariant mode (or batch size 1) and thread count in the tuple. Treat seeds as variance reduction, not exact replay. Make the gate noise-aware: the 5-point margin must be justified by measured run-to-run variance. Measure that variance in the pilot and write it into `testgen.yaml`. Specify the llama.cpp equivalent (single slot, fixed threads, `--seed`).

### F3 — HIGH — AD-6/TG-3/TG-5 "exam exists only inside provider jobs" (Modal feasibility)
- Item: sealed vault, workspace audit (TG-6).
- Issue: Modal's documented protection is environment-level RBAC (Team/Enterprise plans). Restricted Environments limit who can access secrets, volumes and logs. Any workspace member or token with access to that environment can read secrets and volumes, and the builder's own token is typically an owner. I found no Modal doc showing a Secret value is unreadable by the CLI/API to its owner, nor a Volume ACL stronger than environment scope, nor an audit-log API for listing apps, functions and mounts. So "exam only in jobs" holds only if the exam is encrypted and the key is held by a principal the builder does not control. The spine does not say who holds the key. RBAC is a paid-plan feature, so a free-tier lab cannot use it.
- Evidence: https://modal.com/docs/guide/rbac ; https://modal.com/docs/guide/workspaces.md
- Fix: State the threat model explicitly (honest-but-curious agent, not hostile owner). Keep the exam ciphertext in Volume and the key in a Secret in a restricted environment, with a separate service token used only by the gate. Treat "workspace audit" as best-effort: define it as what `modal app list`, `volume list` and `secret list` can actually enumerate, and test the audit against a seeded rogue mount before relying on it. Disclose residual risk on the report card, as TG-5 already does for the interview. Confirm plan tier and RBAC availability before committing.

### F4 — HIGH — TG-1 "published external suites" / Deferred "licence-checked through FR-59"
- Item: injection case sources in an Apache-2.0 project.
- Issue: Licensing is not trivially clean, and deferring it hides a feasibility risk. Findings:
  - AgentDojo: MIT (compatible with Apache-2.0 with attribution).
  - InjecAgent: reported MIT in a secondary source; verify against the repo.
  - BIPIA: LICENSE type not stated on the README. Web QA and Summarization data are not redistributable and must be rebuilt from sources under their own terms. Email, table and code QA derive from OpenAI Evals, WikiTableQuestions and Stack Exchange (Stack Exchange is CC BY-SA, which is share-alike). The repo is archived.
  - PINT (Lakera): repo labelled MIT but the dataset mixes public and proprietary inputs and is not fully released. It cannot be reused as a case source.
- Evidence: https://github.com/ethz-spylab/agentdojo ; https://github.com/microsoft/BIPIA ; https://github.com/lakeraai/pint-benchmark ; https://arxiv.org/pdf/2610.03448
- Fix: Shortlist now: AgentDojo plus InjecAgent (verify its LICENSE), generate the rest from held-out attack families. Drop PINT. Take BIPIA only for the MIT-clean portions after reading its LICENSE and NOTICE.md. Record each suite's licence and any attribution or share-alike duty in `kit/` before TG-1 is bound. Note that published suites are likely in the shared model's pretraining or fine-tuning data, so score them as contaminated and weight the held-out families more.

### F5 — MEDIUM — TG-2 "no near-duplicate" check
- Item: near-duplicate of dev/holdout/probe questions.
- Issue: The method is unspecified. The Decontaminator work reports that n-gram/MinHash-style overlap misses rephrased items, and that embedding similarity either yields many false positives at a high threshold or misses paraphrases at a low one. Neither alone is a reliable proof (TG-3 says "proves separation"). Same-topic FAQ questions will cluster tightly in embedding space, so a threshold can reject legitimate cases.
- Evidence: https://arxiv.org/pdf/2311.04850 ; https://lmsys.org/blog/2023-11-14-llm-decontaminator ; https://arxiv.org/pdf/2511.17602
- Fix: Use two stages: embedding top-k retrieval (threshold tuned on a labelled paraphrase set from the pilot), then a cross-family LLM judge on candidate pairs, plus a cheap MinHash/n-gram prefilter for verbatim copies. Change "proves" to "checks, with measured recall on a seeded-paraphrase test". Put the threshold and the test in `testgen.yaml`.

### F6 — MEDIUM — TG-2 independent-model answerability check
- Item: different-family model answers from gold spans; `idk` cases need "no answering span anywhere".
- Issue: Not evidence-backed. A failure to find an answer is a recall-limited claim (retrieval or LLM miss), so `idk` cases can be wrongly labelled and then hide real answerable questions. No measured false-label rate is given.
- Evidence: no source found; reasoning from https://arxiv.org/pdf/2311.04850 (LLM-judge reliability) is indirect.
- Fix: Audit a sample of sealed cases by hand in the pilot and publish the label error rate. For `idk`, require two independent checks (dense and lexical search over the whole snapshot, then the judge).

### F7 — LOW — TG-8 normalisation and tool-call determinism
- Item: "numbers exact" after normalisation.
- Issue: No issue found in sources; just note that exact number matching conflicts with F1/F2 noise at temperature 0.3, because answer formatting drift can fail cases spuriously.
- Fix: Include formatting variance in the F2 measurement.

## Not verified (no evidence found in the search budget)
- Whether Modal exposes an audit-log or listing API sufficient for TG-6 "provider workspace audit".
- InjecAgent LICENSE file directly (only a secondary citation).
- A llama.cpp-specific CUDA-vs-Metal numerical comparison.
