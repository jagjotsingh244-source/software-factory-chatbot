# Review: rubric + PRD reconcile — ARCHITECTURE-SPINE.md (2026-11-30)

Reviewed: ARCHITECTURE-SPINE.md, .memlog.md against prd.md and addendum.md. The spine was not edited.

**Verdict:** The spine is a strong skeleton with good divergence-preventing ADs for model contract, identity binding, retrieval index and one-owner folders. It has one critical conflict with the PRD (frozen set generated after tuning), a self-contradicting dependency rule, and several unenforceable or dropped mechanisms (rules sandbox, gate baseline, demo mode, report card, vault detection) that would let two builders diverge.

Part A is the rubric review. Part B is the PRD/addendum reconcile. Part C lists the dimension-coverage check.

---

## Part A — Rubric

### CRITICAL

**A-C1. Stage order contradicts FR-30/FR-61 on when the frozen and dev sets are made**
- Location: AD-1 (`interview → gather → build → optimize → test → ship`), AD-7, AD-2 folder list.
- Issue: The PRD puts "Test generation" (FR-61 stage 5) before Optimization (stage 6). FR-30 says the frozen set is "hashed and committed before any tuning or fixing". The spine has no test-generation stage. AD-7 generates the frozen set inside `test`, which runs after `optimize`. Nothing says who generates the dev set (150 cases, 50 holdout, FR-24) or which folder owns it. `gate/` is the only candidate, and it is written after optimization. A builder following the spine generates the frozen set after tuning, which breaks the core integrity claim.
- The spine also collapses FR-61's 11 stages into 6 and gives no mapping. Website, deploy, report card and GitHub push have their own DoDs (FR-39..43, FR-70), and FR-65 requires each stage in its own commits with its own tests. `ship` becomes a catch-all.
- Fix: Add a `testgen` stage between `build` and `optimize`. It owns `evalset/` (frozen-set hash and pointer, dev set, dev-holdout). It runs in the isolated generator and commits the hashes to the gate file before `optimize` starts. `test` then only runs the gate. Add a table mapping the PRD's 11 stages to the spine's stages and sub-stages (ship = website, deploy, report card, push, each with a DoD). Update AD-2's folder list and AD-6/AD-7 timing.

### HIGH

**A-H1. AD-4 routing contradicts the allowed backward steps; re-run and restart semantics are missing**
- Location: AD-4 ("a cause owned by an earlier stage routes back to that stage"), AD-1.
- Issue: FR-61 says "the only backward step inside a run is release gate → optimization". A restart goes to stage 3 or 2 only after a recorded real data or spec change (FR-69). AD-4 lets any failing check route to any earlier stage. FR-24/FR-25 handle retrieval misses inside optimization by tuning settings, not by returning to build. The spine also has no re-run limit (3 more runs after the first), no rule that aborted gate runs on a hash, minimum or allow-list check don't count, no rule that integrity failures do count, and no cumulative frozen-set run count. "The stage's attempt cap" is undefined.
- Fix: Rewrite AD-4's routing rule. Inside a run, the only backward edge is gate → optimize. A restart is a separate runner action, allowed only on a recorded coverage-check change, and it creates a new frozen set. Put the re-run counter, the abort-not-counted rules and the cumulative count in the runner's state (AD-3). Name where each stage's attempt cap comes from (ladder data).

**A-H2. The dependency rule contradicts AD-9, AD-11 and the hash conventions**
- Location: Design Paradigm ("`runtime/` imports nothing from `kit/`"), AD-9 ("Training, the gate and the runtime import it" — `kit/model_contract/`), AD-11 ("RRF in kit code", runtime checks the settings hash), Conventions (hash and schema rules), `kit/schemas/`.
- Issue: Four things the runtime needs live under `kit/`: the chat template, RRF fusion, settings-hash computation and the schemas. A builder must either break the rule or duplicate code. Duplicated copies are exactly the skew AD-9 exists to prevent.
- Fix: Add a fourth, dependency-free package (for example `factory/contract/`) holding model_contract, hashing and normalization, schemas and retrieval fusion. Let `kit`, `runtime` and `lab` all import it. Make it the only shared package, and state "`runtime/` imports only `contract/`".

**A-H3. Retrieval tuning in `optimize` breaks the one-writer rule on `snapshot/`**
- Location: AD-2, AD-11, FR-20/FR-25.
- Issue: FR-25 lets optimization tune retrieval settings. FR-20 says that changes the settings hash but not the content hash. AD-11 stores the index and the settings hash in `snapshot/`, which `build` owns. AD-2 also says any upstream hash change makes everything downstream stale. Who rebuilds the index with new settings, and does that make `optimize` stale against itself? Two builders will resolve this differently (optimize writes into snapshot/, or a build re-run invalidates optimize).
- Fix: Split `snapshot/` into content (the chunks and sources, with the content hash) and index (derived, with the settings hash). Let `optimize/` own tuned retrieval overrides and the derived index built from them. Say that staleness is keyed on the content hash for frozen-set binding, and on the settings hash only for gate-run records.

**A-H4. Agent-facing rules (AD-2, AD-3, AD-5) have no enforcement mechanism; the PRD's gate-baseline diff is dropped**
- Location: AD-2, AD-3, AD-5, Config convention; FR-62.
- Issue: The coding agent runs as the same OS user and can edit any folder or `state.json`. The spine's rules say "only the runner writes" but name no detection. FR-62's mechanism is missing: allow-listed paths (the schema-checked settings file, the per-bot rules folder, the website folder), `test` refusing to run if the diff against the committed gate baseline shows other changes, auto-commits not resetting the baseline, the exemption list for pipeline-owned outputs (hash-checked instead), and the generated change log. The gate file (thresholds and hashes, FR-30/FR-31) is not in the spine. There is no commit discipline for the bot project.
- Related contradiction: AD-5 says the agent may only pick ladder entries and set allow-listed settings. FR-25 lets the agent author per-bot code rules, and FR-41 lets it edit the website. Allow-listed paths are therefore the actual contract.
- Fix: Add an AD for "allow-list and baseline". It covers the gate file location and schema, the committed baseline, a runner pre-check (tree hash per folder plus git diff against the baseline) before `test` and before each stage, the pipeline-owned exemption list, and the change-log generator. Add an integrity record for `state.json` (a hash chain kept outside the writable tree, or recomputation from per-stage records). Reword AD-5 to include authored rules and website edits as allow-listed paths.

**A-H5. Per-bot rules sandbox and guards are missing, and the runtime has no extension point for them**
- Location: AD-10 (core with five ports), source tree (`runtime/core`), FR-25/FR-30/FR-61 stage 4 ("guards").
- Issue: FR-25 and the addendum require rules in a separate process, with no network, read-only access to the snapshot (enforced at OS or container level), a static check rejecting file, network, process and environment APIs, the same identity and environment in gate runs and in serving, no access to the frozen set, and an overlap scan against frozen-set questions and answers. The spine has no rules unit, no port or hook in the hexagon, and no overlap-scan owner. Two builders will put rules in the core, the prompt or a plugin directory.
- Fix: Add an AD with a `Rules` port (pre-retrieval and post-answer hooks, deterministic input and output), a sandbox runner, a static checker in `kit/stages/optimize`, and an overlap scanner owned by `test`. State that the gate and the live server invoke rules the same way.

**A-H6. The frozen-set vault (AD-7) is not enforceable as written**
- Location: AD-7, AD-6, AD-17 (sealed split).
- Issue: "Only the test runner holds the key" and "every read is logged" are not mechanisms when the coding agent is the same OS user in the same home directory. Nothing observes an agent's file reads, so "any other access invalidates the set" has no trigger. The set must also leave the vault to run the gate on the compute provider and on the builder's machine. The spine doesn't say how, or how the rules sandbox is kept away from it. FR-30 asks for the isolation record on the report card (process identity, start and end times, input and output hashes). FR-30 also requires a near-duplicate check between dev and frozen sets and an intent-cluster split, and requires a check that the dev and frozen sets share no hash. The spine has none of these. AD-17's sealed split ("stored where training code can't read it") has the same enforcement question.
- Fix: Name the mechanism: the key in the OS keychain, released only to a separate runner process (separate OS user or container); read detection through the agent harness's file-access hooks plus canary files; or an access log kept by the vault process. Specify the set's transport and lifetime in the compute provider. Add the isolation-record schema, the intent-cluster split and the near-duplicate check, and say which stage owns them.

**A-H7. Train/serve skew risk: prompt assembly, tool schemas and the weak-retrieval signal have no owner**
- Location: AD-9, AD-10, Conventions ("Tool calls").
- Issue: AD-9 owns the chat template, thinking switch, stop tokens and decoding. It does not own the system-prompt layout (tone from the bot spec, FR-52), how retrieved chunks, scores and sources are serialized into the context, how a weak-retrieval signal is expressed (the addendum asks for a "score threshold for weak retrieval"), the tool-schema text, or the output citation format that FR-45 checks. The shared model is trained on a format for all of these (FR-53: "say I don't know when retrieval is weak", "call tools before answering"). If the runtime formats them differently, quality drops in a way the gate will catch only late.
- "Hermes-style tool calls parsed server-side" is ambiguous: llama.cpp and vLLM use different parsers, and Qwen3.5's native tool-call format may not be Hermes JSON (check against the spike). Whichever parser each engine uses produces different edge cases.
- Fix: Extend AD-9 (or add AD-9b) to cover prompt and context assembly, tool schemas, the weak-retrieval threshold (value, location, and who applies it) and the citation format. Require training data, the gate and the runtime to use the one renderer. Say that the runtime parses tool calls in one place from raw text, or normalizes engine output to one structure at the `Model` port.

**A-H8. Durable runtime state is unplaced: sessions, rate limits, verification attempts, refund dedupe, transcripts**
- Location: AD-12, AD-13, AD-14, deployment diagram.
- Issue: The live topology scales to zero by default. FR-49 needs server-side sessions with a 30-minute idle timeout and a 2-hour maximum lifetime, a limit of 3 failed attempts per session and per email per hour, and a clear identity on new verification. FR-70 needs per-visitor counters (20 per hour) and a daily cap (500). FR-48 needs refund dedupe by order ID across sessions. In-memory state is lost on scale-down and diverges across replicas. The spine says only "SQLite on a Modal Volume". Modal Volumes do not suit concurrent SQLite writers, and the spine states no replica limit. The PRD-defined visitor identity (cookie or IP) isn't stated.
- Fix: Add an AD for runtime state: one state store (the same SQLite file, or separate ones) with write rules, a single-writer container limit (or an explicit choice of another store), the visitor-identity rule for rate limiting, and the TTL jobs. State the cold-start interaction: sessions survive scale-to-zero or are explicitly cleared.

**A-H9. Transcript access is only half-decided**
- Location: AD-13, Handoff port.
- Issue: FR-71 requires an authenticated viewer for the builder and the hand-off target on each target, unguessable IDs, a transcript ID alone never opening a transcript, redaction of one-time codes, secrets and PII (except the verified email and order IDs), and a notice to customers. The spine covers storage, redaction and 30-day deletion only. The viewer's auth mechanism is open. A hand-off target can be only an email address or a link, so "who authenticates" is a real divergence. The "scheduled job" is unspecified on the Docker bundle (no scheduler in Compose) and on Modal.
- Fix: Add the viewer to the runtime unit with one auth scheme (for example an operator token generated at ship and kept in the secret store, plus a signed read link emailed in the hand-off). Say where TTL deletion runs per target and what the ID format is (128-bit random).

**A-H10. Demo mode, test-data fingerprinting and verification are not designed**
- Location: AD-12, AD-10 ports, capability map row "Bot behaviour and safety".
- Issue: FR-50 makes every bot demo-mode: a visible "Demo" label that design changes can't remove, the mock code `0000` shown on screen, Shopify dev-store confirmation through the API, a fingerprint of seeded records compared at build time, gate time and every chat-session start (the bot refuses customer data on mismatch), re-seed on approved change, and the Second Brain Labs "unofficial build" label. FR-49 requires a separate verification tool (not the model), a guest-order and multi-account matching rule and a lookup on both current and original email. The spine has an identity AD but no `Verification` port, no mock-versus-real code seam and no fingerprint check. The memlog fixed the SaaS shape (a builder test dataset keyed by customer ID, loaded into SQLite) but the spine omits it, and PRD Open Question 5 is still open there.
- Fix: Add a `Verification` port with a demo adapter (fixed `0000`) and a defined later real adapter, a `TestDataGuard` check run at the three points in FR-50, the SaaS dataset schema (one line plus the file's location in `data/`), and the demo-label invariant in the runtime and site (see A-M6).

**A-H11. The report card and the human-decision record have no architecture**
- Location: Capability map ("Ship … report card"), Conventions.
- Issue: FR-42 lists about 20 field groups from nearly every stage, and FR-61 stage 10 fails its DoD if any applicable field is missing. Many fields come from human decisions: who chose each preference pair (FR-26), accepted gaps (FR-17), kept flagged crawl passages (FR-19), PII and secret confirmations (FR-20, FR-22), relabels with reasons (FR-30), the website approval (FR-41), the force-push confirmation (FR-43), "low owner evidence" (FR-11). FR-60 also needs timestamped CLI and agent logs to compute hands-on minutes. The spine says nothing about how stages emit these facts or how `ship` assembles them. Two builders would each invent a format.
- Fix: Add an AD: every stage writes a `report_fragment` (schema-validated, in its own folder) and every human decision appends to one append-only decisions ledger with actor, time and reason, owned by the runner. `ship` composes the card and fails if any applicable field is missing. Have the runner timestamp builder-wait periods.

### MEDIUM

**A-M1. Model artifact (AD-8) deviates from the addendum and FR-35 without saying so, and misses cases**
- Location: AD-8, deployment diagram.
- Issue: The addendum and FR-35 say "one 4-bit GGUF on llama.cpp" and "the same quantized model file and the same runtime build" on each target. AD-8 ships `Q8_0` locally and bf16 live. The gate runs on each target's own artifact, which is consistent, but parity (FR-35) now compares different numeric formats, and the cost comparison (FR-55) uses the Q8_0 local run. The 16 GB RAM initial guess has to cover a ~4.5 GB model plus an embedder, a reranker and Docker overhead. The spine says nothing about the case where FR-28 drops the adapter or DPO is skipped ("DPO not run"). The artifact is then the shared model alone, with no merge. Artifact logistics are undecided: where the merge and quantization run, and how the bot's merged bf16 weights move to Modal or the builder's machine, in a Docker bundle or on a volume. Hash references must cover model file, adapter (if kept) and snapshot (FR-35).
- Fix: Record the Q8_0 and bf16 choice as a deliberate deviation, with the reason (LoRA on DeltaNet unconfirmed in llama.cpp) and its effect on FR-35 parity. Define the no-adapter path, where merge and quantization run, the artifact manifest and hash fields, and the size accounting for the Docker bundle.

**A-M2. AD-15's interface is under-specified, and Modal details leak into the runtime adapters**
- Location: AD-15, AD-13 (`SQLite on a Modal Volume`), source tree, deployment diagram.
- Issue: AD-3's resume and FR-38's rollback need `ComputeProvider` operations the spine doesn't list: job status, cancel, cost estimate, spend or time limit, list billable resources, deploy, teardown, scale-to-zero. FR-4 needs a capability check and a release smoke test for each listed alternative. Vercel hosting is a second provider with its own sign-in and failure modes, but no port covers it. "Modal Volume" appears in a runtime adapter, and a Modal entrypoint must wrap the runtime server somewhere. Either would put provider code outside `kit/providers/`, which AD-15 forbids.
- Fix: List the interface operations. Add a `StaticHost` provider (Vercel). Let `providers/` generate the deployment shim and the storage mount, and keep `runtime/` provider-free. Name the persistence abstraction the `Transcripts` and state adapters use.

**A-M3. Live deploy sequencing, rollback and the cold-start contract are dropped**
- Location: deployment diagram, AD-3, AD-15.
- Issue: FR-38 requires deploying the compute app first and the site second. On failure the compute app is stopped or deleted, and the provider's API must confirm nothing billable is left. The site's "waking up, ~N s" countdown needs a readiness endpoint and a wake trigger (and the diagram shows two Modal services, which affects wake time). The site timeout must exceed the measured cold-start p99. The memlog says "one Modal app" while the diagram shows two boxes.
- Fix: Add a short AD for the deploy order, rollback, billable-resource check, the readiness and wake endpoint, and whether the server and vLLM share one Modal app or two.

**A-M4. Fixed gate thresholds and ladder-tunable thresholds are not separated**
- Location: AD-5, AD-9, AD-6.
- Issue: AD-5 puts "checks, thresholds" into `kit/ladders/`, tuned by the maintainer and changed per kit release. FR-31's gate thresholds (80/90/10/95/0/95%), seeds, the per-case timeout (3 times the median latency on a warm-up subset, at least 60 s) and the parity rule (95% of at least 20 cases) are product contracts committed in each bot's gate file before tuning. Without a split, a ladder tune could silently move a gate threshold.
- Fix: Separate loop checks (ladders, tunable) from gate thresholds (kit constants copied into each bot's gate file at testgen). Say who owns the timeout calibration and the parity subset.

**A-M5. No single scorer, and the demo proof has no governing decision**
- Location: Capability map row "Factory proof", AD-5, AD-9.
- Issue: The code-based checks (key facts, citation match, refusal detection, tool-call assertions, retrieval score) must behave identically in the dev loop (FR-24), the adapter decision (FR-28), the gate (FR-31/FR-34), the fine-tune comparison (FR-54) and the lab. The spine has no owner, so each stage may implement its own. The lab pieces (the Gemini 4 bot through the same retrieval, tools, prompts and rules per FR-55 fairness, the pinned family-distinct judge with kappa per category, the pre-registered public gate file before any demo frozen-set run, the sealed confirmation set run once, the demo store reset to its seed per FR-58, cost-method per FR-55) are listed in the map but no AD covers them. The Gemini adapter doesn't fit the stated `Model` port ("OpenAI-compatible chat HTTP") without addressing seed support and tool-call format. The deferred line says "LLM judge for builder bots" is out of v1, but the demo judge is in v1 and isn't mentioned.
- Fix: Add a scoring module owned in `contract/` (see A-H2) and imported by the kit and lab. Add one lab AD for the Gemini adapter, judge pinning and kappa gating, pre-registration and the confirmation set. Record these as deliberately Lab-only.

**A-M6. Website invariants and location are not decided**
- Location: source tree (`site/`), `<bot-project>/` tree, AD-1.
- Issue: FR-41 says bot replies render as sanitized text with no images or scripts from replies, links only to snapshot sources or the hand-off target, the "Demo" label and source display stay visible whatever the design, and design changes never alter behavior or safety controls. The spine puts a Vite template in `site/` (factory repo) and has no website folder in the bot project, although the FR-62 allow-list names one. Without a structure, a design revision can remove the label. The "Deferred: look and feel" entry is fine, but these invariants are not look and feel.
- Fix: Define a locked chat component (fixed behavior, theme tokens only), the website folder and its owner in the bot project, and a check that the label and sources survive each regeneration.

**A-M7. Install, model distribution and release management**
- Location: `kit/cli.py`, Stack, Deferred (agent instruction files, CI).
- Issue: FR-1/FR-2 need one-click install inside the agent, a public model download (the memlog says no HF account, "maintainer publishes shared model publicly" but not where), a disk preflight with a 20% margin, retries (at most 3, with backoff), resumable partials, and a parallel download during the interview. The spine doesn't state where the shared model is hosted, how it is pinned by hash, or how a kit release ties to a model release and a ladder version. FR-1 also requires a scripted-builder fresh-clone CI run with test accounts. The kit therefore needs a non-interactive driver contract. The spine defers CI as "no divergence risk", but the contract is an architectural seam.
- Fix: Add the model registry decision (host, format, hash pinning), the install and distribution method for each agent, a version-compatibility triple (kit, model, ladders), and one line on the headless driver.

**A-M8. Operations and observability are thin**
- Location: Conventions (Logging), deployment diagram.
- Issue: Only log format is decided. FR-5 needs the builder to be able to monitor free-tier usage. FR-31 publishes per-target latency. FR-38 needs readiness. The demo links stay warm only during scheduled windows, which implies a scheduler and an owner. Nothing states what the operator sees (usage counters, error rates) or how a builder learns that a limit was hit.
- Fix: Add an operations section covering health and readiness, usage counters, how limits are surfaced and the demo-window scheduler. Mark anything undecided as an open question.

**A-M9. Agent safety (FR-63) and GitHub credential lifecycle**
- Location: AD-16, capability map ("Pipeline governance"), AD-12.
- Issue: FR-63 requires planted-instruction tests, least access with sign-out at every end state (shipped, failed gate, exit), and read-only scope verification when a live-data connection is set up. FR-14 says a later push needs a new sign-in after sign-out. AD-16 keeps a write deploy key for "all later pushes" after signing `gh` out, which leaves a standing credential and contradicts FR-63/FR-14 unless it is deleted at the end of the pipeline. Also missing: confirmation before a history rewrite or force-push, re-pointing the gate baseline and logging the commit map, the `-2` suffix on name collisions, the customer-data scan in FR-43's pre-push check (AD-13 mentions only secrets), and the storage of the builder-machine Modal and Vercel tokens.
- Fix: Add a "credentials and sessions" AD: where each token lives, who may read it, the end-state teardown list (including revoking the deploy key), the read-only scope checker and the coding-agent-as-data rule. Align AD-16 to say when the key is deleted.

**A-M10. Open items in the addendum are neither decided nor deferred**
- Location: Deferred table, memlog.
- Issue: The teacher-run question (do the training runs include the optimization and coverage-gap stages?) isn't addressed. The license and terms checks (FR-59) appear only as a parenthetical, with no enforcement of "no generation without a recorded check". "DPO pair count" is deferred, but the PRD fixes at least 100 per bot (FR-26). The retrain-cycle cap (5, then stop for review) and the sealed-split use count (FR-54) aren't in AD-17.
- Fix: List each addendum open item as decided or deferred. Give the lab runner a precondition check for the license record. Fix the deferred wording for pair count.

**A-M11. Deferred items that could still let units diverge**
- Location: Deferred table.
- Issue: (a) "Coding-agent instruction file format … can't diverge": FR-63 and the confirmation points (read-back, gap acceptance, force-push) need the same behavior in every agent, so the instruction files must share a contract on what the agent may do. (b) "Exact local hardware minimum and cold-start target": the site timeout (FR-38) and `doctor`'s checks need a value to build against, and the shipped Q8_0 model fixes the memory floor. A stated initial value is enough, but say who reads it. (c) "CI design" hides the scripted-builder driver (A-M7). (d) "Embedder, reranker, chunk size" deferred is fine because AD-11 pins the hash. The embedder and reranker memory cost should be in the 16 GB estimate.
- Fix: Move (a)–(c) out of Deferred or add the seam they depend on.

**A-M12. Stack versions**
- Location: Stack table.
- Issue: "llama.cpp v1.1.0" doesn't look like a llama.cpp release tag (they are build numbers such as b####). The memlog says "pin llama.cpp build at stack time" but the spine shows no commit or build. Qwen3.5 support in llama.cpp is described in the memlog as recent and commit-sensitive. Treat the other versions as unverified from this review.
- Fix: Replace it with the pinned build tag or commit and the container image digest. Re-verify the table at implementation start.

### LOW

- **A-L1.** Conventions don't state an ID format for transcript IDs (should be unguessable per FR-71) or event IDs. Add one line.
- **A-L2.** AD-5 says ladders are tuned on the training businesses, while AD-17 splits train, dev and eval by business. Say which split the ladder tuning uses so it can't tune on evaluation businesses.
- **A-L3.** The crawl's `empty` minimum (PRD Open Question 8) is not listed under Deferred. Add it.
- **A-L4.** Windows with NVIDIA through WSL2 vs Mac CPU-only (FR-3): the local image has two variants (CPU and CUDA). The spine's diagram shows one llama.cpp box. Note the variant selection in `doctor`/ship.
- **A-L5.** `binds: [FR-1..FR-72]` is claimed, but several FRs (for example FR-2, FR-5, FR-33, FR-42, FR-55, FR-56, FR-60) are bound by no AD. That is not a defect for all of them, but the map should say which are story-level.

---

## Part B — Reconcile with the PRD and addendum

Items that appear in Part A are cross-referenced here and not repeated.

| # | Severity | PRD / addendum source | Spine location | Divergence |
|---|---|---|---|---|
| B-1 | critical | FR-30, FR-61 stage 5 | AD-1, AD-7 | Frozen set hashed and committed before tuning; spine generates it after optimize. See A-C1. |
| B-2 | high | FR-29, FR-61, FR-69 | AD-4 | Backward routing to any stage vs gate→optimize only; re-run and restart semantics missing. See A-H1. |
| B-3 | high | FR-62; addendum "Per-bot rules sandbox" | AD-2, AD-5 | Allow-list and gate-baseline diff missing; rules sandbox missing. See A-H4, A-H5. |
| B-4 | high | FR-49, FR-50; PRD OQ5 | AD-12 | Demo mode, mock `0000`, fingerprint checks at three points, verification tool, SaaS dataset shape not in spine. See A-H10. |
| B-5 | high | FR-71; FR-49, FR-70 | AD-13, AD-14 | Transcript viewer auth; durable session and counter state on a scale-to-zero host. See A-H8, A-H9. |
| B-6 | high | FR-42, FR-60, FR-26, FR-17, FR-19, FR-30 | none | Report card assembly and the human-decision ledger. See A-H11. |
| B-7 | high | FR-53 (trained formats), FR-45, FR-52 | AD-9 | Prompt and context assembly, tool schemas, weak-retrieval threshold, citation format. See A-H7. |
| B-8 | medium | FR-35; addendum "one 4-bit GGUF" | AD-8 | Q8_0 local plus bf16 live changes the parity meaning; not logged as a deviation from the addendum. See A-M1. |
| B-9 | medium | FR-56 vs FR-71 | AD-13 | "At least 20 outside questions … reported separately" implies keeping reviewers' chat content, but transcripts are deleted after 30 days. No decision on collecting them (a separate intake with consent, or archived before deletion) or where they are stored. Two builders will either break retention or drop FR-56. |
| B-10 | medium | FR-31, FR-35 | AD-5, AD-8, AD-9 | Fixed gate thresholds, per-target timeout rule and parity pass rule are not owned. See A-M4. |
| B-11 | medium | FR-38, FR-4 | AD-15 | Deploy order, rollback and billable-resource check; provider interface. See A-M2, A-M3. |
| B-12 | medium | FR-14, FR-43, FR-63 | AD-16 | A standing deploy key after sign-out; force-push confirmation; customer-data scan. See A-M9. |
| B-13 | medium | FR-41 | none | Sanitized rendering, locked demo label and sources, website folder. See A-M6. |
| B-14 | medium | FR-33, FR-55, FR-58, FR-57 | map row "Factory proof" | Scorer ownership, Gemini adapter, judge, pre-registration, store reset. See A-M5. |
| B-15 | medium | FR-1, FR-2; memlog "no HF account" | none | Where the shared model is distributed from, preflight, retries. See A-M7. |
| B-16 | medium | FR-54, FR-59, addendum open item (teacher runs) | AD-17, Deferred | Retrain cap and sealed-split counts; license precondition; teacher scope. See A-M10. |
| B-17 | low | FR-19 crawl caps and indirect-injection flagging; PRD OQ8 | none | Crawl caps (500 pages, 30 minutes, 80% minimum), per-page reason codes and flagged passages are story-level but the `data/` schema must hold them for the report card. Covered by A-H11's fragment rule. |
| B-18 | low | FR-48, FR-47 | AD-12, Handoff port | `mailto:` content (transcript ID, order facts) and refund dedupe by order ID across sessions need a store (see A-H8). |
| B-19 | low | FR-52, §5 English only | none | Tone and English-only enforcement live in the prompt contract (A-H7). Nothing else needed. |

Items checked and fine to leave to stories: the exact 20/hour and 500/day values, the 30 minute and 2 hour session values, per-field reformulation caps, the crawl failure reason codes, the 30% accepted-gap cap, and the preference-pair sample and 20% disagreement rules. These are product constants that stories can place in the settings file. They should be placed in one allow-listed ranges file (the Config convention already supports it).

---

## Part C — Dimension coverage

| Dimension | State in spine | Finding |
|---|---|---|
| Deployment and environments | Decided for local Docker and live Modal plus Vercel; demo topology stated | Missing: deploy order and rollback (A-M3), the Q8_0 and bf16 artifact logistics (A-M1), the CPU and CUDA image variants (A-L4), the lab and CI environments (A-M7, A-M11). |
| Infra and provider strategy | AD-15 decided; Modal default | Interface and Vercel gap (A-M2); the alternative-provider test requirement isn't carried over. |
| Operations and observability | Logging convention only | Thin (A-M8): no health and readiness, usage monitoring, scheduler owner, limit surfacing. This is a silent area, not a deferred one. |
| Security and privacy | AD-12, AD-13, AD-14, AD-16 | Agent-safety and credential lifecycle (A-M9); vault and enforcement (A-H4, A-H6). |
| Data and state | Index, transcripts decided | Session and counter state (A-H8); report-card fragments (A-H11). |
| Testing and quality | AD-4 to AD-7 give a mechanism | Scorer ownership (A-M5); dev-set generation timing (A-C1); CI seam (A-M7). |
| Release and versioning | AD-5 "frozen per kit release" | Kit, model and ladder version triple not decided (A-M7). |
| Build-vs-adopt | AD-11 (Retrieval), AD-15 | Fine. FR-64's "adopt only if it passes stage tests" is reflected in AD-11 only. Say it applies to every adopted component. |

Deferred table check: nothing under Deferred blocks the stage contracts, but items (a) to (c) in A-M11 contain seams that two units depend on.
