# Citation check: resource.md vs digests

Checked 2026-11-29. Report: `../resource.md`. Evidence: the 16 digest files in this folder, and nothing else (no web).
Scope: every sentence that has a number and a [n] marker, plus every sentence in "Executive summary" and "Recommendations". Sources were matched by URL or title in the Source appendix.

## Counts

| Group | Checked | OK | OVERREACH | MISMATCH | NO-EVIDENCE |
|---|---|---|---|---|---|
| Executive summary (all sentences) | 34 | 30 | 4 | 0 | 0 |
| Recommendations (all sentences) | 20 | 15 | 4 | 0 | 1 |
| Stage 1–7, cross-stage, learning order (numeric + [n]) | 86 | 77 | 4 | 4 | 1 |
| Source appendix rows (dates and numbers) | 121 | 121 | 0 | 0 | 0 |
| Staleness map dates (checked by arithmetic against the source dates) | 16 | 16 | 0 | 0 | 0 |
| **Total** | **277** | **259** | **12** | **4** | **2** |

The "Stage 4" OVERREACH count covers two sentences, the "Consequence" line and the checklist line.

## Non-OK items

### OVERREACH

**O1. Executive summary: "About 200 cases can only detect drops of roughly 7–13 points [70]."**
- Issue: the sentence states a general rule but leaves out the conditions behind both numbers. 7.5 needs 10 resamples per question (K=10), and 13.2 is for one run each. Both assume correlation 0.5 and σ²=1/6.
- Digest (evaluation-r2-1): "MDE example: n=198, correlation 0.5, σ²=1/6 gives MDE ≈ 13.2% at K=1 and ≈ 7.5% at K=10". It also gives this caveat: "the worked examples assume uniform score distributions… recompute with your own ω² and σ²."

**O2. Executive summary: "So each bot's release gate needs must-pass cases, not just an average score."** (The sentence reads as a consequence of [70].)
- Issue: it presents the digest writer's own inference as a finding from the source.
- Digest (evaluation-r2-1, Leads): "That framing is my inference from the paper, not a sourced recommendation."

**O3. Stage 4, "Statistics for small test sets" [70]: "Consequence: a per-bot gate … needs must-pass critical cases (zero tolerance)". Also the checklist line "Split the gate into must-pass cases … [70]".**
- Issue: same as O2. [70] is cited for a design rule that the paper does not make.

**O4. Executive summary: "Refusal-style examples in public tool-calling data cut a Qwen3-4B's tool accuracy from 88.0 to 31.4 [60]."**
- Issue (minor): the "single unreplicated preprint" caveat is missing here, though R3 does carry it. "Tool accuracy" is also broader than the metric that was measured.
- Digest (tools-r2-1): "dropped BFCL non-live accuracy 88.0→31.4". It is rated "medium", described as "a recent single-group preprint, not replicated, and the numbers come from the abstract only."

**O5. Executive summary: "An independent benchmark scored Prompt Guard 2 well below Meta's own figure: 78.8% against 97.5% [118]."**
- Issue: the two numbers measure different things. 97.5% is recall at 1% false-positive rate on Meta's card. 78.76% is a PINT benchmark score. The verifier rated this claim "unverified", not "disputed" or contradicted.
- Digest (verify-eval-safety-ft #6): status "unverified (model-card figure not reproduced)". Also: "on PINT, Prompt Guard 2 86M scores 78.76%". The 97.5% comes from safety-r1-1 [80], rated "medium (vendor self-report)".

**O6. Stage 5: "Disputed by independent testing. On Check Point's PINT benchmark it scored 78.8%… [118]."**
- Issue: same as O5. The verifier's label was "unverified", and the report upgrades it to "disputed".

**O7. Recommendation R6: "Filter accuracy is disputed: Meta reports 97.5% [80], and an independent benchmark measured 78.8% [118]."**
- Issue: same as O5. Two different metrics are set side by side as if they were one, and the claim is labelled "disputed".

**O8. Stage 6: "One study including Qwen2.5 found average drops of 0.2% (FP8), 1.8% (AWQ 4-bit) and 6.9% (bitsandbytes NF4) [101]."**
- Issue: the sentence drops the long-context setting and the confidence level (preprint, read from a snippet only).
- Digest (serving-r1-1): "On Llama-3.1 and Qwen-2.5 (long context), average accuracy drops…" It is rated "medium; preprint, snippet-level".

**O9. Recommendation R2: "High confidence: primary-source statistics [70] plus consistent practitioner guidance [65][67]."**
- Issue: the must-pass part of R2 is an inference (see O2). [65] and [67] support binary judges, not must-pass gates. So "high" holds for the paired comparison and the MDE, but not for the whole recommendation.

**O10. Recommendation R3: "four independent sources … The tool-data result is a single unreplicated preprint [20][41][42][60]."**
- Issue (minor): the wording suggests that only [60] is weak. [41] and [42] are preprints too, and [42] was seen through a snippet only.
- Digest (rag-r1-1): [41] is a "preprint". [42] is "medium; preprint, seen through a search snippet only".

**O11. Recommendation R5: "the agent-pattern guidance is solid [47][63]."**
- Issue (minor): [63] is vendor documentation about escalation, seen through snippets only, not agent-pattern guidance.
- Digest (tools-r2-1): "medium, seen via snippets. Vendor bias… gives no independent evidence."

### MISMATCH

**M1. Stage 1 table: "DeepLearning.AI Post-training of LLMs [3] … About 1.5 h primer."**
- Digest (finetuning-r2-1): "about 1h16m–1h26m (sources differ)". 1.5 h rounds this up. "About 1.3–1.4 h" would match.

**M2. Stage 3: "Cart tools were deprecated, with support until 2026-08-31 [62]."**
- Issue: the date comes from a different changelog entry, which was seen in search results only. [62] is the 2026-04-22 catalog changelog page.
- Digest (verify-rag-tools #7): "A separate changelog entry (2026-06-24, seen in search results) deprecates get_cart/update_cart in favour of UCP Cart MCP, supported until 2026-08-31."

**M3. Stage 4: "Practitioners spend 60–80% of their time on this [65]."** ("This" refers to error analysis.)
- Issue: the digest says this about the authors themselves, not practitioners in general, and the share covers error analysis and evaluation together.
- Digest (evaluation-r1-1): "the authors spend 60-80% of development time on error analysis and evaluation".

**M4. Cross-stage insight 7: "Several things moved this year: … vLLM's structured-output fields [53][54], … torchtune's maintenance [11]…"**
- Issue: neither change happened in 2026, the report's year.
- Digest (verify-rag-tools #10): the `guided_*` removal was in vLLM v0.12.0, released 3 Dec (the TRL issue is dated 2025-12).
- Digest (finetuning-r2-1): torchtune "development wound down in 2025."

### NO-EVIDENCE

**N1. Suggested learning order, step 1: "The big picture (1–2 weeks). Chip Huyen's AI Engineering [5], skimming chapters 1–4 and 7."**
- Issue: no digest gives a time estimate. The digests cover only chapters 3, 4 and 7 (evaluation-r2-1, finetuning-r2-1), so nothing supports chapters 1–2.

**N2. Recommendation R1: "the fallbacks are Qwen3-4B-Instruct-2507, which is a plain transformer and non-thinking [110]."**
- Issue: the digests support "non-thinking" (conversation-r2-1, verify #10) but never describe the model's architecture as a plain transformer. No digest says multi-LoRA works on this model either.

## Other attribution notes (no number in the sentence, so outside the strict scope)

- **Stage 1:** "One community reproduction found that lower ranks prefer lower learning rates… [119]". The digest (verify #1) attributes this to github.com/mlsquare/lora-without-regret, "seen in search results only", not to [119], the HF TRL docs page.
- **Stage 5:** "Other papers, seen through search only, report weak detection of indirect injection [118]". These are arXiv 2510.01529, 2610.03448 and 2604.12284 (verify #6), not [118], the PINT repo. They have no row of their own in the appendix.
