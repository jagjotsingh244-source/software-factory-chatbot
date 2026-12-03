# Adversarial review: Optimize stage spine (OP-1..OP-8)

Reviewed against the initiative spine (AD), Build spine (BD), testgen-gate spine (TG) and PRD FR-24..29, 54, 67..69 (FR-31/62 as cross-refs). Spines not edited. Severity: critical > high > medium > low.

Verdict: the stage is sound in shape, but selection, adapter decision and rehearsal all read the same small sets with no separation, the rehearsal pass rule is mathematically unreachable for small categories, and several PRD obligations (dev-holdout, FR-27 spend cap/retry, FR-26 test-data exemption) were silently dropped.

## CRITICAL

### C1. Dev-set overfitting: train, tune and judge on the same cases; PRD dev-holdout dropped (OP-2, OP-4, OP-5, OP-6; FR-24, FR-28)
- Pairs come from dev mistakes (OP-4), fixes are kept on dev delta (OP-2), the DPO winner is picked on dev (OP-5). The same cases are fit and scored. Each kept fix demands "raises target, lowers no other", a zero-tolerance test over ~7 categories on small n, repeated for dozens of fixes: a noise ratchet (winner's curse, multiple comparisons). Nothing in the spine mentions the dev-holdout.
- OP-6 compares the adapter on "the holdout" (the TG-3 rehearsal set). FR-28 says the dev-holdout (>=50, part of dev, never a pair source). Contradiction, and it double-spends the TG-3 holdout (see C2).
- **Tightened OP-2/4/5/6:** (a) the sealed job fixes `dev_fit` and `dev_holdout` (>=50, FR-24) by intent cluster; pairs, cause grouping and fix targeting read `dev_fit` only; no pair from `dev_holdout` (record check in the pair record). (b) A fix is kept iff paired per-case improvement on `dev_fit` exceeds a frozen noise margin (>= max(2 cases, paired CI>0)) AND no category on `dev_holdout` falls by more than a frozen tolerance; at most N kept fixes per layer (frozen). (c) DPO winner and OP-6 adapter decision are scored on `dev_holdout` per FR-28 (2 points correct-and-grounded, no FR-31 measure worse). (d) The TG-3 holdout is used for rehearsal only, never for selection. (e) If no candidate satisfies "no category worse", the rule is: no winner, adapter dropped (currently undefined).

### C2. Rehearsal pass condition is unreachable for small categories, and is adaptively biased (OP-7; TG-3, TG-9)
- Wilson 95% lower bound at 100% observed = n/(n+3.84). With TG-3's minimum of 15 per category it is ~0.80 even for a perfect bot. Any gate threshold above ~0.80 (check FR-31) can never be "cleared", so the stage always ends in OP-8. n>=35 is needed for 0.90 and n>=73 for 0.95.
- The same holdout is read for the adapter decision, then up to 3 rehearsals, each followed by fixes steered by its category rates: adaptive reuse. The final pass is a selected-on-holdout result, so a gate miss is mislabelled `FACTORY_REHEARSAL_MISMATCH` (TG-9) when it is really optimize overfit.
- **Tightened OP-7:** pass = per-category Wilson lower bound >= `threshold - delta(n)`, where `delta(n)` is frozen in `optimize.yaml`, or require the sealed job to size each gated category so LB(100%) >= threshold (and TG-3 minimum rises accordingly). Rehearsal is a decision on a holdout never used for selection (C1d). `FACTORY_REHEARSAL_MISMATCH` is suppressed when the rehearsal count was >1.

## HIGH

### H1. DPO candidates scored on a different artifact than ships; Q8_0 may erase the delta (OP-5, OP-6, AD-8)
- Candidates are "scored on the dev set" (train env, HF bf16 or vLLM). The shipped file is merged-then-Q8_0 under llama.cpp (AD-8; vLLM never serves). Recipe C (higher beta, closest to base, wins ties) has the smallest weight delta, the most exposed to Q8_0 rounding. The winner under bf16 can differ after conversion; LoRA on Gated DeltaNet projections may also land on fused or reordered GGUF tensors.
- **Rule:** the OP-5 winner and the OP-6 comparison are both scored through the shipped path (merge into the manifest-hash bf16 weights, then converter, then Q8_0 GGUF, then llama.cpp, same scorer/seeds). Both arms of OP-6 are Q8_0 tuples. Convert at least the top 2 candidates before choosing (cost counted in the cap). Record the converter and llama.cpp build in the change log. Merge base is the `base_model_manifest` weights hash, never an existing GGUF.

### H2. Adapter goes stale when later fixes change its inputs (OP-2 loop, OP-5, OP-6, OP-7)
- A failed rehearsal returns to OP-2 and may change retrieval settings (chunk count), prompt slots or rules after the adapter was trained and accepted. Pairs were built with the context and prompt in force at the time; the adapter decision no longer describes the shipped bot. Whether DPO re-runs per loop is also unspecified (credit cost).
- **Rule:** the adapter, its OP-6 decision and each rehearsal bind to `config_hash = {settings hash, prompt-slot hash, rules hash, manifest rev, contract version}`. Any change invalidates the adapter decision: re-run OP-6 on `dev_holdout` (and retrain only if the change is to retrieval/prompt slots, once per restart, within the cap). The rehearsal tuple hash must equal the gate tuple hash, or the gate refuses.

### H3. Answer text smuggled through "allowed" channels (OP-2.2, OP-3; AD-21, FR-25)
- "Force an abstain or a hand-off" and "block a topic" emit a canned message. Who writes it? If the rule writes it, it is answer text (e.g. "Returns take 30 days, please contact..."). A static check for "returns a string reaching the reply" cannot decide data flow; and string constants in a `route` rule can carry answers in tool arguments, search filters or logs.
- Prompt slots (OP-2.2) can carry business facts as "examples written from snapshot content"; that is a hard-coded answer channel outside AD-21's overlap scan, which covers rules only. Facts also freeze stale content.
- **Rule:** (a) every reply string a rule can cause is a registered template id in `contract/` (fixed text, no business facts, owned by the maintainer); rules reference ids only, any other string literal over 16 chars or any digit/currency token in a rule is rejected statically (default-deny, not detect-leak). (b) Prompt slots may hold only instructions and structure, plus contract-declared example slots whose content is checked: no snapshot-fact tokens (numbers, names, prices) appear in slot text outside the retrieved-context slot. (c) The AD-21 overlap scan also runs on `dev_fit`/holdout in optimize, and on prompt slots at the gate. (d) A one-shot sealed overlap preflight (boolean only, counted in the vault log) is allowed once per rehearsal so an integrity failure does not burn a counted gate run.

### H4. "Sit the exam anyway" bypasses BD-12/TG-10 limits (OP-8; BD-12, TG-10, FR-29, FR-69)
- BD-12: proceed only for causes marked `proceedable` (quality causes); safety causes (`injection`, `leak`) offer fix/pause/exit only, proceed at most once per stage per restart, and `floor_waived` is recorded. OP-8 offers proceed for any of the top-3 causes, has no exit option, no once-per-restart limit and no `floor_waived`-style record. TG-10 offers fix or exit at the gate. FR-69 refuses a restart with no recorded data/spec change; OP-8 "fix" doesn't say so.
- **Rule:** OP-8 choices are fix / sit-anyway / exit. Sit-anyway is offered only if every top cause is `proceedable: true` in `optimize.yaml` (never `injection`, `leak`, or any FR-31 safety measure), at most once per restart, recorded in `decisions.jsonl` with the waived checks, and counts a gate try. Fix applies FR-69's coverage-check refusal. Define whether the rehearsal counter and holdout-use counter reset on a gate-fail return (they must not reset on anything but a new exam).

### H5. Budget pruning makes compulsory DPO and the FR-27 shortfall path inconsistent (OP-5; FR-27, FR-67, FR-68, AD-26)
- OP-5 prunes recipes "cheapest-first" (AD-26 wording is ambiguous: drop cheapest, or keep cheapest?) until DPO fits. So the PRD shortfall pause only fires if zero recipes fit; a bot can silently end up with a one-recipe "tournament", and a demo bot (FR-27: "must always complete DPO") can be pruned to none. Pruning never reaches the builder as a choice.
- Dropped from FR-27: estimate shown before spend, actual vs estimate on report card, DPO job spend capped at its approved estimate, retry once within remaining cap, then pause; shortfall caused by running out mid-run follows the shortfall path.
- **Rule:** the pruning order is explicit and frozen (drop order B, then A; C always kept, being the safest) with a floor of one recipe; the first recipe is never pruned for a demo bot. If even one recipe plus reserved exam/hosting share doesn't fit, take the FR-27 pause (add credits, or "DPO not run"). Each recipe job has a hard cap at its approved estimate, one retry, then pause. Pruning is shown to the builder before spend and recorded under `facts.json`. Any DPO re-run in the loop (H2) draws on the same remaining cap.

### H6. Pairs bypass the exam-isolation machinery (OP-4; FR-26, AD-6, TG-3)
- Only "dev mistake" pairs have a source case. Refusal, tool-use and injection pairs have no stated origin; if the agent invents the prompts, they were never cluster-assigned or near-duplicate-checked against the exam (that check runs only inside the sealed job for dev top-ups). "No pair uses a holdout case" blocks exact reuse, not paraphrase; same for dev-holdout (C1).
- FR-26 allows fingerprinted test records (FR-50) in tool-use pairs; OP-4's blanket PII scan rejects them: the spine drops an exemption the PRD needs.
- With dev at the minimum (150, of which 50 dev-holdout), and a good bot with few mistakes, 100 pairs mostly come from invented prompts.
- **Rule:** every pair prompt must be a `dev_fit` case id or come from a sealed-job `pair_source` list that has passed the near-duplicate check against holdout and exam; the PII scan exempts FR-50 fingerprinted records; pair records carry `source_cluster`. If `dev_fit` cannot supply 100 pairs, trigger the FR-24 top-up through the sealed job or stop with a reason (currently not stated). Pair choices append to `decisions.jsonl` (AD-20); the pair record holds a reference, not a second copy.

### H7. Probe floor and snapshot invariants missing from the fix loop (OP-2; BD-5, BD-12, FR-62)
- Only in the inherited table. OP-2's "kept" test reads dev only, so a retrieval fix can raise dev and break the Build probe floor, or break the "no worse than proceeded baseline" after `floor_waived`. Raising chunk count also changes prompt length, latency and timeouts (rehearsal timeouts are "identical" to the exam's).
- **Rule:** a settings fix is kept only if it (a) re-passes every BD-5 probe-floor check, or after a BD-12 proceed is no worse than the recorded baseline per check, (b) stays inside the contract range for context budget and latency, (c) changes the settings hash only; the content hash never changes in optimize (dev, holdout and exam derive from it). "Snapshot versions" here means settings versions of one content hash.

### H8. Manifest bump mid-optimize (OP-5; AD-19, AD-18)
- AD-19 marks optimize stale; the spine says nothing. A running DPO job or finished adapter trained on the old base can be merged into a new base, or rehearsed with mixed revisions. And a bump must not refund holdout looks.
- **Rule:** the brief pins `manifest_rev`; every job, adapter and tuple records it. A bump marks the adapter, rehearsal results and in-flight jobs stale (discard, spend not refunded). Build outputs that depend on the model are recomputed per AD-19 before optimize resumes. Holdout-use and credit counters carry over; they reset only with a new exam.

### H9. Holdout-use count is under-specified and too small for the loop (OP-7; AD-6, TG-11)
- "At most 4 per exam": 1 OP-6 comparison plus 3 rehearsals. But every adapter re-decision (H2), and every rerun after a manifest bump or interrupted job, needs another look. Does a provider-failed run count? Who owns the counter? The agent sees category rates up to 4 times; with 15 cases per category, a one-case change shows as a 6.7-point jump, so successive rates are near per-case signals.
- **Rule:** the vault-side runner owns a monotonic per-exam counter, incremented when results are released (not at submit), persisted in `decisions.jsonl`, never reset by gate-fail returns or bumps. Move the OP-6 comparison to `dev_holdout` (C1) so only rehearsals count, cap 3, matching TG-11's reservation. Category rates are bucketed to 5 points or released only as pass/fail plus a per-category margin class.

## MEDIUM

### M1. DPO nondeterminism and noisy winner (OP-5; AD-8)
- No seeds, data order, kernel determinism or library pins beyond TRL; flash-linear-attention/causal-conv1d kernels are not bit-deterministic. "Ties go to C then A" with scores differing by 1 case is not a tie rule, it is noise.
- **Rule:** frozen training seed, data order seeded by `pair_set_hash`, deterministic flags set where supported, adapter hash recorded, results declared reproducible only within the dev-holdout noise margin. A winner must beat the runner-up by the C1 noise margin, else the tie order applies. Merge and convert are bit-deterministic given pinned builds (assert: re-merge gives the same hash).

### M2. DPO training format must come from contract/ (OP-5; AD-9)
- Pairs are tokenised and templated how? Training prompt must be the exact contract assembly (chat template, thinking off, stop tokens, citation format, chunk order, tool-call format). A pair whose context was assembled differently from serving is the "top cause of quality loss after export" (AD-9).
- **Rule:** pair serialisation is done only by `contract/`; chosen/rejected both end with the contract stop token; training asserts the token sequence of a sample pair equals the runtime's for the same input.

### M3. OP-1 cause mapping has gaps (OP-1; TG-8)
- TG-8 labels failures only `retrieval_miss` or `answer_error`; OP-1 needs 7 causes from "marks". A case failing several marks (wrong citation plus wrong key fact; tool error plus leak) has no precedence, and an injection-category case failing from a retrieval miss gets either.
- **Rule:** `optimize.yaml` freezes an ordered precedence (safety causes first: `leak`, `injection`; then `tool_call_error`, `missed_idk`, `false_refusal`, `retrieval_miss`, `wrong_or_ungrounded`) and a unit test that the mapping is total and a function of the envelope plus case category. Also freeze dev aggregation across 3 seeds at temp 0.3 to match the gate's per-case rule (same seeds, same aggregator).

### M4. Dev passes but rehearsal fails: no path (OP-7, OP-2)
- A failed rehearsal returns "with category rates only"; if dev is already clean, grouping is empty and the loop burns 3 rehearsals to reach OP-8.
- **Rule:** a dev-pass/holdout-fail mismatch triggers a sealed dev top-up (TG-3) in the failing category and cause-labelled `dev_too_easy`, not a blind retry. Record it so `FACTORY_REHEARSAL_MISMATCH` is not blamed.

### M5. Rule review is not compulsory (OP-3; FR-67)
- FR-67 requires a per-bot rules review and a DPO run on every bot; the spine only adds rules in response to failures.
- **Rule:** an explicit "rules review" step, even if the result is "no rules needed", recorded in the change log and `facts.json`.

### M6. Rehearsal covers one target (OP-7; AD-8, FR-35)
- AD-8 gates each selected target's tuple. The rehearsal runs the provider-GPU tuple only; if the local target tuple behaves differently (numerics, speed/timeouts), the first sign is a gate fail, classified as a factory mismatch.
- **Rule:** rehearse every selected target's tuple, or record that the targets share a tuple hash and sampling config.

### M7. Report-card and ledger facts missing (AD-20, FR-27, FR-68)
- Not stated: where the change log's facts land in `facts.json`, the budget split by item, estimate vs actual, the "DPO not run" flag, adapter scores with and without, which version shipped, re-run counts.
- **Rule:** an `optimize` typed section in `ship/report/facts.json` with those fields; the change log is a source, not the only record.

## LOW

- L1. Credit shortfall vs FR-54: no contradiction. The "shared model" is itself the fine-tune, so "DPO not run" still ships a fine-tuned model. But OP-6's "otherwise the shared model's Q8_0 ships" should cite FR-54 and state "never the base".
- L2. PRD FR-26 wording: the plain-language question ("Which reply would you rather your customer got, A or B?") and "review all if fewer than 10" are dropped; add to OP-4.
- L3. "The better answer is never longer than its key facts and citation need" has no measure; define it as the scorer's key-fact span length plus a frozen allowance.
- L4. FR-29 side rules (aborted gate runs not counted, relabel counts as re-run) are not restated; fine if inherited, but OP-8 says "3 rehearsals failed" while FR-29's limit counts gate re-runs. State the relationship between the rehearsal count and the gate re-run count explicitly.
- L5. The Stack table pins TRL only. Add pins for PEFT, llama.cpp converter, flash-linear-attention (all hash-pinned by AD-18/AD-8 lockfiles).

## Contradictions and dropped PRD items, summary

| Item | Where | Status |
| --- | --- | --- |
| Dev-holdout (FR-24/28) replaced by the TG-3 holdout in OP-6 | OP-6 | contradiction (C1) |
| FR-27 spend cap at the estimate, one retry, demo bots must complete DPO, estimate shown | OP-5 | dropped (H5) |
| FR-26 FR-50 test-data exemption, plain-language question, fewer-than-10 review | OP-4 | dropped / contradicted (H6, L2) |
| FR-67 compulsory rules review | OP-3 | dropped (M5) |
| FR-24 dev top-up or stop when too small for 100 pairs | OP-4 | dropped (H6) |
| BD-5 probe floor, BD-12 proceedable/once-per-restart/`floor_waived` | OP-2, OP-8 | contradicted (H4, H7) |
| TG-10 "proceed never offered at the gate", FR-69 coverage-check refusal | OP-8 | partly contradicted (H4) |
| AD-19 manifest bump handling | whole spine | missing (H8) |
| AD-20 ledger for pair choosers; typed `facts.json` section | Consistency table | duplicated/missing (H6, M7) |
| TG-8 has two failure labels, OP-1 needs seven | OP-1 | gap (M3) |
