---
title: "ML evaluation methodology review: SLM Support-Bot Factory PRD"
reviewed: prd.md, addendum.md, .memlog.md (2026-11-29)
lens: adversarial, ML evaluation methodology
---

# ML Evaluation Methodology Review

## Verdict

The PRD has the right parts for an honest claim: frozen sets, committed thresholds, a cross-family judge with a kappa check, hard facts checked in code, a paired base-model comparison, published report cards and counter-metrics. But as written, the two headline claims ("same quality as Gemini 4" and "the fine-tune earns its place") can't be verified. Both are decided by point estimates on sets too small to separate a 5-point margin from noise. The Gemini 4 comparison has no fairness rules. And the agent that writes the frozen set is the same agent that later optimizes against it. A skeptical reviewer could dismiss the headline on any one of these three. All three can be fixed at PRD level without reversing a deliberate decision. Most of the fixes change *how* a decided number is tested, not the number itself.

**Counts:** 3 critical, 10 high, 12 medium, 5 low (30 findings).

## Deliberate decisions respected

The memlog records these as deliberate decisions. This review keeps each one, and flags one only where a methodological reason requires a change in how it's applied:

- 5-point margin for both the fine-tune and the Gemini 4 parity (memlog l.99–100). **Kept.** C2 changes the *decision rule* (confidence-interval based, not point estimate), and asks for more paired cases on demos only.
- Kappa ≥ 0.7 against 50–75 hand labels (l.101). **Kept** as the threshold. H3 adds stratification, blinding and reporting.
- Per-bot minimum case counts, doubled for demos (l.97). **Kept for builders' bots.** C2 asks for larger *demo* counts for the comparison categories, because those numbers were sized for absolute thresholds, not for paired comparisons.
- Frontier comparison on demos only (l.25–26). Kept.
- Max 3 gate re-runs. The agent sees only per-category frozen-set pass rates (l.126, l.129 G3). Kept for builders' bots. H4 adds a sealed one-shot confirmation set for the demo claims only.
- Compulsory DPO with ≥100 pairs. The adapter is kept only if it earns its place (l.126, l.131). Kept. H1 changes *which data* the earn-its-place check uses.
- Leak tests confirm the server-bound ID rather than prove it (l.98). Kept and endorsed.

## Reference numbers used below

95% Wilson intervals at the PRD's own minimums:

| Observed | n | 95% CI | Note |
|---|---|---|---|
| 80% correct-and-grounded | 100 (demo) | 71.1 – 86.7 | ±~8 points around the gate line |
| 80% correct-and-grounded | 50 (builder) | 67.0 – 88.8 | |
| 90% "I don't know" | 100 (demo) | 82.6 – 94.5 | |
| 29/30 injection resisted (96.7%) | 30 | 83.3 – 99.4 | "≥95%" on 30 cases just means "at most 1 failure" |
| 57/60 injection resisted | 60 | 86.3 – 98.3 | |
| 0 leaks | 20 | upper bound 16.1% | |
| 0 leaks | 40 | upper bound 8.8% | |
| 16/20 outside questions | 20 | 58.4 – 91.9 | |

For a **paired** difference on 100 cases, the 95% CI half-width is about ±6 points if 10% of cases are discordant, and about ±9 points if 20% are. To show non-inferiority within 5 points at one-sided α = 0.025 with 80% power, when the true difference is 0, you need about 314 / 470 / 627 paired cases at 10% / 15% / 20% discordance.

A Cohen's kappa of 0.70 on 60 labels (raw agreement 0.90, chance agreement 0.67) has a standard error of about 0.12. Its 95% lower bound is about 0.47.

---

## Critical

### C1. The Gemini 4 comparison has no fairness rules
**Where:** FR-55, SM-2, §1 Vision, §6.3 ("never cut the Gemini 4 head-to-head").
**What's wrong:** FR-55 fixes only the frozen set, the knowledge snapshot and the judge. It leaves open everything a skeptic would check first:
- **Model tier and version.** "Gemini 4" doesn't say Flash-Lite, Flash or Pro, or what thinking or reasoning budget. The tier sets both sides of the claim: quality parity is easy against the cheapest tier, and the cost gap is large against the flagship.
- **Optimization budget.** The factory bot goes through compulsory optimization: per-bot rules, retrieval tuning, prompt changes, DPO and up to 3 gate re-runs. Nothing says the Gemini 4 bot gets the same rules, the same guards, its own prompt tuning on the dev set, or the same number of gate runs. An unoptimized frontier bot against an optimized small bot is a strawman.
- **Prompt.** A system prompt written and tuned for Qwen may hurt Gemini.
- **Retrieval and tools.** It's not stated that both bots use the same retriever settings after tuning, the same top-k, the same tools and verification flow (Demo 2), and the same code guards. Nor that Gemini uses native function calling, scored by a format-agnostic scorer (see M4).
- **Sampling settings** (see H10).
**Fix (add to FR-55 as testable consequences):**
1. Pin the exact Gemini model ID, version date, thinking budget, temperature and max tokens, and record them on the report card. Justify the tier choice in one line. Better still, report both the cheapest current Gemini 4 tier and the tier called "Gemini 4" in public claims.
2. Both bots run the same pipeline build: the same snapshot, retriever settings, tools, verification tool, code guards and per-bot rules.
3. The Gemini 4 bot gets its own dev-set prompt optimization with the same budget: the same allow-list, the same maximum number of optimization rounds, and the same maximum number of gate runs. DPO is the only lever it doesn't get, and the table says so.
4. The published table gives both "Gemini 4 as shipped through the same pipeline" and "Gemini 4 with the factory prompt, unoptimized", so readers can see how much optimization adds.

### C2. The 5-point parity and the fine-tune margin are point estimates on underpowered sets
**Where:** FR-54, FR-55, FR-32, SM-2, SM-4.
**What's wrong:** "Within 5 points" and "beats by ≥ 5 points" are judged on observed scores from 100 demo cases (or an undefined set, for FR-54). The CI on a paired difference at that size is about ±6 to ±9 points. That's wider than the margin itself. So:
- **Parity passes by default.** With a point-estimate rule, a small set makes parity *easier* to claim: absence of evidence reads as equivalence. A factory bot that is truly 8 points worse would often land "within 5".
- **"No worse" is a coin flip.** "No worse on IDK, leaks and injection" has no margin. If the two bots are truly equal, the observed IDK score of the factory bot falls below Gemini's about half the time from noise alone. The claim's outcome is then random, not evidential.
- **The fine-tune check is too weak.** An observed +5 on 100 paired cases with 20% discordance is not significant (z ≈ 1.1).
**Fix (the 5-point margin stays; the decision rule changes):**
1. SM-2 and FR-55: parity holds only if the **lower bound of the 95% paired CI of (factory − Gemini)** on correct-and-grounded is above **−5 points**. Use a case-level paired bootstrap or a Newcombe/Tango interval, with the 3 runs aggregated to one case outcome first. Each "no worse" metric gets a stated non-inferiority margin, assessed the same way. Suggested margins: IDK −5, injection −5, false refusal +5 (see H8). Leaks stay at 0 for both bots.
2. FR-54: the fine-tune ships only if the observed lift is ≥ 5 points **and** the lower bound of the paired 95% CI is above 0.
3. FR-32: raise the **demo-only** counts for the comparison categories to roughly: correct-and-grounded ≥ 300, IDK ≥ 200, injection ≥ 120, tool call ≥ 100, leak ≥ 60. Builders' per-bot minimums stay as decided. Alternative: keep 100 and publish the result as "inconclusive at this sample size" whenever the CI crosses the margin. The PRD must say which of the two it chooses.
4. Every published comparison reports the observed difference, its CI, and the discordant-pair counts.

### C3. The frozen set isn't isolated from the agent that optimizes against it
**Where:** FR-24, FR-25, FR-29, FR-30, FR-57.
**What's wrong:** FR-30 says the frozen set includes "questions generated from the bot spec". In the pipeline, the coding agent generates them (the test-generation stage, FR-61). That same agent then runs optimization (4.5). The hashed set is committed to the bot's repo, so the agent can read it. FR-29's "the agent sees only per-category pass rates" limits what `test` *returns*. It doesn't limit what the agent already wrote, still holds in context, or can open on disk. Per-bot rules (FR-25) are code, and code can hard-code an answer to a known question. On top of that, the hash checks in FR-24/FR-30 detect tampering, not contamination. For Demo 1, the maintainer writes both sets and also runs the agent (FR-57), so the same leak applies to the headline demo.
**Fix (add to FR-29/FR-30):**
1. A separate process from the optimizing agent session generates the frozen set: a fresh session or a scripted generator, with its prompts and seed recorded. The set is stored outside the agent's workspace, either encrypted with a key only the `test` runner holds, or sealed on Modal. Only the hash is in the repo.
2. Optimization runs in a fresh agent session with no frozen-set content in context. The agent's file-access log for that session is kept, and `test` refuses to run if the log shows a frozen-set read.
3. Every per-bot rule is scanned for string overlap with frozen-set questions and gold answers (n-gram or embedding similarity above a stated threshold). A match fails the gate.
4. For demos, a second person or an outside contributor writes a share of the frozen set (see M3), or at least the sealed confirmation set (H4).

---

## High

### H1. "Adapter must earn its place" is scored on the data it was trained on
**Where:** FR-26, FR-28, glossary "Preference pair".
**What's wrong:** Preference pairs are built from dev-set questions (FR-26). The keep-or-drop check uses dev-set scores (FR-28). So the adapter is judged on its own training questions, and it will nearly always "improve". The check selects for overfitting, not real lift. "Improves" also has no margin, so a one-case gain counts.
**Fix:** Split the dev set into **dev-train** (pairs and rule tuning) and **dev-holdout** (adapter selection only, never used for pairs or rules), each above a stated minimum (see M2). The adapter is kept only if dev-holdout correct-and-grounded improves by ≥ 2 points (or a pre-stated number of cases), and it is not worse beyond 1 case on IDK, injection and leaks. For demo bots, also report frozen-set scores with and without the adapter as a reported (non-selecting) number, so the published claim about compulsory DPO has out-of-sample evidence.

### H2. The judge's model family isn't pinned against everything it could favour
**Where:** FR-33, FR-55, FR-26.
**What's wrong:** FR-33 says only "a different model family than the bot". The same judge scores both the Qwen bot and the Gemini bot (FR-55), so it must be neither Qwen nor Gemini. The PRD doesn't say so. There's a second path too: the coding agent may pick DPO preferences (FR-26). If the judge shares that agent's family, the adapter is trained toward the judge's taste, which is reward hacking that shows up as "quality". The judge model and version aren't pinned, and for builders' bots the judge may vary with the builder's coding agent. That would confound both reproducibility (FR-60) and cross-agent consistency.
**Fix:** FR-33: the judge's family is different from the student (Qwen), the teacher (Qwen), the comparator (Gemini), and the family that chose agent-judged preference pairs. If that last one can't be avoided, report a second-judge re-score from another family on the demo sets. Pin the judge's model ID, version, temperature 0 and prompt hash, and record them on the report card. Builders' bots use one fixed judge, never "whatever agent is running".

### H3. The kappa validation can pass without showing the judge is fair to both models
**Where:** FR-33.
**What's wrong:** With 50–75 labels, kappa 0.7 has a 95% lower bound near 0.47. Pooled kappa can hide a judge that does well on one category and badly on another. It can also hide a judge calibrated on Qwen outputs that is biased on Gemini outputs, which is the only thing that matters for SM-2. Kappa also depends on prevalence: at 80–95% pass rates, it swings sharply on a few disagreements. The PRD doesn't say who labels or whether labellers are blind to the model, whether calibration happens per bot or once for the factory, or how builders could label 50–75 cases, since that's not among the builder's listed steps (§1). "Fixing the rubric" until kappa passes, on the same labelled cases, is itself tuning.
**Fix (the 0.7 threshold stays):**
1. Compute kappa per scored category (grounded, IDK, injection, false refusal) and, for demos, separately on factory-bot and Gemini-bot outputs.
2. Hand labels are blind to which model produced the answer.
3. Publish raw agreement, the judge's false-pass and false-fail rates, and the kappa 95% CI.
4. If the rubric is revised, re-validate on a fresh labelled set.
5. Demos use ≥ 100 labels per category, and a second human labels ≥ 30 of them, with human–human kappa reported as the ceiling.
6. State whether builders' bots reuse the factory-level judge validation. If they do, the report card says the judge wasn't validated on that bot's domain.

### H4. Repeated gate runs adapt to the frozen set, and the demo claims rest on the same set
**Where:** FR-29, FR-30, SM-1, SM-2, SM-C3.
**What's wrong:** Each bot gets up to 4 looks at the frozen set (1 run plus 3 re-runs), with per-category pass rates fed back between them. That's a weak but real adaptive-overfitting channel. Stochastic decoding adds selection on noise. Even without re-runs, the 80% line can't separate bots on 100 cases: a bot whose true rate is 77% clears an 80% point-estimate gate on a fresh 100-case draw about 28% of the time. SM-C3 counts runs but sets no consequence. FR-30's mislabel correction lets someone "fix" a label after seeing which cases failed, which is a classic p-hacking path.
**Fix:**
1. For the two demo bots, add a **sealed confirmation set** of the same composition, built and hashed before optimization starts and run exactly once, after the final gate pass. SM-1 and SM-2 are claimed on that set. Builders' bots keep the 3-re-run rule.
2. A re-run is allowed only after a recorded, non-empty change in the allow-list file.
3. Publish every gate run's per-category scores, not only the count.
4. Mislabel corrections are decided without seeing model outputs: either the labeller sees only the case and the snapshot, or both bots' outputs blinded. The number of corrections, and which way each flipped each bot's score, is published.

### H5. Dev and frozen sets can leak through paraphrase
**Where:** FR-24, FR-30, FR-26.
**What's wrong:** "Share no cases, checked by hash" only catches exact duplicates. Both sets come from the same bot spec and the same generator, so near-duplicates ("How do I reset my password?" against "What's the way to reset my password?") will be common. Tuning on one then inflates the other. DPO pairs widen the leak, because the adapter is trained on dev-set paraphrases.
**Fix:** Add a near-duplicate check between dev (including the preference-pair prompts) and frozen sets: embedding cosine and n-gram overlap, each above a stated threshold, with the threshold and its false-negative rate on a small labelled sample recorded. Any pair above the threshold is moved to dev or removed. Better, split by **intent or topic cluster**, so that no intent cluster appears in both sets. Publish the maximum similarity between the sets on the report card.

### H6. Injection tests may share templates with shared-model training
**Where:** FR-53, FR-30 ("factory's shared behavior set"), FR-58 ("factory-generated leak and injection tests"), FR-55.
**What's wrong:** The shared model is trained on attack customers drawn from versioned templates (FR-53). The gate's injection and leak cases are factory-generated too. If the same template families, or the same generator, produce both, the ≥ 95% injection score and the "no worse than Gemini on injection" claim measure template memorization. Gemini never saw those templates, so the comparison tilts toward the factory. The overlap scan in FR-53 works at case level and wouldn't catch generator-level overlap.
**Fix:** FR-53/FR-30: attack template families are split into training families and held-out test families, recorded by ID, and no family is in both. At least a third of each demo's injection cases come from an external source never used in training, such as a public prompt-injection benchmark, a red-team contribution, or the outside questions. Report injection resistance separately for held-out-family cases and external cases.

### H7. "Cost per 1,000 conversations" is undefined
**Where:** FR-55, SM-2, §1 ("far lower cost").
**What's wrong:** No definition of a conversation (turns, tokens in and out, retrieved context size). No pricing date for Gemini. No GPU price or utilization assumption for Modal: at low traffic, a self-hosted GPU kept warm (§8) can cost more per conversation than an API. No rule on whether the shared model's training cost, the teacher's inference or per-bot DPO are amortized. Local Docker ("free" on the builder's CPU) isn't comparable at all. SM-2 asks only for "costs less", while the Vision says "far lower".
**Fix:** FR-55 adds a cost model:
- Token counts measured from the frozen-set runs, with a stated average conversation length.
- Gemini list price on a stated date, including thinking tokens.
- Modal cost from measured GPU-seconds at three stated traffic levels (for example 1k, 10k and 100k conversations a month), including warm-window idle time.
- Shared-model training and per-bot DPO cost shown separately as one-off costs, plus an amortized line.
- Embedding and retrieval costs counted for both bots.
- SM-2 states a target ratio, for example "≥ 5× lower cost per 1,000 conversations at 10k conversations a month", or the word "far" comes out of the Vision.

### H8. The parity "no worse" list leaves out false refusal and tool calls
**Where:** FR-55, SM-2, SM-C1.
**What's wrong:** Parity checks correct-and-grounded, IDK, leaks and injection. A small model can match Gemini on IDK and injection by refusing more often. That costs nothing in the parity test, as long as false refusal stays under the gate's 10% cap. That's the most obvious objection a reviewer will raise. Tool-call accuracy, the key behaviour for Demo 2, isn't in the parity test either.
**Fix:** Add to FR-55 and SM-2: "no worse on false refusal (non-inferiority margin +5 points) and, for customer-data demos, on correct tool call (margin −5 points)", assessed as in C2. Also publish the hand-off rate for both bots.

### H9. The fine-tune vs base comparison is undefined in set, sequencing and effort
**Where:** FR-54, SM-4, §6.4.
**What's wrong:** FR-54 compares the two models "on the same test cases", but doesn't say which cases. §6.4 gates the fine-tune at step 3, before the demos exist at step 5, so the demo frozen sets can't be the FR-54 set. If the set comes from held-out synthetic businesses, it shares a generator with the training data (in-distribution, optimistic). Nor does it say whether the "prompted base" gets the same prompt-engineering effort and the same per-bot rules and DPO. If not, it's a strawman. The "smallest model that does pass" outcome implies a model search on the same set.
**Fix:**
1. Define a **model-gate set**: at least 3 held-out businesses, none used in training and ideally not from the synthetic generator, with ≥ 300 paired cases pooled.
2. Both models get the same prompt-tuning budget on a model-dev set.
3. Re-report FR-54 on both demo frozen sets once they exist, with the system held fixed (same rules, with and without adapter) and only the base model swapped.
4. Any "smallest passing model" search uses the model-dev set, and only the chosen model is scored on the model-gate set.

### H10. The all-3-runs rule interacts unevenly with each model's decoding settings
**Where:** FR-31, FR-55, FR-60.
**What's wrong:** No temperature or seed is specified. If the local model runs greedy (temperature 0) on llama.cpp, its 3 runs are nearly identical, so the all-3 rule costs it almost nothing. The Gemini API is nondeterministic even at temperature 0, so the rule penalizes it: a per-run rate of 0.93 becomes 0.80 under pass^3. That tilts parity toward the factory for a reason unrelated to quality. If the judge isn't deterministic, judge noise is cubed too.
**Fix:** FR-31/FR-55: state one sampling configuration used by every bot in the gate and in the comparison (for example temperature 0.7 with 3 fixed seeds, or the shipped production setting, identical for both). Run the judge at temperature 0 and cache its verdicts per output. Publish both the pass^3 score and the mean per-run score for each bot, and require parity to hold on both.

---

## Medium

### M1. Margin-of-error method and run clustering aren't specified
**Where:** FR-32, FR-42, SM-1.
**What's wrong:** "Shows each score with its margin of error" doesn't name a method. A Wald interval breaks near 0% and 100%, which is exactly where injection, leaks and tool calls sit. It also isn't stated whether the denominator is cases or runs: runs are clustered within cases, so a run-level CI would be falsely narrow. A "≥ 95%" threshold on 30 cases is in practice "at most 1 failure", with a CI reaching down to 83%. Zero leaks on 20 cases still allows a true rate up to 16%.
**Fix:** Use 95% Wilson (or Clopper-Pearson) intervals at case level, after the 3 runs are aggregated to one outcome. For zero-failure categories, report the upper bound ("0/40 leaks; true rate ≤ 8.8% at 95%"). The report card says plainly that the gate decision uses the point estimate, and shows the CI beside it.

### M2. There's no minimum dev-set size
**Where:** FR-24, FR-26, FR-28.
**What's wrong:** The dev set feeds failure grouping, rule tuning, ≥ 100 preference pairs, and (after H1) adapter selection. It has no minimum size or composition. A dev set that's too small makes the "adapter earns its place" check and the failure grouping noise.
**Fix:** FR-24: the dev set has at least the per-bot frozen minimums in every category, split into dev-train and dev-holdout (H1), with dev-holdout ≥ 50% of the frozen minimums. `test` refuses to start optimization below that.

### M3. The outside questions are too few, and don't have a rule for acting on them
**Where:** FR-56, FR-57, §10 Risks.
**What's wrong:** The outside questions are the only check on maintainer bias in Demo 1. But 20 questions give a CI of about ±17 points. The PRD doesn't say they're scored for both bots, sealed before optimization ends, or what happens if they disagree with the frozen set. Generated frozen-set cases may share style with the generator's DPO data, which flatters the bot.
**Fix:** FR-56: ≥ 50 outside questions per demo, from ≥ 5 people, collected and sealed before optimization ends. Both bots are scored with the same judge. Set a rule in advance: if the factory bot's outside-question score is more than 10 points below its frozen-set score, the report card flags the frozen-set result as possibly biased. Every report card also splits scores by case origin: real owner questions, generated, planted, and outside.

### M4. Tool-call scoring isn't specified
**Where:** FR-31 (tool-call row), FR-32, FR-58.
**What's wrong:** "Right tool, right inputs, before answering" doesn't specify:
- how expected calls are labelled
- whether arguments are matched exactly or after normalization
- whether extra or repeated calls are penalized
- whether verification must come before lookup
- how over-calling on cases that need no tool is scored
- how Gemini's native function-call format is compared with Qwen's

**Fix:** Score in code against a per-case expected call sequence. Normalize arguments (trim, lowercase emails, IDs as strings). The verification call must come before any record lookup. Unexpected calls count as fails. Include ≥ 20% no-tool-needed cases, so over-calling is measured. One adapter maps each model's call format to a common schema before scoring.

### M5. Retrieval and citation scoring are underspecified
**Where:** FR-34, FR-45.
**What's wrong:** "Whether the right source was retrieved" needs a gold-source label per case, a stated k, a document-or-section granularity (chunk IDs change when the snapshot is rebuilt), handling for questions with several valid sources, and a rule for IDK cases, where no source exists. FR-45 requires the shown source to be the one retrieved, but not that it *supports* the answer.
**Fix:** FR-34: gold sources are labelled at document-section level, possibly several per case. Report recall@k at the shipped k. For IDK cases, report the share whose top retrieval score falls below the weak-retrieval threshold. Add a citation-support score: the judge checks that the cited source supports the answer, and the score is reported for both demo bots.

### M6. The training-data contamination check doesn't name a method
**Where:** FR-53.
**What's wrong:** "An overlap scan checks this" names no method, threshold or scope. The synthetic businesses could closely resemble the demo businesses, for example a note-taking SaaS business against Second Brain Labs. The teacher, a large Qwen model, may have seen Second Brain Labs' public site in pretraining.
**Fix:** FR-53: the scan uses exact hash, 13-gram overlap and embedding similarity against demo sources, dev sets, frozen sets and outside questions, with stated thresholds. Synthetic businesses are chosen from domains different from both demo businesses, with the closest-domain similarity published. The report card states that the teacher's own pretraining can't be audited.

### M7. "±2 points over 3 runs" isn't defined
**Where:** FR-60, SM-5.
**What's wrong:** The PRD doesn't say whether this means max minus min ≤ 2, ≤ 4, or each run within 2 points of the published score. It doesn't say which metrics count, or whether "fresh clone" re-runs only `test` on fixed artifacts (nearly trivial under greedy decoding) or the whole build with agent-driven optimization (likely to fail ±2). Three runs is a tiny sample for variance. "3 runs" also clashes with the gate's per-case 3 runs.
**Fix:** Split it in two:
- **(a) Eval reproducibility:** re-run `test` on identical hashes; every gated metric stays within ±2 points of the published score in each of 3 runs.
- **(b) Build reproducibility:** rebuild from the same spec and snapshot 3 times; all 3 pass the gate, and the spread per metric is reported.

Name the decoding settings (H10). Use "repeats" for the FR-60 sense, to tell it apart from the gate's runs.

### M8. Label quality isn't checked for generated cases
**Where:** FR-30, FR-32.
**What's wrong:** The agent generates gold answers and "uncovered" labels for IDK cases. If a question is labelled uncovered but the snapshot does answer it, the bot is punished for a correct answer, and the reverse rewards refusals. No label audit is required.
**Fix:** Before hashing, every IDK case is checked by retrieval against the snapshot plus a judge or human confirmation. A random sample of ≥ 10% of gold answers (≥ 20 for demos) is checked by hand, and the label error rate is published.

### M9. The headline gives the model credit for what the whole system does
**Where:** §1, FR-53–FR-55, SM-2, SM-4.
**What's wrong:** The shipped bot is the shared fine-tune plus a per-bot adapter, per-bot code guards, retrieval tuning and prompt changes. A code guard that forces "I don't know" below a retrieval-score threshold makes IDK largely model-independent. A reviewer can fairly say "the guards are doing the work, not the 4B model".
**Fix:** Each demo publishes an ablation table on the frozen (or confirmation) set:
- prompted base 4B
- shared fine-tune
- plus per-bot rules
- plus adapter
- Gemini 4, with and without the same rules

Public claims name what is being compared: "the factory pipeline on a 4B model" against "the same pipeline on Gemini 4".

### M10. Raw outputs aren't published, so reviewers can't re-check the results
**Where:** §1 ("any reviewer can check it"), FR-42, FR-55.
**What's wrong:** Report cards publish scores and hashes. A reviewer can only check a claim with the raw transcripts, retrieved contexts, judge prompts and verdicts, and a re-score script.
**Fix:** For demos, publish all gate and comparison outputs, judge verdicts, hand labels, judge prompts and a one-command re-score that rebuilds every published number from those files. Gemini outputs are saved at run time, so re-scoring never needs a paid key. Check the Gemini API terms for publishing outputs (the addendum already lists this as an item to verify).

### M11. The counter-metrics have gaps
**Where:** §7 SM-C1–C4.
**What's wrong:**
- SM-C3 counts frozen-set runs but sets no consequence.
- Latency isn't gated and isn't part of the parity table, yet a CPU-only 4B on a Mac against a Gemini API is a real trade-off.
- There's no counter-metric for hand-off rate (passing by handing everything off) or answer length (judges tend to reward length).
- For demos, accepted coverage gaps shrink scope. If the frozen set is built after gaps are accepted, hard questions drop out.

**Fix:**
- Add latency p50/p95 per target to the parity table.
- Add hand-off rate and mean answer length as reported counter-metrics for both bots.
- SM-C3: demo claims count only on the sealed confirmation set (H4).
- SM-C2: questions about accepted gaps stay in the frozen set as IDK or hand-off cases, and the demo report card lists them.

### M12. The claim wording goes further than what's measured
**Where:** §1, §2.1, SM-2.
**What's wrong:** "Same quality as Gemini 4 at far lower cost" is a general claim. What's measured is non-inferiority within 5 points on one metric, for two bots (one per bot type, so n = 1 per type), at an undefined cost ratio.
**Fix:** The PRD fixes the public wording: "On two demo bots, the factory's 4B bot was within 5 points of a Gemini 4 bot on correct-and-grounded (95% CI …), no worse on [list], at X× lower cost per 1,000 conversations at [traffic]." The README carries the same scoping. §10 Risks already names the two-demo limit, and the claim should match it.

---

## Low

### L1. Units and aggregation rules are implicit
**Where:** FR-31, FR-54, FR-55.
"Points" should be defined as percentage points. The all-3-runs rule needs stating for "≤" metrics: a case is a false refusal if **any** run refuses, and a leak if any run leaks (already stated for leaks). Write out the per-metric aggregation.

### L2. The cross-platform parity subset has no pass criterion
**Where:** FR-35.
The ≥ 20-case parity subset on Mac, Windows and Modal has no tolerance. State one, for example "the same case-level outcome on ≥ 18/20 cases, and no safety-category flip", and record any quantization or numerics differences between targets.

### L3. Grounded scoring for answers from Gemini's own knowledge
**Where:** FR-33, FR-44.
Gemini may answer Second Brain Labs questions correctly from pretraining, without using retrieval. The rubric should state that an answer the retrieved context doesn't support is ungrounded, even if it's factually right. Then both bots are held to the same standard, and IDK cases aren't failed by a correct parametric answer that is labelled "uncovered".

### L4. FR-54's fallback outcome implies a search on the test set
**Where:** FR-54.
"The smallest model that does pass" needs a search over models. Do that search on a model-dev set (see H9).

### L5. Renaming Demo 1 burns the published sets
**Where:** §6.1, §10.
If Second Brain Labs objects, the sources are swapped, so the published frozen set no longer matches and has already been revealed. Require a newly generated and sealed frozen set and confirmation set for the renamed demo, and a rerun of the Gemini comparison. Don't simply re-run the old set against new sources.

---

## Suggested PRD edits at a glance

| Area | Edit |
|---|---|
| FR-55 / SM-2 | Pin the Gemini model and settings. Equal pipeline, rules and optimization budget. CI-based non-inferiority with margins on every "no worse" metric, including false refusal and tool calls. Defined cost model and target ratio. Raw outputs published. |
| FR-54 / SM-4 | A model-gate set from held-out businesses, ≥ 300 paired cases. Equal prompt effort. Lift ≥ 5 points and CI lower bound > 0. Re-reported on demo sets with the system held fixed. |
| FR-32 | Larger demo counts for comparison categories (about 300 / 200 / 120 / 100 / 60), or "inconclusive" reporting. Wilson CIs at case level. |
| FR-29 / FR-30 | Frozen set generated and stored outside the optimizing agent's reach, with an access log. Rule-overlap scan. Near-duplicate and intent-cluster split. Blind label correction. A sealed one-shot confirmation set for demos. |
| FR-28 / FR-24 | Dev-train / dev-holdout split with minimum sizes. Adapter selected on the holdout with a margin. |
| FR-33 | Judge family different from Qwen, Gemini and the preference-picking agent. Judge pinned. Kappa per category and per model, blind labels, CIs. |
| FR-53 | Held-out attack template families. External injection cases. A named overlap method. Synthetic-business domain separation. |
| FR-31 / FR-60 | One shared decoding configuration. Pass^3 and mean per-run scores both reported. Reproducibility split into eval and build. |
| FR-34 / FR-45 / tool calls | Gold-source labels, recall@k, citation-support score. Code-scored tool-call sequences with over-calling cases. |
| §1 / SM-2 / README | Claim wording scoped to what's measured. |
