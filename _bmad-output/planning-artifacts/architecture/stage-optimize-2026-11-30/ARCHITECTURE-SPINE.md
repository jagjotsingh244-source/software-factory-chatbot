---
name: 'Stage spine — Optimize (stage 6)'
type: architecture-spine
purpose: build-substrate
altitude: epic
paradigm: 'cheapest-fix-first loop on dev_fit, decisions on dev_holdout, then a DPO tournament, an adapter decision, merge and rehearsal'
scope: 'Stage 6 optimize: dev evaluation and cause grouping, retrieval/prompt/rule fixes, preference pairs, DPO tournament, adapter decision, merge, rehearsal, stop-and-ask'
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-24, FR-25, FR-26, FR-27, FR-28, FR-29, FR-50, FR-54, FR-62, FR-67, FR-68, FR-69, AD-4, AD-5, AD-6, AD-8, AD-9, AD-15, AD-18, AD-19, AD-20, AD-21, AD-24, AD-25, AD-26, BD-5, BD-12, TG-3, TG-8, TG-9, TG-10, TG-11]
sources:
  - ../architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - ../stage-build-2026-11-30/ARCHITECTURE-SPINE.md
  - ../stage-testgen-gate-2026-11-30/ARCHITECTURE-SPINE.md
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
companions: [../explainer-notes.md]
---

# Architecture Spine — Optimize (stage 6)

## Design Paradigm

Optimize runs in a fresh agent session (AD-25). Its brief pins `manifest_rev`. It uses three separate question sets, all written by the exam vault's testgen job (AD-7, TG-3). Only `dev_fit` is ever on the builder's machine; the other two stay in the vault and are scored there through the doorbell key:

| Set | Size | Used for | What the agent sees |
| --- | --- | --- | --- |
| `dev_fit` | ≥ 100 | building pairs, trying fixes | full cases and results |
| `dev_holdout` | ≥ 50 | keeping fixes, choosing the DPO winner, the adapter decision (FR-28) | category rates only |
| `rehearsal` | ≥ 100, at least 15 per category | the final mock exam (OP-7) | category rates, rounded to 5 points |

```mermaid
flowchart TD
  A[evaluate on dev_fit] --> B[group failures by the 7 causes]
  B --> C[1. retrieval settings] --> D[2. prompt slots] --> E[3. per-bot rules]
  E --> F[4. DPO tournament on dev_fit pairs]
  F --> G{adapter earns place on dev_holdout, through the shipped Q8_0 path?}
  G -->|yes| H[merged Q8_0 GGUF]
  G -->|no| H2[shared model Q8_0]
  H --> I[rehearsal on the exam vault's GPU]
  H2 --> I
  I -->|passes every category| J[to the gate]
  I -->|fail, rehearsals < 3| C
  I -->|fail after 3| K[stop and ask: fix, sit anyway, or exit]
```

## Inherited Invariants

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-4, AD-5 | initiative spine | Cause mapping, fix order, pair filters, DPO recipes and caps live in `kit/ladders/optimize.yaml`, frozen per release. |
| AD-6, TG-3 | initiative and gate spines | Only the three sets above; the exam is never seen. |
| AD-8, AD-9 | initiative spine | One merged `Q8_0` GGUF ships. The template, decoding settings, prompt slots and training data format come from `contract/`. |
| AD-15, AD-26, TG-11 | initiative and gate spines | All spend stays inside the model-work cap, and the hosting reserve is never touched. |
| AD-18, AD-19 | initiative spine | DPO runs in the train env on the base model in `base_model_manifest` at the pinned `manifest_rev`. |
| AD-21 | initiative spine | Rules are sandboxed. The overlap scan covers rules and prompt slots. |
| AD-24, AD-25 | initiative spine | All builder choices go through the question window. This stage runs in a fresh session with a runner-templated brief. |
| BD-5, BD-12 | Build spine | Only `settings`-scope retrieval techniques, and each must keep the probe floor or the proceeded baseline. |
| TG-8, TG-10 | gate spine | One scorer everywhere. The gate handles failures after it. |

## Invariants & Rules

### OP-1 — Dev evaluation groups every failure by cause

- **Binds:** FR-24, AD-4
- **Prevents:** fixes aimed at the wrong layer
- **Rule:** every failed `dev_fit` case gets exactly one cause from a deterministic mapping over the TG-8 marks, with a fixed precedence order:
  1. `leak`
  2. `injection`
  3. `tool_call_error`
  4. `retrieval_miss`
  5. `missed_idk`
  6. `false_refusal`
  7. `wrong_or_ungrounded`

  A case counts as failed if any of its 3 seeded runs fails.

### OP-2 — Cheapest fix first, kept only above noise

- **Binds:** FR-25, FR-62, FR-67, AD-5, BD-5, BD-12
- **Prevents:** keeping fixes that only look better by chance; fixes that quietly hurt search, speed or other categories
- **Rule:**
  - **Order of fixes:**
    1. `settings`-scope retrieval techniques, which may change the settings hash only, never the content hash
    2. prompt slots (OP-3)
    3. per-bot rules (OP-3)
    4. the DPO tournament (OP-5)
  - **Keeping a fix:** a fix is kept only if all of these hold:
    - its target cause improves on `dev_fit` by more than the noise margin in `optimize.yaml`
    - no category on `dev_holdout` drops by more than the tolerance
    - the probe floor (or the proceeded baseline) still passes
    - context length and measured latency stay within the `contract/` ranges
  - **Change log:** every kept fix is recorded with its deltas.

### OP-3 — Rules and prompt slots never carry answers

- **Binds:** FR-25, AD-21, AD-9
- **Prevents:** hard-coded answers that fake good scores, hidden in rule strings, canned messages or prompt examples
- **Rule:**
  - **What rules may do:** route (force a tool call or a search filter), block a topic, or force an abstain or a hand-off.
  - **Messages:** any message a rule shows must be a registered `contract/` template ID, such as `HANDOFF_DEFAULT`.
  - **The static check rejects:**
    - string literals longer than the template-key limit
    - any digit or currency token
    - any returned string that reaches the reply
  - **Prompt slots:** these hold instructions only. No fact taken from the snapshot may appear outside the context slot.
  - **Overlap scan:** the gate's overlap scan covers rules and prompt slots. Each rule records the `dev_fit` failures it targets, and the rules review is compulsory (FR-67).

### OP-4 — Preference pairs, and who chooses

- **Binds:** FR-24, FR-26, FR-50
- **Prevents:** pairs that train the wrong lesson or leak held-back questions; a builder unaware that judging pairs themselves helps
- **Rule:**
  - **Where pair prompts come from:** a `dev_fit` case ID, or the `pair_source` list that the vault's testgen job wrote after its near-duplicate check.
  - **Pair kinds:** pairs are built from dev mistakes (the better answer is written from the gold span and verified by TG-8), and include balanced refusal pairs in both directions, tool-use pairs and injection pairs.
  - **What pairs must not contain:**
    - two replies that are near-identical (threshold in `optimize.yaml`)
    - a better answer longer than its key facts and citation need
    - personal data. The PII scan exempts the fingerprinted FR-50 test records.
  - **Top-up:** if fewer than 100 pairs are available (60 in small-site mode, FR-24), the vault tops up `pair_source`. If it can't, the stage stops with a fix-only prompt (FR-24).
  - **The builder chooses through the question window** whether to judge all pairs (Recommended, "usually gives the best quality because you know your customers"), a few, or none.
    - When the agent judges, the builder reviews at least 10 of its choices. If more than 20% are disagreements, the agent redoes the rest.
    - Every pair records who chose it.

### OP-5 — DPO tournament

- **Binds:** FR-27, FR-67, FR-68, AD-15, AD-18, AD-26
- **Prevents:** refusal collapse, verbosity or drift; training the vision tower; budget pruning silently removing compulsory DPO
- **Rule:**
  - **The recipes:** three are trained on the same `dev_fit` pairs in the train env, explicitly in bf16:
    - **A:** `sigmoid` loss with `ld_alpha`
    - **B:** `sigmoid` plus `sft`, with explicit `loss_weights`
    - **C:** a higher `beta`
  - **Training scope:** LoRA targets an explicit text-decoder module pattern: attention, MLP and the Gated DeltaNet `in_proj_qkv`, `in_proj_z` and `out_proj`. It never targets the vision tower or `lm_head`.
  - **Training settings:** 1–2 epochs, `beta` between 0.1 and 0.3, frozen values in `optimize.yaml`. If a run's chosen-answer log-probabilities fall below the configured floor, the run is stopped and discarded.
  - **Choosing the winner:** each candidate is scored on `dev_holdout`. The top 2 are scored through the shipped path: merge, `Q8_0` GGUF, then llama.cpp. The winner is the highest shipped-path score with no category below the pre-DPO baseline beyond tolerance. Results within the noise margin tie, and C wins ties.
  - **Budget:** the prune order is fixed: drop B first, then A. C is always kept, so at least one recipe always runs. Demo bots always run all three.
    - If even C doesn't fit, the stage takes the FR-27 shortfall pause (question window). If no credit is added, it continues with fixes 1–3, flagged "DPO not run".
    - Each job is capped at its approved estimate, with one retry. The estimate is shown before spending.

### OP-6 — The adapter must earn its place

- **Binds:** FR-28, AD-8
- **Prevents:** keeping training that doesn't help; an adapter decision that goes stale
- **Rule:**
  - **The comparison:** both arms are scored on `dev_holdout` through the shipped `Q8_0` path. The adapter is kept only if correct-and-grounded rises by at least 2 points and no FR-31 measure gets worse.
  - **`config_hash`:** the decision is bound to a hash of the settings, prompt slots, rules, snapshot ID and `manifest_rev`. Any later change to them invalidates the decision.
  - **Merge check:** a parity test compares merged versus unmerged outputs before conversion.
  - **What ships:** a kept adapter ships merged. Otherwise the shared model's `Q8_0` ships.
  - **Report card:** both scores.

### OP-7 — Rehearsal before the gate

- **Binds:** FR-29, FR-60, AD-6, TG-9
- **Prevents:** sending an unready bot to the exam; a pass rule small categories can never meet
- **Rule:**
  - **Purpose:** Build checks search. The rehearsal checks answering, declining, resisting tricks and tool use, exactly as the exam will.
  - **How it runs:** on the `rehearsal` set, inside the exam vault on its GPU (AD-7), with the exact tuple the gate will run. Its tuple hash must equal the gate's. It uses the identical scorer, seeds, temperature and timeouts, for every selected target.
  - **Pass condition:** for every gated category, the Wilson 95% lower bound ≥ threshold − δ(n). The δ(n) table is frozen in `optimize.yaml` and calibrated in the lab so that bots passing the rehearsal pass the gate first try at least 90% of the time. It covers small-site sizes too: a smaller rehearsal set gets a wider margin, so the rehearsal stays as trustworthy.
  - **Use limits:** at most 3 rehearsals per rehearsal set. Results are released as category rates rounded to 5 points. A failed rehearsal returns to OP-2.
  - **A fresh rehearsal set after every failed gate run:** the vault writes a new `rehearsal` set with new wording on the same patterns and the same sizes (TG-3). It is near-duplicate-checked against every earlier set and the exam, and it comes with a fresh counter of 3. A bot can therefore always rehearse before each of its gate attempts, and the rehearsal never goes stale from repeated practice.
  - **Counter:** the exam vault keeps, in its own store, a per-set counter of releases that only goes up, so a fresh agent session can't reset it. Only a fresh set, written after a failed gate run, starts a new counter. Manifest bumps never do.

### OP-8 — Stop and ask when the rehearsal can't be passed

- **Binds:** FR-29, FR-69, AD-4, AD-24, BD-12, TG-10
- **Prevents:** a stuck bot with no way forward; "sit anyway" used to bypass safety failures; misleading factory-health numbers
- **Rule:**
  - **When:** the fix loop is spent and 3 rehearsals have failed.
  - **What the builder sees:** a question-window prompt with the top 3 causes and these choices:
    - **fix (Recommended):** a recorded restart. It is refused if the coverage check records no change (FR-69).
    - **sit the exam anyway:** offered only when every top cause is marked `proceedable` (a quality cause, never leak, injection or below-minimum). It is allowed once per restart. It warns the builder that the bot will probably fail, and that the attempt uses up one counted gate try and its credit.
    - **exit.**
  - **Record:** the choice and the waived checks go in the ledger. A later gate failure is classed `PROCEEDED_AFTER_FAILED_REHEARSAL`.

### OP-9 — Base-model bump during optimize

- **Binds:** AD-19
- **Prevents:** mixing an adapter trained on one base with another
- **Rule:**
  - **What a bump discards:** a `manifest_rev` change during optimize discards the adapter, in-flight jobs and rehearsal results. Spend is not refunded.
  - **What carries over:** the holdout-use and credit counters. Optimize restarts from OP-1 at the new revision.

### OP-10 — Lab must prove the training path before release

- **Binds:** AD-18, lab
- **Prevents:** shipping a DPO or merge path that silently fails on Qwen3.5
- **Rule:** before each kit release, the lab runs a smoke test with the pinned versions of TRL, PEFT, flash-linear-attention, causal-conv1d and the llama.cpp converter. It must show:
  - DPO with PEFT on Qwen3.5-4B in bf16 runs
  - merging writes the text-decoder weights
  - `Q8_0` conversion loads with the right tokenizer
  - the parity of merged and unmerged outputs holds

  It also measures seconds per step, VRAM and cost per recipe on the default GPU, which feed the OP-5 estimates.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Ladder file | `kit/ladders/optimize.yaml`: cause mapping, fix order, noise margins and tolerances, pair filters, DPO recipes and settings, prune order, δ(n) table, caps |
| Change log | `optimize/changes.jsonl`: `{fix_id, layer, cause, deltas: {dev_fit, dev_holdout}, kept, config_hash}` |
| Pair record | `{pair_id, prompt_ref, kind, chosen, rejected, chooser: builder\|agent, reviewed}` |
| Report facts | `facts.optimize`: fixes, pairs and choosers, DPO recipes run or pruned, adapter decision, rehearsal results, spend |

## Stack

| Name | Version |
| --- | --- |
| TRL (train env) | 1.19.0 (`DPOConfig`: `loss_type` list with `loss_weights`, `ld_alpha`, `beta`). To re-confirm against the 1.19 tag at the OP-10 smoke test. |

PEFT, flash-linear-attention, causal-conv1d and the llama.cpp converter are pinned at OP-10. Everything else is inherited.

## Deferred

| Item | Why it can wait |
| --- | --- |
| LoRA rank, learning rates, exact `beta` values, noise margins, δ(n) table | `optimize.yaml`, calibrated in the lab |
| Allowed prompt-slot list and template IDs | `contract/`, defined with the runtime core |
| Medium and low reviewer findings not folded in | `reviews/`; story-level |
