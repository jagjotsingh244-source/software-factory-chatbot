# Adversarial review: ARCHITECTURE-SPINE.md (2026-11-30)

Method: pair two units one level down that each obey every AD literally, show where they still diverge or leak, propose a rule. Only the spine was read.

Verdict: the spine fixes mechanisms well, but the frozen-set, snapshot-ownership, state-writing and data-shape seams are under-specified, so two compliant teams can build incompatible or leaking systems.

## Severity summary

| # | Sev | Hole | Pair |
| --- | --- | --- | --- |
| 1 | Critical | Frozen set key and plaintext reachable by the optimizing agent | vault vs agent/runner |
| 2 | Critical | Gate pass-rate channel leaks the frozen set bit by bit | test stage vs optimize loop |
| 3 | Critical | Customer-ID binding holds at the port, not at the session or the cache | CustomerRecords adapter vs Retrieval/Transcripts |
| 4 | High | Merged model hash is not tied to the target conversion; Q8_0 vs bf16 are two artifacts | optimize/ship vs test |
| 5 | High | `state.json` single writer vs the stages that must report job IDs and attempts | runner vs stages |
| 6 | High | Snapshot (build) vs index in `snapshot/` vs content hash used by the vault | build vs vault |
| 7 | High | Dev set has no owner folder | optimize vs test vs spec |
| 8 | High | Secrets and transcripts leak via logs, snapshots, crawl and `ship/` | gather/build vs ship |
| 9 | High | Stale propagation vs vault regeneration and sealed splits | runner vs vault |
| 10 | High | Runtime refuses a settings hash, but the kit and runtime compute it differently | kit vs runtime |
| 11 | High | `runtime/` cannot import `model_contract/` (in `kit/`) | runtime vs kit |
| 12 | High | Shared base model vs bot-specific merge: lab fine-tune owned by nobody | lab vs kit |
| 13 | Medium | Rate limit and daily cap with scale-to-zero and multiple replicas | runtime server vs Modal |
| 14 | Medium | OTP session store location and scope | server vs adapters |
| 15 | Medium | Tool-call retry cap vs abuse caps and CustomerRecords side effects | core vs server |
| 16 | Medium | Deploy key scope, local vs live secrets | ship vs ComputeProvider |
| 17 | Medium | Cost reservation vs resume and re-attach | AD-15 vs AD-3 |
| 18 | Medium | Time/ordering: transcript deletion, hash normalisation, clocks | adapters |
| 19 | Medium | Error shapes, schema versions, migration | kit vs runtime |
| 20 | Low | Naming, bot-ID uniqueness, ladder versioning, misc | various |

---

## Critical

### C1. The vault key and plaintext are reachable by the agent that AD-7 is meant to blind
Pair: `kit/vault/` (generator + store) vs the coding agent / kit CLI on the builder machine.
Both comply: vault is encrypted in `~/.factory/vault/<bot-id>/`, only "the test runner" holds the key, reads are logged. But the vault, the kit CLI and the agent run as the same OS user on the same machine (diagram: vault sits inside the builder box). The key must live somewhere the test runner can read, which the agent, running as that user, can read too. "Any other access invalidates the set" is a log that the same process can bypass or edit. The "isolated process" generates the set from `spec/` plus the snapshot hash, but the model that writes cases is also an LLM call whose prompts and outputs pass through the agent's tooling; nothing says the cases are never returned to or logged where the agent sees them. The gate also "runs on Modal" (AD-15), so the plaintext set and its key get shipped to a provider-side job whose logs and stdout the agent can fetch.
Fix, new rule AD-7b: the frozen set is decrypted only inside the compute job (never on the builder machine), the key is released to the job by the vault through a separate OS user or a provider secret that the agent's tool sandbox cannot read, job logs/stdout for gate runs are discarded except the pass-rate summary, and the vault access log is append-only and outside the project user's write permission. State the threat model explicitly: the agent is untrusted; same-user key storage is not a vault.

### C2. Pass rates are an oracle: unlimited re-runs let the loop reverse the frozen set
Pair: `test` stage vs the optimize loop (AD-4/AD-6 loop plus builder re-runs).
AD-6 says only pass rates are reported. Nothing caps gate runs, forbids per-category or per-case granularity, or stops the optimize stage from using each gate result as a signal. With ~N cases, a pass-rate per run plus small controlled model changes leaks case-level information; failing "cause codes" derived from the gate (AD-4 maps failing checks to cause codes) add granularity, and a cause code routed back to the owning stage reveals which category failed. AD-4's "every attempt is logged ... best attempt wins" could even select on the gate score.
Fix, new rule AD-6b: gate output is a single boolean plus an aggregate rate per fixed public category (no finer), at most K gate runs per artifact hash and per bot lifetime (counted in `state.json` by the runner), a gate failure routes back only with category-level cause codes that are themselves defined as dev-set-observable, and "best attempt wins" selection may use only dev/holdout scores, never gate scores. After the K-th failed gate, the frozen set is regenerated (new hash, disclosure) as AD-7 already does for leaks.

### C3. Customer isolation is enforced at one port, bypassed at the others
Pair: `CustomerRecords` adapter (compliant, no identity argument) vs `Retrieval`/`Transcripts`/`Handoff` adapters and the session layer.
Both obey AD-12. But:
- `Transcripts` stores raw chats keyed by whatever the adapter chooses; nothing forbids `Retrieval` or the core from retrieving prior transcripts or caching customer records into the shared SQLite index or a prompt cache keyed by prompt text. A shared KV/prefix cache in llama.cpp/vLLM across sessions is a cross-customer leak that obeys the rules (customer data in the prompt, same slot reused).
- The SaaS dataset adapter reads a dataset: AD-12 says identity comes from the session, but not how the dataset adapter filters. A `SELECT * ... WHERE` built by the adapter from the session ID is fine; one that reads the whole dataset into memory/context is also "no identity argument".
- Identity binding is "email OTP" but the spec doesn't say the session ID is unguessable, bound to the visitor cookie/origin, or rotated, and says nothing about the unverified (anonymous) state: what do tools return before verification?
- `Handoff` can include transcript context in an email to the business; it may include another session's data if the adapter holds shared state.
Fix, new rule AD-12b: every port call receives an opaque, server-minted `SessionContext` (not a customer ID the model can set); per-session state only, no cross-session caches of customer data (model KV/prefix cache disabled for customer-record content or flushed per session; retrieval index contains only business content, never records or transcripts); unauthenticated sessions get `CustomerRecords` that returns a typed `NOT_VERIFIED` error; session tokens are 128-bit random, httpOnly, origin-bound; a mandatory cross-session isolation test (two sessions, one injected prompt) is a shipping check in `test`.

---

## High

### H1. "One model artifact" is two artifacts
Pair: `optimize` (produces merged bf16) vs `test` vs `ship`.
AD-8 says GGUF Q8_0 locally and bf16 on vLLM live, "the gate runs on the exact artifact and target that ship", artifacts referenced by hash. So a bot has up to two shipped artifacts. If a builder selects both targets (the diagram ships both), one gate run cannot cover both; a team that gates only the live bf16 and ships a Q8_0 bundle obeys "reference by hash" yet tests the wrong thing. Quantization is also lossy and non-deterministic across llama.cpp builds; the stack lists "llama.cpp v1.1.0" which is not a verifiable pin of the converter vs the runtime binary.
Fix: AD-8 amend: the artifact is the tuple (merged-weights hash, target format, converter version, runtime binary version, `model_contract` hash); each target is gated separately; `ship` refuses a target without a passing gate record whose tuple equals the shipped tuple; stage staleness (AD-2) includes the tuple.

### H2. state.json single writer vs stage-owned facts
Pair: runner (sole writer of `state.json`) vs a stage that creates an external job.
AD-3 says only the runner writes job IDs, attempt counts, input hashes. But AD-2 says each stage records the SHA-256 of every input it read, and AD-4 says every attempt is logged. Two compliant implementations: A, stages return job IDs to the runner via a return value; B, stages write them to their own folder and the runner scrapes. Crash between "job submitted" and "runner records ID" orphans a paid job: resume can't find it (violates the spirit of AD-3 and AD-15 spend control). Also two concurrent invocations (agent and builder both run the CLI) race on `state.json`.
Fix, new rule AD-3b: write-ahead protocol: the runner records an intent entry with an idempotency key before any `ComputeProvider` submit, and the provider adapter tags jobs with it so resume can discover orphans by tag; runner takes an exclusive file lock; the attempt log is a separate append-only file owned by the runner, stage input hashes are reported through a typed `StageResult` and written by the runner only.

### H3. Snapshot folder carries three things with three owners of meaning
Pair: `build` stage vs `vault` generator vs runtime.
`snapshot/` holds the index (AD-11) and the "snapshot content hash" used by the vault (AD-7). Which content is hashed (source docs, chunks, index file)? SQLite files are not byte-deterministic (page layout, vector insertion order), so a "content hash" over the file changes on rebuild, and a content hash over normalized docs ignores the embedder. One team hashes the sqlite file, another hashes the documents; the vault and the staleness check (AD-2) then disagree. The settings hash and content hash are "kept separate" (Conventions) but the runtime only compares settings hash (AD-11), so a runtime can load an index built from different content than the one that was gated.
Fix, new rule AD-11b: define `snapshot_manifest.json` (doc hashes, chunk list hash, embedder id+revision, reranker id+revision, settings hash, index-file hash, builder version); the vault hashes only the doc/chunk hash; the runtime verifies both the settings hash and the manifest hash against what the gate recorded, and refuses otherwise. Model/embedder revisions are pinned by commit hash, not name.

### H4. The dev set has no owner and no isolation
Pair: `optimize` vs `test` vs `interview`/`gather`.
AD-4/AD-6 rely on a dev set and a "holdout". AD-2 names no folder that owns them. If the dev set derives from `spec/` and `data/` (as the frozen set derives from `spec/` plus the snapshot), dev and frozen sets share a generator and can overlap near-duplicates; if `optimize/` writes it, the optimizer authors its own test. Holdout vs frozen vs dev are three terms with no definition.
Fix, new rule AD-6c: the dev set and holdout are written by `build` into `snapshot/eval/` (or a named owner), generated by a different generator seed and prompt than the vault, with a recorded near-duplicate check against the frozen set that is run inside the vault and reports only a count; define dev, holdout and frozen explicitly and the single stage allowed to read each.

### H5. Secrets and PII leak through paths the rules do not name
Pair: `gather` (crawl, live-data connection) / `build` vs `ship` (Docker bundle, GitHub).
AD-13 blocks pushes via a secret scan and says secrets live in Docker secret/keychain/Modal secret. But: (a) a Docker bundle built by `ship/` can bake env vars into image layers or compose files that are "not project files" yet ship in the bundle; (b) `data/` and `snapshot/` may contain crawled pages with embedded keys, customer emails, or logged-in content (the crawl may hit authenticated pages) and the bot is then committed to a private repo; a "secret scan" finds API keys, not PII; (c) the Shopify credential is read-only but its scope is not verified, and "read-only" is asserted by the builder; (d) transcript redaction "before writing" is a runtime regex whose rules are unspecified; (e) `state.json` stores provider job IDs and maybe URLs with tokens; (f) `~/.factory/vault` is outside the project, but the builder's backups or a Docker volume mount might include it.
Fix, new rule AD-13b: crawl only unauthenticated public pages unless explicitly opted in per URL; a PII/secret scanner runs on `data/`, `snapshot/`, `ship/` and `state.json` before commit and before image build; secrets are injected at run time only (never ARG/ENV in build); Shopify/SaaS tokens are verified as read-only by a scope probe at connection; a single shared redactor module (with tests) is used by transcripts, logs and handoff emails.

### H6. Stale propagation collides with the vault and sealed splits
Pair: runner (AD-2 staleness) vs vault (AD-7 regeneration) vs lab (AD-17 sealed split).
Any upstream hash change marks every downstream stale. Regenerating the frozen set (AD-7 invalidation) changes `gate/` inputs; does that make `optimize` stale? If a failed gate regenerates the set and the runner marks downstream stale, re-optimising against knowledge of old results is allowed. Conversely a team may treat regeneration as local to `gate/` and not re-run. In the lab, "redrawn after each use" of the sealed split means results across runs are not comparable and nothing records which draw was used.
Fix, new rule AD-7c: a vault regeneration produces a new `frozen_set_id` that is an input hash of `test` only (never of upstream stages); every gate result records the id; the sealed lab split is recorded by draw-id and a comparison across draws is flagged non-comparable.

### H7. Kit/runtime import rule contradicts AD-9
Pair: `runtime/` vs `kit/model_contract/`.
The paradigm forbids `runtime/` importing `kit/`, but AD-9 says "Training, the gate and the runtime import it" and the module lives in `kit/model_contract/`. Both rules obey themselves only if someone copies the module, which is exactly the duplication AD-9 prevents. Likewise the `Model` port is "OpenAI-compatible chat HTTP": the chat template is applied either server-side (vLLM, llama.cpp apply the model's template) or client-side; the port carries messages, not a rendered prompt, so which side owns `model_contract`'s template is ambiguous and the two adapters (llama.cpp vs vLLM) render Qwen3.5 templates and the thinking switch differently (`chat_template_kwargs` is vLLM-specific; llama.cpp uses `--jinja` and `--reasoning-budget`).
Fix: move `model_contract/` to a neutral top-level package (`contract/`, importable by kit, runtime and lab; imports nothing); the `Model` port passes pre-rendered token/prompt text plus stop tokens, or pins an explicit per-adapter conformance test: given a fixed message list, both adapters yield an identical rendered prompt hash.

### H8. Runtime refuses the index on a settings hash that the kit and runtime compute separately
Pair: `kit` snapshot hash vs `runtime` check.
"Hash over normalized content: sorted keys" is stated, but not for floats, nulls, unordered lists, platform-specific model paths, or library versions. sqlite-vec / sentence-transformers versions can change embedding output while the settings hash (names only) stays equal.
Fix, extend AD-11: the settings hash includes library versions and embedder weights hash; a shared `hashing` function in the neutral contract package; a golden-vector canary (embed 5 fixed strings, compare) stored in the manifest and verified at runtime start.

### H9. The shared lab fine-tune has no owner or interface into the kit
Pair: `lab/` (trains the shared base fine-tune) vs `kit/` (merges a DPO adapter into "the shared base").
AD-8 merges the DPO adapter into "the shared base", but the paradigm says `kit/` imports nothing from `lab/`, so how does the kit learn which base (hash, tokenizer, template, license) to use? Lab version N and a bot built on N-1 diverge silently; the stack says base `Qwen/Qwen3.5-4B` but the shared fine-tune is different weights. Nothing versions the pair (shared model id, kit version, ladders version).
Fix, new rule AD-8b: a `base_model_manifest` (weights hash, tokenizer hash, `model_contract` hash, license record, lab release id) is published by lab to a registry location and consumed by the kit as data; the bot's `spec/`/`optimize/` records it as an input; bumping it makes the bot stale; the kit rejects a base lacking a license record (FR-59).

---

## Medium

### M1. Limits not enforceable across replicas and cold starts (AD-14 vs AD-15 deployment)
Live bot scales to zero and may run several replicas; an in-memory rate limiter and daily counter reset on cold start and don't sum across replicas, so a visitor bypasses by waiting or fanning out. Local Docker may sit behind a proxy where the visitor IP is the proxy IP, so one visitor throttles everyone, or `X-Forwarded-For` is trusted blindly and spoofed.
Fix AD-14b: counters persist in the deployment volume (SQLite with atomic update) or a single-writer concurrency of one container; define the visitor key (signed cookie + IP from a trusted-proxy list); daily cap is spend-denominated for live; define the over-limit response shape.

### M2. Session store location and lifetime
OTP sessions with idle timeout and max lifetime: the Modal container may restart mid-session; an in-memory store logs everyone out, a Volume store shared between replicas has write-contention. "Real email OTP" is deferred out of v1, so v1 has some stand-in verification (not described) which is the actual security boundary in v1.
Fix: state the v1 verification mechanism and its threat limits in the spine; session store behind a port; OTP attempts rate-limited and single-use with expiry.

### M3. Tool retry cap vs abuse limits
Malformed tool calls are "retried within a cap" server-side; each retry is a model call that isn't counted against rate or daily caps, multiplying cost per visitor request, and each retry re-sends customer data in context. A prompt-injection that induces malformed calls amplifies cost.
Fix: retries count against the visitor and bot caps; a hard per-request budget (calls, tokens, wall time).

### M4. Cost reservation vs resume
AD-15 reserves the gate and hosting share before spend and caps DPO at the approved estimate. Resume (AD-3) "reattaches or cancels" jobs; a re-run attempt (AD-4 up to cap) repeats DPO and gate: does each attempt draw against the reservation? Gate retries consume the "gate share" and can leave nothing for hosting. Estimates for Modal change and currency is unspecified.
Fix: the budget ledger is runner-owned state; each attempt requires a fresh authorisation from the remaining balance; the hosting share is a hard floor; spend is read back from provider billing and reconciled.

### M5. Deploy-key and `gh` handling
The agent runs `gh auth login` (the builder's broad token exists on disk until sign-out). If the agent crashes before sign-out the token lingers. Write deploy keys on a private repo can rewrite history; the private key is stored where? It must be a secret per AD-13, yet pushes happen from the builder machine with the key in the keychain. The secret scan "over the full history" runs before push but a history rewrite after scan is possible.
Fix AD-16b: sign-out is a runner finaliser (try/finally and checked by `doctor`); key stored only in the keychain; the scan runs in a pre-push hook installed by the kit and the push is made by the runner only.

### M6. Transcript deletion and clock/ordering
"Deleted after 30 days by a scheduled job": Modal scale-to-zero containers don't run a cron unless a scheduled function is declared; the local Compose needs a sidecar. A bot that never wakes never deletes. Clock skew and ISO-8601 time are specified, but retention is measured from which timestamp (created or last message)? SQLite WAL files and Volume snapshots retain deleted rows.
Fix: retention job implemented by the adapter on every start plus a scheduler; `VACUUM`/secure-delete; define the clock origin; backups excluded.

### M7. Error and schema contract mismatches across a port
`Model` port returns OpenAI-style errors; runtime HTTP errors are `{"error":{"code","message"}}`; adapters can map upstream 429/timeouts differently (one retries, one surfaces). Artifacts have `schema_version` but no rule on forward/backward compatibility, so a kit upgrade reading an old project, or a runtime reading a newer snapshot, is undefined.
Fix: define a closed error-code enum for ports (`TIMEOUT`, `RATE_LIMITED`, `NOT_VERIFIED`, `UPSTREAM_DOWN`), retry policy owned by the core only, adapters never retry; schema rule: readers reject unknown major versions, kit supplies a migration step recorded in `state.json`.

### M8. Abstain/hand-off and citation shape not contracted
Core answers "cite or abstain or hand off" but the output shape (citation IDs, abstain reason code) isn't a schema; the site, gate scorer and report card each parse it. The gate scorer in kit and the runtime can disagree on what counts as a citation.
Fix: `AnswerEnvelope` schema in the neutral contract package, used by runtime, gate and site.

### M9. Hermes tool-call parsing differs per engine
"Hermes-style parsed server-side" - vLLM has its own tool parser, llama.cpp another; "server-side" can mean the engine or the runtime. Two adapters yield differently structured calls for the same output.
Fix: the runtime parses raw text only (engine tool parsing off) with one parser in core, covered by a shared conformance test.

### M10. Sealed lab split readability
"Stored where training code can't read it" - the lab is a single repo run by the maintainer on one machine; no mechanism is named (separate user, separate Volume, key). Same weakness as C1.
Fix: same as AD-7b, with an access log and a check that training jobs have no mount of the path.

---

## Low

- L1. Bot ID is "unique per builder", but the vault path `~/.factory/vault/<bot-id>/` collides if one builder has bot-id reuse across versions or a deleted-then-recreated bot inherits an old vault. Add a bot UUID in `state.json` and use it in the vault path.
- L2. Ladders are "frozen per kit release" but the bot's `state.json` doesn't record the ladder version; resuming under a newer kit changes behavior mid-pipeline. Record kit and ladder version; resume refuses a major mismatch.
- L3. `doctor` is "a preflight, not a stage" yet resume "re-runs doctor"; its outputs (env facts) are not hashed inputs, so an env change doesn't stale anything. Record a doctor digest as a global input.
- L4. Cause code namespacing "by stage" does not say what happens when a cause is owned upstream but the code prefix names the detecting stage. Define the prefix as the owning stage.
- L5. Pinned decoding settings (temperature 0.3) vs "3 seeds per gate case": the seeds are not fixed, so reruns differ; pin seed values in `model_contract`.
- L6. The Stack table pins llama.cpp as "v1.1.0" and Transformers "5.24.1" etc. but the base-model revision, tokenizer revision and CUDA/driver image are unpinned.
- L7. `site/` and `lab/demos` are not governed by any AD about what the site may call: the site could call internals other than the public chat endpoint; add a rule that the site talks only to the documented HTTP API with no secrets in the bundle (Vite env vars are public).
- L8. FR-65/66/72 "Deferred: CI" means rules like dependency direction and the secret scan are not mechanically enforced; add an import-linter check at least, since it has no divergence cost.
- L9. Demo bots "on the maintainer's account" share the maintainer's Modal secrets and credits with lab jobs; a runaway demo can starve lab runs. Separate workspace/budget.

## Proposed new/tightened AD list (consolidated)

1. AD-7b agent-untrusted vault (key off-user, decrypt in-job only, append-only log, log scrub).
2. AD-6b gate oracle limits (K runs, category granularity, no gate scores in selection).
3. AD-12b SessionContext through all ports, no cross-session caches, NOT_VERIFIED state, isolation test.
4. AD-8 amend: artifact tuple, per-target gate.
5. AD-3b write-ahead job intents, lock, runner-owned attempt log and budget ledger.
6. AD-11b snapshot manifest and golden-vector canary.
7. AD-6c dev/holdout/frozen definitions and owner.
8. AD-13b crawl scope, PII scan, runtime-only secrets, scope probe, single redactor.
9. AD-7c frozen_set_id scoping of staleness.
10. Neutral `contract/` package (model contract, hashing, AnswerEnvelope, error enum, tool parser).
11. AD-8b base model manifest from lab to kit.
12. AD-14b persisted, spoof-resistant limits including retries.
