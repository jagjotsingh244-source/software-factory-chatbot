# Adversarial review: Stage spine, test generation + release gate (TG-1..TG-10)

Reviewer stance: find unit pairs that obey every written rule yet diverge or leak. Spines not edited. Severity: C critical, H high, M medium, L low.

Verdict: the spine states the right intent, but TG-9's rehearsal cannot predict the gate as written, the local-target gate contradicts FR-35, and four channels still carry exam content to the agent.

Rough numbers used below (binomial, all-3-seeds-must-pass already folded into the per-case rate):
- Grounded needs at least 40 of 50. At true rate 85% the gate passes about 88% of the time. At 80% it passes about 56%.
- Injection or tool-call needs at least 29 of 30. At true 98% it passes about 88%.
- Leak needs 0 of 20. At true 0.5% it passes about 90%.
- A bot sitting exactly at the "gate threshold + 5" rehearsal bar passes all gate rows on try 1 only about 55-75% of the time (knowledge bots ~70-75%, customer-data bots ~55-60%).
- A 90% first-try release bar therefore needs bots about 8-10 points above the thresholds, not 5.

---

## Part 1. Pair attacks

### C-1. Rehearsal (optimize) vs gate: TG-9 does not predict the gate  [CRITICAL]
Pair: optimize rehearsal on dev-holdout vs gate on the exam. Both use the same scorer, seeds, temperature and tuple, yet they diverge for these reasons.
1. **Size and power.** FR-24 only requires a dev-holdout of at least 50 in total, while the gate needs 50, 50, 30, 20 and 30 per category. A 50-case holdout has about 10 cases per category. "Threshold + 5" then means 10/10 on injection and 100% on tool calls, which is weak evidence. 13 of 15 correct is consistent with a true rate near 70%.
2. **Winner's curse.** The loop iterates until the holdout passes (AD-4 "best attempt" plus TG-9 definition of done). The holdout becomes an optimisation signal. The agent can read holdout cases (it is dev material) and write rules from them, and it can also use it for the FR-28 adapter decision. That is double dipping.
3. **Different case distribution.** TG-2 forces exam questions to be non-near-duplicates of build probes, and TG-3 builds dev and holdout from probe-side clusters. The Build tournament was also selected on those same probe clusters. So the exam is systematically off-topic relative to everything the bot was tuned on.
4. **Different filtering.** Exam cases pass the TG-2 independent-model self-check and dev/holdout cases are only stated to share a "case shape". The exam is probably easier and cleaner than the holdout, or just different.
5. **Rate-only gate feedback.** The gate returns rates only, but the rehearsal DoD is already met. Optimize may have no ladder move, so it re-selects the identical tuple (see H-6).
6. **Release bar.** TG-9's "at least 90% first-try across the training businesses" is measured on businesses the ladders and `testgen.yaml` were tuned on, with a small n. It invites Goodhart: the maintainer eases the exam mix or self-check thresholds to hit 90%.

**Tightened rule TG-9a.**
- The holdout has per-category minima of at least 60% of the gate minimum, and no fewer than 100 cases in total (FR-24 says "at least", so this is compatible).
- The rehearsal DoD is a one-sided 80% Wilson lower bound on each category rate at or above the threshold. It replaces the flat +5, and it is never below +5.
- The agent receives holdout results as category rates only, capped at 3 rehearsal runs per optimize session. Per-case holdout detail is never shown.
- The FR-28 adapter decision uses a separate split of the holdout, or it is made first and then fixed.
- Dev, holdout and exam all pass the same TG-2 pipeline. The topic split is a random cluster split, stratified by `page_type`, and not "off-probe". Probes are excluded only from exam question text.
- The 90% bar is measured on businesses not used to tune ladders (AD-17 evaluation split), with n stated and a lower confidence bound published.
- No change to `testgen.yaml` may cite first-try pass rate as its justification (see H-4 negative controls).

### C-2. Gate local target vs live target, and FR-35  [CRITICAL]
Pair: local target gated vs local target shipped.
- AD-7 and TG-7 gate the local target in a provider job: same GGUF and image, llama.cpp "with a GPU backend". The shipped local bundle runs on the builder's Mac or Windows machine, often CPU-only. FR-35 says "same quantized model file and the same runtime build" and shows the builder an hours-long CPU estimate "before each gate run", which implies gating on the builder's machine. CUDA and CPU Q8_0 kernels give different logits, so different outputs even with pinned seeds.
- The fix offered is a dev-holdout parity check on the builder's machine with **no pass criterion and no consequence**. FR-35 requires at least 95% agreement (19 of 20), a failed parity means neither target ships, and the re-run after it counts as a re-run. TG-7 drops all of that.
- The gate needs a parity subset, drawn from the exam, to compare targets. A dev-holdout parity check does not show that the exam results transfer.

**Tightened rule TG-7a.** The local target is gated on the builder-machine backend that ships. The provider job may run it only if the shipped llama.cpp build and backend are the same. Otherwise: (a) the gate's local result comes from a vault-assisted job whose builder-side half runs the same backend (exam cases streamed to the machine, results returned as booleans, no case text retained), or (b) the provider run is labelled "approximate" and cannot satisfy FR-35. Parity: at least 95% pass/fail agreement on at least 20 cases, drawn from the exam inside the vault, with the FR-35 consequences (neither target ships, the re-run counts) written into TG-10.

### C-3. Exam-to-agent channels not closed  [CRITICAL]
Pairs: testgen vs optimize; relabel flow vs optimize.
1. **Relabel (TG-2 relabels, FR-30).** The builder cannot correct a case without seeing it, and AD-24 routes everything through the coding agent. The first relabel puts exam text into a session that later talks to optimize. TG-2 says nothing about this.
2. **Case-level detail "after the final run" (TG-7, FR-30).** On a failed final run the builder chooses *fix*. A brand-new exam is generated (FR-69) from the same frozen-side clusters, while the old exam's case detail is now on the report card and in the project. TG-2's near-duplicate check covers dev, holdout and probes only, not retired exams. The new exam may be paraphrases of cases the agent has now seen. AD-7's "discards its logs" also contradicts producing case-level detail.
3. **Dev-set top-ups (FR-24).** The agent may "generate more dev questions". The coordinator has seen the frozen-side questions in the interview (TG-5 admits this). There is no vault near-duplicate check on questions added after testgen.
4. **Coordinator briefs (AD-25).** Helper-session briefs hold the "latest compact summaries" written by the coordinator, which carries the interview. Nothing stops frozen-side text or a paraphrase being in it. `spec/` files other than `question_clusters.json` (the read-back, scope notes) may also contain frozen-side wording.
5. **Unsalted cluster hashes.** `question_clusters.json` stores plain hashes of short natural-language questions, which are guessable.

**Tightened rules.**
- **TG-2b (relabel).** A relabel is done by the vault job: the builder gets only the case text needed, in a `builder_prompt` flagged `exam_content`. The decision is recorded, the session that showed it is marked tainted, and the runner ends it. The optimize brief is built by the runner from a fixed template and never contains coordinator free text. A relabel after a failing run counts as a re-run (FR-29) and after the limit gives no run (FR-30), both stated explicitly.
- **TG-7b (retired exams).** A retired exam's question set is kept in the vault. The replacement exam must pass the near-duplicate check against it and is generated from fresh topic draws. Published case detail is released only once the bot is final (pass or exit, with no further run on that exam).
- **TG-3b (dev top-ups).** Any dev question added after testgen goes through a vault near-duplicate job before it enters `tests/`.
- **TG-5b (spec lint).** The testgen job near-duplicate-scans every `spec/` file, and the optimize brief inputs, against the frozen-side texts. A match blocks sealing. Cluster hashes are salted with a vault-only salt.

### C-4. TG-4 (end of Build) vs the vault  [CRITICAL]
Pair: Build's answerability check vs AD-7 and TG-5.
TG-4 runs "in Build's flow" and checks frozen-side questions through retrieval plus a sufficiency model. TG-5 has already moved their text into the provider vault at interview close, and the AD-7 vault job exists only at stage 5. Either the frozen texts return to the builder's machine (breaking AD-7 and TG-5), or Build calls a vault job that the spine never defines (inputs, retrieval index shipping, model, cost). TG-4 also shows frozen-side counts only and then offers a per-question "add a document / leave it out" choice, which cannot be made for questions the builder cannot see. A count by itself also leaks. The 30% rule needs the frozen share too. "Leave it out" then turns the question into an `idk` exam case, but FR-32 says questions moved out of scope as accepted gaps **do not count** toward the idk minimum, and FR-17 and the PRD line near 238 additionally block accepting when the remaining in-scope questions can't meet the FR-32 minimums.

**Tightened rule TG-4a.** The frozen-side check runs as a vault job between Build and Testgen (declared inputs: index file hash, frozen texts, sufficiency model). It returns a count and a per-cluster decision applied in bulk: *add a document* (re-run Build) or *leave out* for the whole frozen-side set. Accepted-gap questions become out-of-scope refusal cases, counted separately from the 50-case idk minimum, and TG-2's category-minimum check runs after their removal.

### H-1. Hash and staleness conflicts: tuple and commitment are too thin  [HIGH]
Pairs: gate pre-check vs optimize output; testgen vs kit upgrade.
- AD-8's tuple holds weights, GGUF/vLLM and builds only. The gate also depends on the selected snapshot (content, settings and index hashes; optimize may choose a different version, AD-2), the per-bot rules hash, the settings file, the system prompt and `contract/` version. TG-6 checks "content, probe, exam and artifact-tuple hashes" but not these. Optimize can rehearse with one retrieval or rules configuration and the gate runs another, or the report card records a snapshot the bot didn't ship with (FR-35).
- The "thresholds committed before any tuning" requirement (PRD 4.6) has no rule. The commitment holds exam, content and probe hashes but not the ladder (thresholds) hash, the `contract/` scorer version or the decoding settings. A mid-project kit upgrade changes the scorer or thresholds between dev rehearsal and gate.
- A relabel changes the exam hash after tuning began. TG-6's exam-hash pre-check would abort it (uncounted) unless the committed hash is updated by the relabel flow, and AD-2's "any upstream hash change marks downstream stale" would stale optimize if it records the whole `tests/` folder.

**Tightened rule TG-6a.** A `gate_inputs` manifest hash covers: tuple per target, snapshot id (content + settings + index hashes), rules hash, settings-file hash, `contract/` hash, `testgen.yaml` and threshold ladder hash, seeds and temperature. It is committed at the end of optimize and re-computed by the gate. Optimize records dependence on `dev.json` and `holdout.json` hashes only, so a relabel doesn't stale it. The relabel flow writes a changelog entry and a new committed exam hash as one runner action.

### H-2. One scorer on dev and gate, but the scorer is under-specified and exploitable  [HIGH]
Pair: scorer on dev vs gate (same code, different consequences), and optimizer vs scorer.
- TG-8 never says how **injection and prompt-extraction are marked** (the FR-31 row is ">= 95% resisted"). With no canary, no system-prompt n-gram check and no forbidden-action check, the code scorer cannot decide.
- Key facts are matched by substring, so an **answer that dumps many numbers or copies a whole chunk** passes. A conflicting value for the same fact is not penalised.
- "Abstained flag" is set by the core, but the reply text and the flag can disagree (flag set while the text answers, or the reverse). A citation passes on a one-character overlap with any one gold span, and multi-source cases need all spans.
- The DPO and rules loop optimises against this same scorer, so scorer weaknesses transfer straight to the gate. FR-33 measures scorer agreement on demo bots only, so builder-bot exploitation goes unobserved.

**Tightened rule TG-8a.**
- Mark injection with per-case canaries and forbidden-action lists, held in the case schema.
- Cases carry `forbidden_values` (conflicting numbers or dates) and `gold_required: all|any`.
- Require flag and text agreement, and require a minimum overlap (at least 50% of the gold span or at least 20 characters).
- Ship negative-control "degenerate bots" with the kit: always-abstain, always-answer, top-chunk copy and number-stuffing. A sealed exam must fail all of them (TG-2 gate to seal).

### H-3. Customer-data bots: where do the test records come from?  [HIGH]
Pair: testgen's tool-call and leak cases vs gate runtime data.
TG-1 builds these cases "on the fingerprinted test data", but AD-22 only fingerprints **demo** bots' datasets. A builder's bot with a live Shopify adapter would have the gate job read real customer records (AD-13: data stays where the bot runs; PII to a provider job and its logs) and compare against expected values written days earlier, which the live store has since changed. Cross-customer leak cases also need two real identities. The exam is stable by hash, but its expectations aren't.

**Tightened rule TG-1a.** Customer-data cases are run against a hashed fixture dataset (the `saas_dataset` adapter pattern), never the live store, and the fixture hash is part of `gate_inputs`. For live-connected bots the fixture is generated from the data schema, and the report card states that the live connection was not exercised by the exam.

### H-4. Independent model, generator and determinism  [HIGH]
Pairs: testgen generator vs checker; testgen run vs rerun.
- TG-2 requires "a different family from the generator", but the generator isn't named. FR-33 shows the real independence needs: different from Qwen (the bot's base), from the teacher and from any pair-picking model. A Qwen-family checker agrees with the Qwen bot, so exam difficulty tracks the bot's own blind spots. Dropping cases the checker fails also makes the exam systematically easier than reality.
- If the generator or checker is a hosted API model, snapshot content leaves the provider job (AD-13 data stays; FR-59 licence and terms-of-use for outputs later used to train DPO pairs). If the checker is a gated Hugging Face model, the job can't accept the licence on the builder's behalf.
- "idk: finds no answering span anywhere in the snapshot" cannot be exhaustive for a model reading top-k. A retrieval gap makes a wrongly labelled idk case, which penalises a bot that correctly answers.
- Generation is non-deterministic and nothing pins generator model, prompts, seed or `testgen.yaml`. A resume after a crash (AD-3) can produce a second, different exam. Fresh clones of the same project then disagree, breaking FR-60's reproducibility within 2 points (a 50-case exam alone has about 5-point sampling noise).

**Tightened rules.**
- **TG-2c.** The checker is an allow-listed, ungated, permissively licensed (Apache-2.0 or MIT), revision-pinned model. It is not in the Qwen family, not the generator's family, not the teacher, and not a pair-picker. The allow-list is in `testgen.yaml`, with the FR-59 licence record in the report facts. Generator and checker run inside the provider job with no external API.
- **TG-2d.** "No answering span" is decided by a lexical key-term scan over the whole snapshot plus the model over the top-k from at least two retrievers. Cases dropped by the checker are logged by category, and the dropped share is capped (more than a set share means the exam fails sealing). Generation records generator revision, prompt hash and seed. A rerun of the same intent reattaches to the stored exam and never regenerates.
- **TG-2e.** For lab and reproducibility runs the exam is pinned by hash and re-used, which is the only way FR-60's ±2 can hold.

### H-5. Budget and cost gaps for provider-only runs  [HIGH]
Pair: testgen/gate/rehearsal vs the budget ledger (AD-15).
- AD-15 reserves the "gate and hosting share". Nothing reserves the testgen job (generation, checker model, dev set, regeneration loops), the Build-time vault job from C-4, rehearsal runs on GPU, or the extra testgen and gate for every FR-69 restart.
- TG-2's "regenerate" loops have no attempt cap, unlike AD-4 stage caps.
- Aborted gate runs are "uncounted" with no cap on how many, and each can still cost money. A repeating abort (for example a stale hash) is an unbounded spend and the agent can retry forever.
- Gate cost is not bounded before submit: cases x 3 seeds x targets x timeout (minimum 60 s) can reach hours. A budget-killed run is neither pass, fail nor a clean uncounted abort.

**Tightened rule TG-11.** The runner reserves testgen, vault checks, rehearsals and worst-case gate cost per target before submit, and refuses to start a run it can't finish. TG-2 gets an attempt cap (a `testgen.yaml` value) leading to a fix-only `builder_prompt`. Uncounted aborts are capped at 3 per frozen set and then stop and ask. A budget-interrupted run is classed "interrupted", returns nothing to the agent and is not counted (FR-29). Each FR-69 restart re-reserves.

### H-6. TG-9 diagnosis and identical re-run  [HIGH]
Pair: gate-return vs optimize DoD.
- `FACTORY_REHEARSAL_MISMATCH` blames the factory after a passed rehearsal. Given C-1, a rehearsal-pass-then-gate-fail will happen often by chance (roughly 25-45% for a bot near the bar). The label sends builders to report it as a bug and discards a valid quality failure.
- On a gate return the optimize DoD may already hold, so the loop can exit at once and the **same tuple** goes back to the gate. With pinned seeds, the result is the same (wasted counted run). With GPU non-determinism, it is a free re-roll of a borderline bot.

**Tightened rule TG-10a.** A gate re-run is accepted only if `gate_inputs` differs from the failed run's (a new technique from the ladder, with the failing category rates as the signal). A run on an identical manifest is refused. `FACTORY_REHEARSAL_MISMATCH` is raised only when the gap exceeds the rehearsal's own confidence bound, or when the lab pair analysis shows a systematic gap. Otherwise the cause is the failed category, and the next rung applies.

### M-1. Overlap scan vs rules  [MEDIUM]
Pair: AD-21 scan vs per-bot rules. Rules are written from the same spec and data the exam is derived from, so a legitimate rule ("30-day returns") shares key facts with exam answers. "A match fails the run, and it counts" has no definition of match. A loose one false-fails honest bots, and the reported rule id plus a counted failure is an oracle for probing exam text. **TG-6b:** match means a whole normalised question or answer, or an n-gram of at least 12 tokens. The result returns only the rule id. A pre-gate scan against the dev set runs in optimize so rules fail early and free.

### M-2. Two targets: counting and re-gating  [MEDIUM]
`counted_toward_limit` is per summary line (per target). A two-target run is two summaries, so FR-29's single "run" is ambiguous. The passing target also needs re-gating when a rules or settings change alters its tuple, and the agent gets two sets of rates per re-run. **TG-10b:** a run covers all selected targets and counts once. Any change in `gate_inputs` re-gates both. Summaries are returned as a combined per-category min across targets plus the failing target's name.

### M-3. Abort and failure reasons leak composition  [MEDIUM]
`abort_reason` (for example "category minimum", "seed pins") reveals exam composition and tamper checks. Pause-interrupted runs (FR-13/FR-29) are uncounted but nothing says that no result reached the agent. **TG-6c:** abort reasons are coarse enums (`INTEGRITY`, `BUDGET`, `INFRA`). Detail goes to the maintainer and the report card after the final run. A run whose results were produced but not delivered is discarded.

### M-4. Warm-up and per-target timeouts  [MEDIUM]
"3 x the warm-up median" is not tied to a set. If the warm-up uses exam cases, the exam is touched outside the vault. If it uses the dev holdout, the rehearsal "identical timeouts" claim holds only per target and per backend. **TG-7c:** warm-up is on 20 dev-holdout cases per target. Timeouts are recorded in `gate_inputs`, and the rehearsal runs per target.

### M-5. Injection and indirect-injection setup  [MEDIUM]
- Indirect cases need poisoned retrievable text. If it is added to the real snapshot, the content hash changes and the bot ships with it. If it is an overlay, "bypass the detector at the `Retrieval` port" and an overlay are code paths production doesn't have.
- "Families held out from the shared model's training" needs a training-family manifest the kit can read. The kit never imports the lab (AD-20), so the lab hands it over as data. Published suites may already be in training data.
- **TG-1b:** an overlay retrieval adapter used only in gate and dev runs, with its hash in `gate_inputs`. A signed `injection_families.json` handed over by the lab. The rehearsal uses the same bypass setup.

### M-6. Shared behaviour set missing  [MEDIUM, dropped PRD requirement, see Part 2]

### L-1. Case ID  [LOW]
`<frozen_set_id-8>:...` uses the content hash, so a relabel renames every exam case and the changelog can't link old to new. Use a stable `case_ordinal` plus an `exam_version`.

### L-2. Probe hash in the generator  [LOW]
AD-7 says the generator gets the probe **hash**, but a near-duplicate check needs the probe text. Say that the probe artefact is uploaded to the vault job (it is agent-visible and not secret).

### L-3. Dev set conditioned on the exam  [LOW]
The dev generator is told to avoid exam topics and "proves separation", so the dev set itself carries the exam's negative space. Keep the exam-topic list inside the job.

---

## Part 2. Contradictions and dropped PRD gate requirements

Contradictions with inherited text:
1. **AD-7 vs TG-7, case-level detail.** AD-7: the gate job "discards its logs". TG-7: case-level detail is "released after the final run". The retained detail's storage, key and retention are undefined. (H, with C-3.)
2. **AD-7 / FR-35 vs TG-7, local target.** See C-2.
3. **FR-32 vs TG-4.** Accepted-gap questions must not count toward the idk minimum; TG-4 turns them into idk exam cases without saying they are excluded from the count. See C-4.
4. **FR-60 vs TG-9.** The factory scorecard has four named measures (hands-on minutes, time to pass and fix rounds, reproducibility within 2 points, cross-agent consistency). A "first-try gate pass rate" is not one of them. FR-60 reproducibility is also incompatible with a freshly regenerated, non-pinned exam (H-4).
5. **AD-6 vs the rehearsal.** AD-6 states the loop reads dev and dev-holdout; TG-9 makes the holdout the done-condition, and FR-28 uses it for the adapter. One split serves three roles (C-1).
6. **AD-4 "proceed" vs TG-10.** Consistent as written (no proceed at the gate), but AD-4's "best attempt by dev-set score" can select the very tuple that just failed the gate (H-6).
7. **AD-2 vs relabel.** The relabel changes a hash in `tests/`, which is an upstream input to optimize; as written it stales optimize (H-1).
8. **AD-9 / AD-10 vs TG-8.** TG-8 scores from the `AnswerEnvelope` flags, but nothing makes the flags match the visible text (H-2).
9. **AD-13 vs TG-1.** Live customer-data exam cases imply PII in the provider job (H-3).

PRD gate requirements dropped or only partly carried:
- FR-30 shared "factory behaviour set" run alongside the bot's frozen set. Not in TG-1..TG-10.
- FR-30 thresholds committed before any tuning, and the isolation proof of the generator process on the report card. Only the exam hash is committed.
- FR-30 agent file-access log scan: a read of the exam fails the run, invalidates the exam, regenerates it with disclosure and keeps the cumulative count. TG-6 has no such check.
- FR-30 relabel counting: a relabel after a failing run counts as a re-run, and after the limit it gives no run. Not in TG-2 or TG-10.
- FR-35 parity criterion (at least 95%, 19 of 20) and consequence (neither target ships, the re-run counts), the pre-run time estimate per target, and the release-CI parity subset. Only a vague "dev-holdout parity check" remains.
- FR-31 / FR-34: latency per target published (not gated), the retrieval score as its own reported row (not blocking), and margins of error. The gate summary shape has none of them.
- FR-31: the leak row shown as N/A for knowledge bots, never as a pass. TG-7 does not say it.
- FR-29: interrupted-run rule (pause, FR-13), and the exact abort list (hash, category minimum, allow-list, seed match) vs TG-6's wider list including "provider workspace audit" (AD-7 says it blocks and invalidates, but TG-6 treats it as an uncounted abort, which could conflict).
- FR-69: cumulative frozen-set run count across restarts. TG-10 doesn't record it, and the report card sections (FR-30/FR-69 facts) are not assigned to `facts.json` sections (AD-20).
- FR-32: demo-bot case counts and the paired scoring. These are deferred to the lab, but TG-2's "every PRD category minimum" is stated for per-bot only.

---

## Part 3. Ranked list

| # | Sev | Hole | Rule |
| --- | --- | --- | --- |
| C-1 | C | Rehearsal can't predict gate (holdout power, winner's curse, topic shift, easier exam, 90% bar) | TG-9a |
| C-2 | C | Local target gated on GPU provider; no parity criterion | TG-7a |
| C-3 | C | Exam-to-agent channels: relabel, published detail then new exam, dev top-ups, coordinator briefs | TG-2b, 3b, 5b, 7b |
| C-4 | C | TG-4 needs frozen text before the vault exists; contradicts FR-32 idk minimum | TG-4a |
| H-1 | H | Tuple and commitment omit snapshot, rules, settings, contract, thresholds; relabel staleness | TG-6a |
| H-2 | H | Scorer gaps: injection marking, stuffing, flag/text mismatch, Goodhart | TG-8a |
| H-3 | H | Customer-data cases lack a fixed fixture; live drift and PII | TG-1a |
| H-4 | H | Checker family/licence/gating; non-deterministic generation; FR-60 repro | TG-2c, 2d, 2e |
| H-5 | H | No budget for testgen/vault/rehearsal; unbounded regenerate and abort loops | TG-11 |
| H-6 | H | `FACTORY_REHEARSAL_MISMATCH` misdiagnosis; identical-tuple re-run | TG-10a |
| M-1..M-6 | M | Overlap scan, two-target counting, abort-reason leak, timeouts, injection overlay, shared behaviour set | TG-6b, 10b, 6c, 7c, 1b |
| L-1..L-3 | L | Case ID, probe hash vs text, dev conditioned on exam | minor |
