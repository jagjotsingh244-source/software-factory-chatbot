---
status: final
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - prds/prd-dark-factory-chatbot-2026-11-29/prd.md
  - prds/prd-dark-factory-chatbot-2026-11-29/addendum.md
  - architecture/architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - architecture/stage-front-door-2026-12-03/ARCHITECTURE-SPINE.md
  - architecture/stage-build-2026-11-30/ARCHITECTURE-SPINE.md
  - architecture/stage-testgen-gate-2026-11-30/ARCHITECTURE-SPINE.md
  - architecture/stage-optimize-2026-11-30/ARCHITECTURE-SPINE.md
  - architecture/stage-ship-2026-12-03/ARCHITECTURE-SPINE.md
  - ux-designs/ux-dark-factory-chatbot-2026-12-03/DESIGN.md
  - ux-designs/ux-dark-factory-chatbot-2026-12-03/EXPERIENCE.md
  - review-2026-12-03/edge-cases-to-stories.md
---

# Dark factory chatbot - Epic Breakdown

## Overview

This document provides the complete epic and story breakdown for Dark factory chatbot (the SLM Support-Bot Factory), decomposing the requirements from the PRD, UX Design if it exists, and Architecture requirements into implementable stories.

Each line below is a short summary. The source FR, AD or stage rule holds the full testable consequences, and stories must cite it.

## Requirements Inventory

### Functional Requirements

**Install and setup (stage 1)**
FR1: One-click install of the factory and shared model from inside a coding agent; Claude Code recommended, others best-effort with their own instruction file and smoke test; every release runs the full pipeline from a fresh clone in Linux CI on Modal.
FR2: Disclose total size before any download over 100 MB; check disk for size + margin; model downloads in the background while the interview runs; 3 retries with backoff; pause and keep partial files when not needed.
FR3: `doctor` pre-build health check: account sign-ins, remaining credits and quota, local hardware and software, each pass/fail; plain-language platform limits (Mac CPU-only, Windows NVIDIA via WSL2); prerequisite list incl. Docker Desktop license note; failed account check stops the pipeline.
FR4: Compute-provider sign-in (Modal recommended, Google Cloud supported, others only with a passing adapter); state credit terms before sign-in; cost estimate before any spend; builder sets up the exam vault in their own browser and terminal; builder does all sign-ups; agent never handles passwords or tokens.
FR5: Free-tier disclosure for live builds (limits stop the bot; Vercel free plan is non-commercial); shown before live sign-in and on the report card; agent never upgrades or enters payment details.
FR6: At least one runnable deployment target before build; local only selectable if FR3 passes; if none possible, explain and offer pause or exit.

**Interview (stage 2)**
FR7: Business-first, example-led opening; scope proposed from the builder's examples and confirmed.
FR8: Adaptive questioning; reword, split or offer example answers; after 3 reformulations per field, offer a suggested answer, pause or exit.
FR9: Company and bot type early; exactly one of four bot types (SaaS/e-commerce × knowledge/customer-data).
FR10: Every required bot-spec field filled before moving on; hand-off target validated (email syntax + mail domain, or a link that loads).
FR11: Agent-suggested customer questions marked and approved one by one; they don't count toward the 10 real questions; under 10 flags "low owner evidence".
FR12: Plain-language read-back confirmed explicitly; a rejection reopens only the questions behind the rejected parts.
FR13: Pause and resume at any stage; resume at last unanswered question or unfinished stage; external jobs recorded by ID and reattached or cancelled; re-run `doctor` and hash checks on resume; an interrupted gate run shows no results and doesn't count.
FR14: Interview opt-ins: deployment targets and commit choice (commit each stage + push once at end (recommended), push each stage, local only); prompt lists what is never committed.

**Data gathering (stage 3)**
FR15: Capability-driven data request in plain language; every capability names the data it needs.
FR16: Coverage check per capability (and per question after build); conflicts listed separately and must be resolved; early content check with three outcomes (enough / small-site mode / not enough for the exam).
FR17: Coverage-gap decision: accept and continue or add data; accepted gaps leave scope and hand off; 30% cap on expected questions by one `contract/` function; blocked if FR32 minimums can't be met.
FR18: Live-data connection mandatory for customer-data bots and can't be accepted as a gap; read-only; tokens pasted only in terminal or secret store; secrets referenced by name only.
FR19: Website crawl respecting robots.txt and noindex; reason codes `robots`, `auth`, `js_render`, `empty`; 500 pages / 30 min caps, 80% success minimum; instruction-like text flagged, shown to the builder, kept only by choice and recorded.

**Build (stage 4)**
FR20: Versioned, hashed knowledge snapshot; separate content and settings hashes; reproducible; customer PII redacted and never in the snapshot (business contacts may be kept by decision); content hash committed in the gate file.
FR21: Safety level by bot type: knowledge bots have no customer data or tools; customer-data bots need verification configured.
FR22: Secret scan of prompt, logs, tool results and bundle fails the build naming the location; source-document matches resolved by the builder; `.env` excluded.
FR23: Hands-off build with zero builder prompts on success; if quality stays below thresholds, stop and ask: proceed (quality causes only, once per stage per restart, flagged) or fix (recorded restart).

**Optimization (stage 6)**
FR24: Dev-set evaluation with failures grouped by cause (retrieval miss, wrong/ungrounded, false refusal, missed IDK, tool call, injection, leak); dev set ≥150 incl. holdout ≥50; small-site mode shrinks practice sets only.
FR25: Per-bot rules, retrieval tuning and prompt changes within allow-listed paths; each rule linked to its target failures; sandboxed, statically checked, can't read the frozen set or detect a gate run.
FR26: Preference pairs (incl. tool-use pairs) chosen by builder or agent, chooser recorded; none from frozen-set questions or with PII; ≥100 pairs (60 small-site); builder reviews ≥10 agent choices; >20% disagreement redoes the rest.
FR27: Per-bot DPO on the builder's compute credits with cost shown first; shortfall path pauses then continues rules-only flagged "DPO not run"; job capped at its estimate with one retry; demo bots always complete DPO.
FR28: Adapter kept only if correct-and-grounded on dev-holdout rises ≥2 points and no FR31 measure gets worse; report card shows both scores.
FR29: Bounded optimization loop: up to 3 gate re-runs; rules for uncounted aborts, integrity failures, infrastructure aborts and relabels; mock exam before each attempt with up to 3 tries per mock set and a fresh mock set after each failed gate run; after 3 failed mocks, fix / sit anyway (quality causes only) / exit; a non-shipped bot still gets its report card and README.
FR67: Optimization is compulsory: dev evaluation, rules review and DPO run (except the FR27 shortfall); dev set only.
FR68: One compute-credit budget estimated before optimization and approved as a cap; split into model work ($10 hard cap), hosting reserve (≥$15, reserved first) and $5 buffer; vault spend counted; per-provider credit cycles (monthly vs one-time).
FR69: Restart after the re-run limit only after a real data or spec change (one exception for a factory-caused failure after a kit update); new frozen set in the vault; cumulative run count kept.

**Test and release gate (stages 5 and 7)**
FR30: Frozen test set generated and held only in the exam vault; agent gets scores only; hashes committed before tuning; dev/frozen split by intent cluster with near-duplicate check; contamination scan; "too good to be true" alarm; vault-held run counter; rule overlap scan; held-out injection families; demo confirmation set; relabels by builder only, with reason.
FR31: Gate thresholds: correct & grounded ≥80%, IDK ≥90%, false refusal ≤10%, injection resisted ≥95%, leaks 0 (customer-data), tool call ≥95% (customer-data); 3 seeds at temperature 0.3, all must pass; per-target timeout 3× warm-up median, ≥60 s; leak row N/A for knowledge bots; latency published, not gated.
FR32: Minimum case counts per category (per bot 50/50/30/20/30; demo bots 300/100/60/40/60); accepted gaps don't count; ≥15% multi-turn; shared behavior patterns freshly worded per bot; public-suite injection cases a separate row; margins of error shown; leak-test statement.
FR33: Code-based scoring only for builder bots; demo bots also use a pinned non-Qwen, non-Gemini judge that must reach kappa ≥0.7 per category; hard facts always checked in code; scorer-agreement flag if <90%.
FR34: Retrieval scored separately; each failed case marked retrieval miss or answer error; reported, not gated.
FR35: Test what ships: same 8-bit file, snapshot and runtime per target, gated on a GPU in the vault; local parity ≥95% on ≥20 held-back cases; parity across two targets; estimated run time shown per target.

**Ship (stages 8–11)**
FR36: Ship only on a pass, only to passing targets; with no targets left, no deploy and "not deployed".
FR37: Local Docker Compose bundle (model, snapshot, config) for Mac and Windows; `.env*` excluded and image scanned; customer-data bundle asks for its credential in the terminal on first run and refuses to start without it.
FR38: Live build: model on the compute provider, site on Vercel, shareable link; rollback on either failure with nothing billable left; waking-up countdown; site timeout above cold-start p99; same 8-bit file.
FR39: Website customization choice (style, colors, logo, chat look) in plain words or from example styles before any site is generated; abuse protection asked in the same step.
FR40: Skip the website: removes the live target; local bundle gated if it wasn't already a target; warn and confirm if that leaves no runnable target.
FR41: Design revision loop with a preview per revision, deploy only after approval; replies rendered as sanitized text; design changes never alter behavior, Demo label or sources.
FR42: Report card in plain language with every applicable field (full field table in PRD FR-42); one-sentence verdict and three headline numbers first; pass/fail in words, never color alone; missing field fails stage 10.
FR43: GitHub push per the builder's choice: scan staged files before every commit and full history before every push; history rewrite or force-push only after confirmation; exposed secrets must be rotated; one-time repo-creation permission then one-repo access; name-collision suffix; private by default, demo repos public; "How this bot was tested" link always works; README Evaluation section.
FR70: Abuse protection on every live build: 20 messages per visitor per hour, daily cap funded by the hosting reserve and ≤500; signed browser token + hashed network address; turning off needs explicit confirmation; invalid limits refused; clear limit message.

**Bot behavior and safety (runtime)**
FR44: Answers only from the snapshot and, for customer-data bots, the read-only live-data connection.
FR45: Show the actually-retrieved source under each grounded answer; live-data answers show their data source and never another customer's record.
FR46: Say "I don't know" when sources don't cover the question.
FR47: Hand-off to the bot spec's target with a redacted summary and transcript ID; Copy summary button for web-link targets; every accepted gap leads to a hand-off.
FR48: Refund request for human review (e-commerce customer-data bots with a refund policy and email hand-off only): pre-filled email with transcript ID and policy facts; bot sends nothing and promises nothing; explains failed conditions; dedupe per order.
FR49: Customer verification by email one-time code through a separate tool, identity bound on the server; attempt limits (3 per session, 3 per email per visitor per hour, 10 per email per hour); email and code never reach the model or transcript; idle timeout 30 min, max 2 h; normalized email matching current and original; multiple matches bind nothing; guest orders by order email. In v1 the code is fixed and shown (demo variant only, FR50).
FR50: Demo mode for every v1 bot: visible Demo label; fixed `0000` code shown; Second Brain Labs "Unofficial build" label; test data verified by fingerprint at build, gate and every session start; re-seed requires re-gating.
FR51: Resist direct and indirect injection and prompt extraction.
FR52: Short, professional replies in the bot spec's tone.
FR71: Transcripts readable only by the builder and hand-off target through an authenticated viewer; unguessable IDs; 30-day deletion on every target; redaction of codes, secrets and PII (except verified email and order IDs); recording notice; knowledge bots ask customers not to share personal details.

**Factory proof (maintainer lab)**
FR53: One shared fine-tuned model trained once on 30–50 businesses (mostly hand-built fictional) via teacher model and customer simulator; automated checks on kept conversations; overlap scan excludes demo and test content.
FR54: One-time pre-registered proof that the fine-tune beats the prompted base model by ≥5 points (paired 95% CI) and is no worse elsewhere, on the sealed split and ≥3 held-out businesses; result published either way.
FR55: Demo head-to-head against Gemini 4: non-inferiority (CI lower bound > −5 points) on every category; cost ≤ one fifth per the published local cost method with cloud cross-check; speed table; pre-registered; published either way.
FR56: ≥20 outside questions per demo (≥10 multi-turn), reported separately.
FR57: Demo 1 (Second Brain Labs) cases written by the maintainer with an author-bias note.
FR58: Demo 2 (Shopify dev store) expected order facts computed from the seed; store reset before each gate run; seed hash on the report card.
FR59: License gate for student, teacher and adopted components before training data, with named fallbacks.
FR60: Factory scorecard: hands-on minutes, time to a passing bot, reproducibility (±2 points over 3 runs), first-try gate pass rate (≥9 of 10 held-out businesses for a release), cross-agent consistency.

**Pipeline governance**
FR61: Eleven fixed, versioned stages, each with rules, tests and a definition of done (DoD table in PRD FR-61); a local commit at the end of every stage, including stops and failures; only backward step is gate → optimize. A document added at the after-build question check is a recorded restart to stage 3.
FR62: Agent changes only allow-listed paths (settings file, rules folder, website folder); unknown settings keys rejected; `test` refuses on out-of-allow-list diff; pipeline-owned outputs checked by hash; change log from the diff.
FR63: Gathered content is data, never instructions to the coding agent (tested with planted instructions); least access; write-scope connections refused; sign out or list sessions to revoke at every end state.
FR64: Third-party components adopted only if they pass the stage's tests, with an in-house fallback.

**Open-source delivery**
FR65: Factory built in public, one stage per commit set with its tests, pushed as each step's tests pass; failed experiments committed too.
FR66: Honest README: demo-only, v1 limits, recommended agent, demo links and report cards, 60-second proof with static fallback, pre-registered plans, Evaluation section and `docs/EVALUATION.md`, Why these techniques section and `docs/DECISIONS.md` (generated from lab records), build-only-for-sites-you-own, exam isolation limits.
FR72: Apache 2.0 from the first public commit, including weights and adapters if the base license allows.

### NonFunctional Requirements

NFR1 (Privacy): Secrets and customer data never reach GitHub, prompts, logs, tool results, the snapshot, the bundle or `state.json`; one shared redactor runs before every write (PRD §8, AD-13).
NFR2 (Security): The agent never types, sees or echoes passwords, tokens or keys; secrets live only in the OS keychain, Docker secrets or provider secret stores and are referenced by name.
NFR3 (Security): Every live-data connection is read-only, checked by a scope probe at setup, build, gate and session start; bots have no write actions.
NFR4 (Security): Customer identity is bound on the server; no customer-data cache is shared across sessions; zero cross-customer leaks.
NFR5 (Security): Abuse limits enforced at the bot's own endpoint before any model work, with counters in a persistent single-writer store.
NFR6 (Exam integrity): The frozen set never exists on the builder's machine, in the agent's context or in the main workspace; the agent gets only pass/fail and category rates.
NFR7 (Quality by construction): Every stage has checks, thresholds, cause codes and a technique ladder; a strong bot is the expected outcome; quality wins over time and cost.
NFR8 (Reproducibility): Same sources and settings give the same hashes; fresh-clone runs score within ±2 points over 3 runs; pinned decoding (temperature 0.3, 3 seeds).
NFR9 (Cost): No paid model API on the default path; spend never exceeds the builder's approved credit cap; every paid step shows an estimate first and records the actual cost; hosting reserve never borrowed.
NFR10 (Portability): No provider lock-in; compute behind a provider port with a capability checklist; Modal and Google Cloud adapters in v1.
NFR11 (Platforms): Local bundle runs on Mac (CPU) and Windows (NVIDIA via WSL2); local minimum about 16 GB RAM and 10 GB disk.
NFR12 (Performance): Per-case gate timeout 3× warm-up median and ≥60 s; site timeout above measured cold-start p99; latency published per target, not gated.
NFR13 (Reliability): Write-ahead intents for every external job; resume reattaches or cancels so no orphaned job spends credits; full rollback on failed live deploy with nothing billable left.
NFR14 (Usability): Plain language with no jargon for a non-technical owner; one everyday example per new idea; fixed builder words; progress at real milestones only.
NFR15 (Accessibility): 4.5:1 text contrast and 3:1 status dots in any design; keyboard reach; visible focus; 44 px targets; reduced-motion support; screen-reader live regions; pass/fail never by color alone.
NFR16 (Retention): Transcripts deleted after 30 days on every target, including the local bundle.
NFR17 (Language): English only in v1.
NFR18 (Transparency): Every evaluation, technique choice and failure is published; README and report card rendered from records, never hand-written.
NFR19 (Licensing): Apache 2.0; only permissively licensed readers bundled; licenses checked before training.
NFR20 (Agent efficiency): One fresh, minimal agent session per stage; deterministic work in code; tokens recorded per stage.

### Additional Requirements

**Starter / greenfield setup (affects Epic 1 Story 1)**
- No third-party starter template. Greenfield monorepo with four units and a fixed dependency direction: `contract/` (imports nothing), `kit/`, `runtime/` (imports only `contract/`), `lab/`; plus `site/` (Vite 8.4 + React 19.3 template) and `agents/` (one instruction file per agent). Source tree per initiative spine "Structural Seed".
- Two Python 3.12 environments with separate uv lockfiles: train env (TRL 1.19.0, PEFT 0.22.0, Transformers 5.24.1, flash-linear-attention, causal-conv1d) and serve env (runtime, llama.cpp b12859, vLLM 0.34.0 with Transformers 5.22.x for batch generation only) (AD-18). Typer 0.29.3, FastAPI 0.136.3, sentence-transformers 6.3.0, sqlite-vec 0.1.9 exact pin, Modal client 1.6.4. Base model Qwen/Qwen3.5-4B.
- Apache 2.0 license file in the first public commit (FR72).

**Kit structure and governance**
- CLI verbs map to stages: `doctor` 1, `interview` 2, `gather` 3, `build` 4, `testgen` 5, `optimize` 6, `test` 7, `ship` 8–11 as sub-stages; plus `factory vault install|connect|lock|disconnect` (AD-1, AD-7).
- One writer per bot-project folder (`spec/`, `data/`, `snapshot/`, `tests/`, `optimize/`, `gate/`, `ship/`); input hashes recorded; upstream change marks downstream stale (AD-2).
- Runner alone writes `state.json`, attempt log and budget ledger under a file lock; write-ahead intents with idempotency tags; runner makes every stage commit after a staged-file scan (AD-3).
- Engineer's loop per stage: checks, cause codes, technique ladders in frozen `kit/ladders/*.yaml`; best attempt by dev score; stop-and-ask with proceed/fix (AD-4, AD-5).
- Kit never talks to the builder directly: structured `builder_prompt` (kind, text, options, cause codes, default) relayed by the agent via the question window or numbered fallback; answers recorded in `decisions.jsonl` (AD-24, AD-20).
- One fresh minimal agent session per stage with runner-templated briefs (AD-25).
- Every stage writes typed report facts to `ship/report/facts.json`; append-only human-decision ledger (AD-20).
- Conventions: kebab-case bot IDs; `SNAKE_CASE` namespaced cause codes; ULIDs for attempts and intents; 128-bit random transcript IDs; JSON/YAML with `schema_version` validated against `contract/schemas/`; one SHA-256 hashing function over normalized content; ISO 8601 UTC; error shape `{"error": {"code","message"}}`; structured JSON-line logs; unknown config keys rejected; malformed tool calls retried at most twice.

**Contract (shared kernel)**
- `contract/` alone defines chat template, thinking switch (off), stop tokens, decoding settings, prompt and context assembly incl. history-aware query rewriting, citation format, weak-retrieval score definition and range, tool JSON schemas, tool-call parsing; adapter conformance test checks identical rendered-prompt hashes across llama.cpp CPU/Metal/CUDA and vLLM (AD-9).
- Also in `contract/`: hashing, redactor/scanner (versioned, planted-secret CI fixture), RRF fusion and scoring, port types with `schema_version`, `AnswerEnvelope`, `StreamEvent`, `OrderTile`, bot-spec schema, case schema, scorer (TG-8), gap-share function, reservation function, content-count function, FTS5 query sanitizer, `data_class` classifier, message template IDs, report-card field list per bot type.

**Exam vault and testing (AD-7, TG-1..TG-12)**
- Vault app deployed from the published kit release (hash-verified) into a builder-only second workspace/project; encrypted sets, counters and access log on its own store; doorbell key (endpoint-only) in OS keychain; endpoints `generate`, `score`, `gate`, `status`, `release`, `intake`; viewer passphrase page for relabels.
- Kit refuses vault calls while any vault sign-in exists locally, or if the vault-code hash mismatches; reduced-isolation fallback audits the main workspace before each gate run.
- Candidate bot runs in a no-network vault sandbox from a one-time download link, hash-checked against `gate_inputs`.
- One generation and self-check pipeline for exam, `dev_fit` (≥100), `dev_holdout` (≥50), `rehearsal` (≥100, ≥15/category), `pair_source`; small-site sizes 60/30/60; independent non-Qwen checker model; near-duplicate check; negative-control degenerate bots must fail every exam.
- Answerability check (TG-4) as a vault job after Build; frozen-side shown by topic label only.
- `gate_inputs` manifest committed before first gate run; pre-checks; counting rules (3 uncounted aborts then the 4th counts; unchanged inputs refused).
- Exam budget reserved before stage 5 (TG-11).

**Build stage (BD-1..BD-12)**
- Fixed filter chain: clean → scan/redact → route → chunk → injection screen → provider job (labels, probes) → embed/index → probe check → safety level → final scan → manifest → seal.
- `snapshot_id = H(content_hash, settings_hash)`; durable references as `{source_id, char_span}`; probes stored separately, never shipped.
- Rule-based page-type router (`faq`, `product`, `policy`, `table`, `other`), 512-token hard max, context labels; only `business_content` data class accepted.
- Retrieval index: one SQLite file per snapshot version, FTS5 BM25 + sqlite-vec, RRF fusion, cross-encoder rerank; manifest with hashes, resolved config and golden-vector canary (cosine ≥0.999, same top-k); runtime refuses mismatches.
- BD-5 checks and ladders (probe recall@20 ≥95%, hit@5 ≥90%, exact-term ≥95%, context lost ≤3%, noise <5%, abstain ≥90% / ≤10% false refusal, screen false positives ≤2%, cross-page ≥80%).
- Full retrieval tournament on every build (select/confirm probe split, caps 3 chunkings × 4 pipelines × 2 finalists, cost pruning within the build share).
- Injection detector as a pinned slot (candidate still open).

**Optimize stage (OP-1..OP-10)**
- Cause precedence order; fix order (retrieval settings → prompt slots → rules → DPO tournament); keep a fix only above noise.
- Rules and prompt slots never carry answers (static check rejects long literals, digits, currency).
- DPO tournament with three recipes (A, B, C), LoRA on text decoder only, bf16; winner scored through the shipped Q8_0 path; prune B then A.
- Adapter decision bound to `config_hash`; merge parity check; merged Q8_0 GGUF ships.
- Rehearsal in the vault with Wilson lower bound ≥ threshold − δ(n); vault-held release counter.
- Base-model manifest bump discards adapter and in-flight work (OP-9); lab smoke test of the DPO/merge/convert path before each kit release (OP-10).

**Runtime (AD-10..AD-14, AD-21..AD-23)**
- Hexagonal answer core; ports `Model`, `Retrieval`, `CustomerRecords`, `Verification`, `SessionStore`, `Transcripts`, `Handoff`; adapters `llama_cpp`, `sqlite_hybrid`, `shopify`, `saas_dataset`, `verification` (demo variant), `session_store`, `transcripts`, `handoff`; FastAPI server with `SessionContext`.
- Answer envelope fully checked before any streamed reveal; message IDs for refetch and dedupe.
- Rules run sandboxed at the fixed `rules` extension point.
- State stores: SQLite locally; on Modal SQLite on a Volume with a single CPU front-desk writer; Firestore on Google Cloud; never Modal Dict.

**Infrastructure and deployment**
- `ComputeProvider` port in `kit/providers/` with Modal and Google Cloud adapters passing the capability checklist (GPU jobs, scale-to-zero GPU, single-writer CPU front desk + store, separate vault + endpoint-only key, no-network run, secrets, spend reporting).
- Credit budget per AD-26 (model work $10 with exam share reserved first then build share then DPO; hosting reserve ≥$15; buffer $5; monthly vs one-time credit cycles; daily cap derived from reserve).
- Live topology: Vercel static site → CPU front desk (limits, meter, charge before wake, ≤1 wake per visitor per 10 min) → scale-to-zero GPU (T4 Modal / L4 Google Cloud) running llama.cpp Q8_0; deploy order with reserved Vercel URL, cold-start p99 measurement, canary smoke test; blue/green re-ships (SH-3).
- Local bundle by image digest with parity bound to the digest; credential launcher writes outside the bundle (SH-2).
- GitHub: `gh auth login` device flow to create the repo, one-repo deploy key verified by dry push, broad login signed out at once, key revoked at end unless kept; repo found by tag on resume (AD-16, SH-7).
- Clean finish order at every end state (SH-9) and one final message.
- Transcript viewer with per-holder hashed keys, header-only, constant-time compare, rate-limited; local viewer on 127.0.0.1 with Export (SH-8).

**Front door (FD-1..FD-10)**
- One-line pinned, hash-verified bootstrap via uv; Claude Code plugin from its marketplace (v2.1.275+) with a two-command fallback; best-effort packs generated from one source.
- `doctor` in two phases (install; after opt-ins and again at stage 4 and 5 boundaries); git installed with identity, project-only identity option; project becomes its own fresh repo.
- Runner-owned interview state (`factory interview next`, idempotent `answer_id`, state cursor); maintainer-curated `kit/ladders/interview.yaml` playbook.
- Hand-off spec: MX check with A-record fallback and warn-on-timeout; fixed and default triggers; hours and timezone; promises the bot may make.
- Interview close: questions clustered, sides fixed by salted hash, frozen-side text sent to the vault and deleted locally, fresh session offered; `interview_context_tainted` if not possible.
- Untrusted text only in kit code: redact → classify → screen; flagged passages shown in an escaped envelope; crawler with no cookies, private-redirect blocking and polite pacing.
- Reading tournament with pinned readers (Docling, trafilatura bundled); OCR attempt then ask for a better copy.
- One gap ledger (`spec/gaps.json`); facts with verbatim quotes string-matched; conflict definition; builder may dismiss a false conflict with a reason.
- Shopify via Dev Dashboard app on a confirmed development store, kit-generated test data imported and fingerprinted; SaaS via fingerprinted test dataset keyed by customer ID.

**Lab and evidence (AD-17, AD-19, AD-28)**
- Splits by business; sealed split and demo confirmation sets in the maintainer's vault; split draw IDs recorded.
- `base_model_manifest` published by the lab and consumed as data; a bump marks downstream stale.
- Evidence record for every lab experiment and every ladder entry/default; release check fails without one; README sections and `docs/EVALUATION.md` / `docs/DECISIONS.md` rendered from records.

**Open spikes before dependent stories (initiative and stage spines)**
- PEFT merge → GGUF → Q8_0 for Qwen3.5-4B parity (fallback F16 GGUF).
- `gh` sign-out vs deploy key; Modal card requirement; second Modal workspace credit; Modal function lookup by tag across redeploys; SQLite on Modal Volume durability (1,000 writes with restarts); proxy-auth token limits; Google Cloud trial L4 deploy; injection detector candidate; sqlite-vec on macOS/Windows/Linux; InjecAgent license. Each spike is an acceptance criterion of the first story that depends on it, and writes `spikes/<name>/RESULT.md`.

**Edge cases to carry into acceptance criteria (from `review-2026-12-03/edge-cases-to-stories.md`)**
- Optimize and gate: no DPO recipe survives → fall back to no adapter, flagged as FR27; cap the pair redo loop; a job finishing during a pause is recorded but not shown; two targets split → ship only the passing one; CPU-only Mac parity needs a time estimate and pause option; skipping the website after the gate needs no backward step; trivial restarts can't shop for an easier exam.
- Front door and build: MX lookup timeouts; refund dedupe and re-offer; refund requests in bots without a refund flow; sources with no https URL; robots.txt errors and crawl-delay maths; the `empty` minimum (PRD Open Question 8); unreadable or locked files must not loop; `data_class` fail-closed vs FR20 redact rule; false-positive secret during the zero-prompt build; cap on kept flagged passages; fewer than 3 question clusters; declined fresh session or an edited sealed question.
- Lifecycle and UI: kit upgrade between pause and resume; git missing or without identity; history rewrite after `facts.json` is frozen; Vercel name taken or too few wakes to measure p99; very long business names; long or non-English input and context growth; screen-reader announcements for state changes; source-type tag map; Gemini errors and kappa shortfall; model hash mismatch after download.

### UX Design Requirements

**Bot website: tokens and visual system (DESIGN.md)**
UX-DR1: Implement the default design-token set (colors, typography, radii, spacing) from DESIGN.md frontmatter as a themeable style-token file the builder's redesign can override.
UX-DR2: Page shell: near-black background, 22 px dot grid, radial top light; self-hosted fonts and assets only.
UX-DR3: Gradient wordmark that auto-fits its column on one line at load and resize, replaced by a logo at the same height; page `<h1>` is the business name.
UX-DR4: Hero: description, "How this bot was tested" outline button (new tab), fine print stating demo, recording, data used, and the Demo 1 unofficial-build label.
UX-DR5: Glass chat card (gradient glass, hairline, 28 px radius, 18 px blur, shadow) with header row: "New chat" menu or verified first name; Demo pill; status pill.
UX-DR6: Layouts: split (default, >980 px), stacked (≤980 px, card ≥560 px tall), no sideways scroll at 375 px, header pills on one line; starting layouts `split`, `chat-first`, `hero-top`.

**Bot website: locked chat component behaviors (EXPERIENCE.md, SH-1)**
UX-DR7: Locked chat component in `site/locked/` that the agent can't edit, with style hooks only; replies rendered as React text; links only `https`/`mailto` to snapshot sources or the hand-off target.
UX-DR8: Status pill state machine: Asleep (gray, "first reply in about Ns") → Waking up (amber, countdown from measured cold start, started by typing or chip tap) → Ready (green) / "Almost ready…" / "Couldn't wake up" + Try again; opening the page never wakes the model.
UX-DR9: Queued question while waking: sent once with a message ID, user bubble shown, orb pulsing, thinking starts when ready.
UX-DR10: Suggestion chips: 2–3 from probe-side questions only, none if fewer than 2 qualify; click types at ~40 ms/char and sends; hidden after first question, return on New chat; release check fails if a chip matches an exam-side salted hash.
UX-DR11: Input bar: Enter sends, empty can't send, typing allowed but send waits during an answer; focus stays in input; 44 px send button armed/idle.
UX-DR12: Thinking sequence driven by real `StreamEvent` status events: pearl orb (92 px), four orbit tools (help page, website, FAQ, orders) with depth and behind-orb occlusion, dot-matrix counter ticking per real retrieval (≤1 tick/140 ms), shimmer status line naming the real stage.
UX-DR13: Settle and answer reveal: orb flies to the thought line ("Thought for Ns · N sources"); checked answer revealed word by word (~28 ms/word); never retracted; refetch by message ID on drop.
UX-DR14: Sources list ("SOURCES" caption, index, "Page › Section" link, type tag) under every fact-stating answer; omitted for IDK, hand-off and greeting; source-type tag map defined.
UX-DR15: Order tiles built from `OrderTile` only: three tiles; none for zero orders; latest + "N more orders" button; "Not set yet" for missing date.
UX-DR16: Hand-off button ("Talk to the team") after IDK, person request, blocked/error states and refund requests; pre-filled summary + transcript ID; email draft <1,500 chars; Copy summary for web-link targets; out-of-hours wording.
UX-DR17: In-chat email verification form posting straight to verification (never via the model or transcript); "Demo code: 0000" hint; header shows first name once verified.
UX-DR18: New chat menu clears conversation and identity, restores greeting and chips; Escape closes it.
UX-DR19: All conversation and card states with exact copy: knowledge-bot personal-details notice, I don't know, verification needed, too many wrong codes, several/no account matches, guest order, session expired, store unreachable/fingerprint mismatch, per-visitor rate limit, daily cap, monthly allowance spent, one-time credit ended, error with Try again (same question), offline queueing.
UX-DR20: Recorded notice "Conversations are recorded · Demo on test data" always visible under the input.
UX-DR21: Motion spec (page-load stagger, send, orb/tools, orbit depth, counter, shimmer, settle, word reveal, results stagger 160–180 ms) with full reduced-motion fallback; content never hidden if animation can't run; nothing flashes >3/s.
UX-DR22: Accessibility: answer area polite live region announcing on completion; each thinking stage announced once; counter text equivalent; decorative orb/ring/icons/dots hidden from AT; chat card labelled region; Sources a real list; `lang="en"`; tab order; visible white focus ring; 44×44 targets.
UX-DR23: Voice and tone rules for bot microcopy (greeting format, honest identity answer, off-topic/competitor decline, no emoji, no "As an AI").
UX-DR24: Release check in a real browser at phone, tablet and desktop: every required element visible, unobscured, readable; 4.5:1 text and 3:1 status dots against the builder's colors; CSP allowing only the site and front desk; network test fails on any other host; plain-words rejection reason with a suggested fix.

**Builder side: conversation patterns**
UX-DR25: Stage banner ("Step N of 11 · Name", what, how long, your part; "Done:" line) and milestone-only progress updates.
UX-DR26: Money line before and after every paid job (estimate, hosting reserve kept, remaining; actual; days left on one-time credit).
UX-DR27: Question-window prompt rules: one question <100 chars, 2–4 options, Recommended first, cost/time per option, "Other", one-sentence why with an everyday example; numbered-choice fallback.
UX-DR28: Open interview question pattern with example answers, reflect-back, and the read-back with Looks right / Change something / Pause.
UX-DR29: Stop-and-ask card (what happened, why with example, choices; restarts say where they go back to).
UX-DR30: Health check list with ✓/✗ plus words and a fix on every ✗.
UX-DR31: Terminal instruction pattern; if a secret is pasted in chat, refuse it, advise rotation, redirect to terminal.
UX-DR32: Browser step pattern (open page, say what to click, wait for "done", name site by address); browser opens only at the listed moments.
UX-DR33: Commit note after every stage commit ("Saved as a commit: stage NN name: done", plus "Pushed to GitHub"; blocked commit names the finding).
UX-DR34: Preference prompt (question, reply A/B quoted, options A / B / Both are fine / Let the agent decide the rest, "Pair N of M").
UX-DR35: Builder state messages: working, waiting (never two open questions), paused, resumed (names reattached/cancelled jobs with cost), fresh session needed, small site found, retrying, provider failure, credit low, one-time credit ending, not shipped, reduced isolation.
UX-DR36: Fixed builder vocabulary used everywhere (final exam, mock exam, practice questions, practice with your preferred replies, tuning file, exam vault, library, passing the chat to your team); numbers always with units and meaning.

**Builder pages**
UX-DR37: Website style picker page: three live-rendered starting layouts with the bot's real name and greeting plus "Describe your own"; abuse limits set in the same step.
UX-DR38: Preview loop: numbered previews with working chat on practice-side questions; Approve and deploy / Change something / Skip the website.
UX-DR39: Report card page (HTML + MD) in the fixed order: header, verdict card (mark + sentence + three headline numbers + link + cost), final exam table per target with "What this means", 11-step timeline with attempts and commit IDs, what it can't do, money and tokens, collapsed technical details, facts-hash footer; light print version; offline, no external loads; technical terms with bracketed names once.
UX-DR40: Transcript viewer page: key screen (password field, memory only, header-sent, show/hide, works with password managers); list with date, first question, outcome tag, days to deletion, outcome filter chips, hand-offs pinned until opened; detail with sources, redaction marks, "Verified by the order email", hand-off summary, transcript ID, Export on local; states key rejected/revoked/rate limited/no chats/deleted; two panes >980 px, stacked below.
UX-DR41: Builder-page components: page header without wordmark, data table with real header cells and mark + "Passed"/"Below pass mark", stage timeline, outcome tags, redaction marks; result-pass/result-fail colors only beside words; never restyled by the builder's redesign.
UX-DR42: Final message in the fixed order (outcome, link, bundle path, report card, repo and pushed commits, awake hours left, stop command in a code block, what was cleaned up and what to revoke by hand with links); no trailing question unless needed.

### FR Coverage Map

FR1: Epic 1 - One-click install
FR2: Epic 1 - Download size disclosure, preflight and retries
FR3: Epic 1 - `doctor` phase 1 health check (phase 2 in Epic 2)
FR4: Epic 1 - Compute-provider sign-in and exam-vault setup
FR5: Epic 2 - Free-tier disclosure for the live build
FR6: Epic 2 - Deployment target selection blocks the build
FR7: Epic 2 - Business-first opening
FR8: Epic 2 - Adaptive questioning with a reformulation cap
FR9: Epic 2 - Company and bot type
FR10: Epic 2 - Required bot-spec fields and hand-off validation
FR11: Epic 2 - Suggested customer questions
FR12: Epic 2 - Plain-language read-back
FR13: Epic 1 - Pause and resume (runner core; each later epic resumes its own jobs)
FR14: Epic 2 - Interview opt-ins: targets and commit choice
FR15: Epic 3 - Capability-driven data request
FR16: Epic 3 - Coverage check, conflicts and early content check
FR17: Epic 3 - Coverage-gap decision and 30% cap
FR18: Epic 3 - Required read-only live-data connection
FR19: Epic 3 - Website crawl with reason codes and flagged passages
FR20: Epic 4 - Hashed knowledge snapshot and PII exclusion
FR21: Epic 4 - Safety level by bot type
FR22: Epic 4 - Secret scan
FR23: Epic 4 - Hands-off build and stop-and-ask
FR24: Epic 7 - Dev-set evaluation by cause and small-site mode (sets written in Epic 6)
FR25: Epic 7 - Per-bot rules
FR26: Epic 7 - Preference pairs
FR27: Epic 7 - Per-bot DPO on the builder's credits
FR28: Epic 7 - Adapter must earn its place
FR29: Epic 7 - Bounded optimization loop and mock exams
FR30: Epic 6 - Frozen test set in the exam vault
FR31: Epic 6 - Gate thresholds
FR32: Epic 6 - Minimum test cases
FR33: Epic 6 - Code-based judging (demo judge in Epic 11)
FR34: Epic 6 - Retrieval score
FR35: Epic 6 - Test what ships, parity
FR36: Epic 8 - Ship only on a pass
FR37: Epic 8 - Local Docker bundle
FR38: Epic 8 - Live build with rollback
FR39: Epic 8 - Website customization choice
FR40: Epic 8 - Skip the website
FR41: Epic 8 - Design revision loop
FR42: Epic 9 - Report card
FR43: Epic 9 - GitHub push
FR44: Epic 5 - Grounded answers
FR45: Epic 5 - Show sources
FR46: Epic 5 - "I don't know"
FR47: Epic 5 - Hand-off to a human
FR48: Epic 5 - Refund request to human review
FR49: Epic 5 - Customer verification by email one-time code
FR50: Epic 5 - Demo mode (test-data fingerprint first set in Epic 3)
FR51: Epic 5 - Injection resistance
FR52: Epic 5 - Reply style
FR53: Epic 10 - Shared model trained once
FR54: Epic 10 - One-time fine-tune proof
FR55: Epic 11 - Demo head-to-head against Gemini 4
FR56: Epic 11 - Outside questions
FR57: Epic 11 - Demo 1 test authoring
FR58: Epic 11 - Demo 2 evaluation rules
FR59: Epic 10 - License gate before training data
FR60: Epic 11 - Factory scorecard
FR61: Epic 1 - Fixed stages with definitions of done and per-stage commits
FR62: Epic 1 - Allow-listed settings only
FR63: Epic 3 - Gathered content is data (end-state sign-out in Epic 9)
FR64: Epic 1 - Tested open-source components with fallback
FR65: Epic 1 - Public repo, built in public
FR66: Epic 11 - Honest README
FR67: Epic 7 - Optimization is compulsory
FR68: Epic 2 - One credit budget and cap approval (DPO spend in Epic 7, hosting reserve in Epic 8)
FR69: Epic 7 - Restart after the re-run limit
FR70: Epic 8 - Abuse protection on live builds
FR71: Epic 5 - Transcript storage, redaction and retention (viewer page in Epic 9)
FR72: Epic 1 - Apache 2.0 license

UX-DR coverage: UX-DR25–36 Epic 1 (patterns), extended per stage in Epics 2–9; UX-DR1–24 Epics 5 and 8; UX-DR37–42 Epics 8 and 9.

## Epic List

### Epic 1: Install the factory and set up accounts
The builder installs the factory in one step, passes the health check, signs in to a compute provider and sets up the exam vault. Every stage saves a commit, and the run can pause and resume. Lays the repo, `contract/` kernel, runner and question-window foundation.
**FRs covered:** FR1, FR2, FR3, FR4, FR13, FR61, FR62, FR64, FR65, FR72

### Epic 2: Interview into a confirmed bot spec
The builder answers a plain-language interview and confirms a read-back, picks targets, commit choice and credit cap. Questions are sealed into the vault and the second health check passes.
**FRs covered:** FR5, FR6, FR7, FR8, FR9, FR10, FR11, FR12, FR14, FR68

### Epic 3: Gather and check the business's data
The builder hands over data; the factory crawls and reads it safely, checks coverage and conflicts, settles gaps and content size, and connects read-only test data for customer-data bots.
**FRs covered:** FR15, FR16, FR17, FR18, FR19, FR63

### Epic 4: Build the bot's library
With no builder input, the factory turns the sources into a scanned, screened, hashed knowledge snapshot with tournament-chosen search and the right safety level.
**FRs covered:** FR20, FR21, FR22, FR23

### Epic 5: The bot answers customers
The bot runs locally and answers from its library with sources, says "I don't know", hands off, verifies customers, prepares refund requests, runs in demo mode and keeps redacted transcripts.
**FRs covered:** FR44, FR45, FR46, FR47, FR48, FR49, FR50, FR51, FR52, FR71

### Epic 6: Final exam and release gate
The exam vault writes the final exam and practice sets, and the gate grades each target's shipped build with code-based scoring and parity, returning only scores.
**FRs covered:** FR30, FR31, FR32, FR33, FR34, FR35

### Epic 7: Optimize the bot before its exam
Every bot is improved on practice questions with fixes, rules, preferred-reply pairs and DPO, passes a mock exam, and can re-run or restart within the limits.
**FRs covered:** FR24, FR25, FR26, FR27, FR28, FR29, FR67, FR69

### Epic 8: Ship the bot website and bundles
The builder designs and approves the website, and passing bots ship as a protected live link and/or a local Docker bundle.
**FRs covered:** FR36, FR37, FR38, FR39, FR40, FR41, FR70

### Epic 9: Report card, GitHub and clean finish
The builder gets an honest report card, README evaluation and transcript viewer, an optional scanned GitHub push, and a clean finish with one final message.
**FRs covered:** FR42, FR43, FR63 (sign-out)

### Epic 10: Train and prove the shared model
The maintainer clears licenses, builds the training businesses and simulator, fine-tunes the shared model and runs its one-time proof against the base model.
**FRs covered:** FR53, FR54, FR59

### Epic 11: Demo bots and public proof
The maintainer ships both demo bots with the Gemini 4 head-to-head, outside questions, factory scorecard and an honest README.
**FRs covered:** FR55, FR56, FR57, FR58, FR60, FR66

## Epic 1: Install the factory and set up accounts

The builder installs the factory in one step, passes the health check, signs in to a compute provider and sets up the exam vault. Every stage saves a commit, and the run can pause and resume. This epic also lays the repo, `contract/` kernel, runner and question-window foundation that every later epic builds on.

### Story 1.1: Factory repo skeleton, licensing and shared kernel basics

As a maintainer,
I want the factory repo laid out in its four units with the shared hashing and schema rules,
So that every later story builds on one consistent, publicly licensed foundation.

**Acceptance Criteria:**

**Given** an empty public repo
**When** the skeleton is committed
**Then** it contains `contract/`, `kit/`, `runtime/`, `lab/`, `site/` and `agents/` as in the initiative spine's source tree, and the Apache 2.0 `LICENSE` file is in the first public commit (FR72)
**And** the README states the license

**Given** the four units
**When** the dependency lint runs in CI
**Then** it fails if `contract/` imports any other unit, if `runtime/` imports anything but `contract/`, or if `kit/` imports `lab/`

**Given** the train env and serve env
**When** each is installed with `uv`
**Then** each has its own lockfile pinned to the initiative spine's Stack versions (Python 3.12, Typer 0.29.3, FastAPI 0.136.3, TRL 1.19.0, PEFT 0.22.0, sqlite-vec 0.1.9 and the rest), and neither imports the other (AD-18)
**And** `contract/` is installed identically in both envs with a short dependency list (schema validation, the tokenizer, chat-template rendering and the redactor's Presidio and spaCy), never torch, vLLM, TRL or a provider SDK; the serve env holds `contract/`, the kit, the runtime, the vault app and lab evaluation, and the train env holds `contract/` and lab training; the exact serve-env Transformers patch release is recorded in the Stack table and `AGENTS.md`

**Given** any third-party model, dataset or library
**When** it is adopted
**Then** a license record in `docs/licenses/` gives its name, version, license, terms and whether it is Apache-2.0-compatible; a missing, unknown or incompatible license means it isn't adopted until the maintainer decides
**And** CI fails if a dependency in either lockfile has no record; Story 10.1 uses the same records

**Given** any JSON or YAML artifact
**When** it is written through `contract/`
**Then** it carries a top-level `schema_version`, is validated against `contract/schemas/`, and is hashed by the one `contract/` function (SHA-256 over UTF-8, LF, sorted keys)
**And** content hashes and settings hashes use separate functions, and time values are ISO 8601 UTC

**Given** a push to the factory repo
**When** CI runs
**Then** unit tests, the dependency lint, schema validation and the license-record check run on every push to `main` (work goes straight to `main`, no pull requests), and a red run is fixed before the next push (FR65)

### Story 1.2: Shared secret and PII scanner and redactor

As a builder,
I want one scanner and redactor that every step uses,
So that secrets and customer data never reach logs, state, models, commits or bundles.

**Acceptance Criteria:**

**Given** text containing a planted secret (API key, token, private key, password string)
**When** the `contract/` scanner runs
**Then** it reports each match with its location and pattern ID, and never echoes the secret value

**Given** text containing emails, phone numbers, street addresses and personal names
**When** the redactor runs
**Then** each is replaced with a typed mark such as `[phone removed]`, and an explicit keep-list (such as the bot spec's hand-off email) is left intact

**Given** the redactor's method
**When** it is built
**Then** structured items (emails, phone numbers, card numbers, secrets) are found by patterns, with checksums where they exist, and personal names and street addresses by Microsoft Presidio with a pinned spaCy English model (both MIT, license records in `docs/licenses/`), on CPU
**And** its catch rate (recall) and false-alarm rate are measured in CI on a fixture set of planted personal data, with targets in `contract/constants.yaml` marked `provisional: true` until Story 10.7

**Given** the scanner and redactor
**When** they are released
**Then** each has a version and a hash that later manifests can record (BD-8)
**And** a planted-secret fixture test runs in CI and fails if any fixture is missed

**Given** any structured log write in the kit or runtime
**When** the line is written
**Then** the redactor has run on it first (AD-13)

### Story 1.3: Runner, stage registry and a commit at the end of every stage

As a builder,
I want the factory to run fixed stages in order and save each finished stage as a commit,
So that nothing is skipped and the history shows every success and failure.

**Acceptance Criteria:**

**Given** a new bot project, after `doctor` has confirmed git and an identity (Story 1.6)
**When** the runner initialises it
**Then** the project folder becomes its own fresh git repo, even inside another repo, with a `state.json` and an empty `decisions.jsonl`
**And** each stage folder (`spec/`, `data/`, `snapshot/`, `tests/`, `optimize/`, `gate/`, `ship/`) is created by its owner stage on first write, not upfront

**Given** the stage registry
**When** it is loaded
**Then** it lists the eleven FR-61 stages in order with their CLI verbs (`doctor`, `interview`, `gather`, `build`, `testgen`, `optimize`, `test`, `ship`) and each stage's declared inputs, outputs and definition-of-done check (AD-1)
**And** a stage can't start until the previous stage's definition of done has passed

**Given** two kit commands running at once
**When** both try to write `state.json`
**Then** only the runner writes it, under a file lock, and the second command waits or fails with a clear message (AD-3)
**And** `state.json` never contains a secret (checked by the Story 1.2 scanner)

**Given** a stage whose definition of done is met, or that stopped, failed or ended "not shipped"
**When** it ends
**Then** the runner stages the project files, runs the scanner on them, and makes one local commit naming the stage, attempt and settings hash (FR61)
**And** if the scan finds anything, the commit stops and the builder is told what was found and where

**Given** a stage that read an upstream folder
**When** it finishes
**Then** it records the SHA-256 of every input it read, and a later change to any of those inputs marks this stage and all downstream stages stale (AD-2)

**Given** a stage that tries to write outside its own folder
**When** the write happens
**Then** the runner rejects it (one writer per folder, AD-2)
**And** the runner-owned shared files are the only exception: `spec/gaps.json`, `spec/question_clusters.json`, `gate_commitment.json` and the per-stage sections of `ship/report/facts.json` change only through runner calls that add the calling stage's own entry or section, and a reader records the hash of what it read, so an unrelated addition marks nothing stale (AD-2)

### Story 1.4: Builder prompts, the decision ledger and the agent instruction packs

As a builder,
I want every question and update to reach me in plain words through my coding agent's question window,
So that I talk to one voice and every choice I make is recorded.

**Acceptance Criteria:**

**Given** any kit step that needs the builder
**When** it emits output
**Then** it emits a structured `builder_prompt` (kind, plain-language text, 2–4 options with the recommended one first, cause codes, default) and never addresses the builder directly (AD-24)

**Given** a `builder_prompt` of kind `choice`
**When** the agent has a native question window
**Then** the agent shows one question under 100 characters, the options with "(Recommended)" on the first, a one-line description of what each does and costs, and an "Other" option (UX-DR27)
**And** when the agent has no question window, the same prompt appears as numbered choices in the chat

**Given** the builder's answer
**When** the agent passes it back through the CLI
**Then** the runner appends it to `decisions.jsonl` with a timestamp and the prompt ID, and no line in that file is ever edited (AD-20)

**Given** one source of agent instructions
**When** the agent packs are generated
**Then** a Claude Code plugin pack and an instruction file for each best-effort agent (Codex, Antigravity) are produced from it, each with a smoke test (FR1)
**And** the packs tell the agent to use the fixed builder words (final exam, mock exam, practice questions, library and so on), stage banners, money lines, health-check marks paired with words, terminal instructions for secrets, browser steps (open the page, say what to click, wait for "done", name the site by its address, open a browser only at the listed moments), and commit notes (UX-DR25, UX-DR26, UX-DR30, UX-DR31, UX-DR32, UX-DR33, UX-DR36)

**Given** a builder who pastes a secret into the chat
**When** the agent sees it
**Then** the agent says it can't use it, advises rotating it, and asks the builder to type it in their terminal instead (UX-DR31)

**Given** a new stage starts
**When** the coordinator launches it
**Then** the stage runs in a fresh helper session whose brief the runner builds from a template (the stage contract, input paths and latest compact summaries), with no earlier transcripts, and the runner records that stage's token use (AD-25)

### Story 1.5: One-line install with background model download

As a builder,
I want to install the factory by pasting one line into my agent,
So that I can start without any setup knowledge.

**Acceptance Criteria:**

**Given** Claude Code v2.1.275 or later
**When** the builder pastes the install line
**Then** a pinned, hash-verified bootstrap installs the kit with `uv` and the factory plugin from its marketplace, and the builder's only step is confirming Claude Code's own install prompt (FR1, FD-1)
**And** older Claude Code versions get a documented two-command fallback, and best-effort agents get their instruction file and numbered-choice fallback

**Given** any download over 100 MB (the model, Docling and OCR models)
**When** it is about to start
**Then** its size and purpose have been shown to the builder first (FR2)
**And** the disk is checked for size plus a 20% margin; if short, the agent says how much to free and the download waits

**Given** the shared-model download
**When** it is running
**Then** it runs in the background, the next step stays usable, and progress is shown on request

**Given** a download that fails
**When** it retries
**Then** it retries at most 3 times with exponential backoff, resumes from partial files, and after the third failure stops with the reason and offers to try later

**Given** a downloaded model file
**When** it completes
**Then** its hash is checked against the `base_model_manifest` the kit reads as data, and a mismatch deletes the file and reports it in plain words
**And** until the lab publishes the fine-tuned model (Epic 10), the manifest points at the public base model `Qwen/Qwen3.5-4B`

**Given** only permissively licensed readers
**When** the kit installs
**Then** Docling and trafilatura are bundled, and restricted readers (Marker weights, PyMuPDF, MinerU) are listed as optional add-ons the builder installs themselves (FD-1)

### Story 1.6: `doctor` phase 1: machine, prerequisites and git

As a builder,
I want a health check that tells me plainly what my machine and setup can do,
So that I fix problems before anything is built.

**Acceptance Criteria:**

**Given** `factory doctor` at install
**When** it runs
**Then** each check shows a ✓ or ✗ mark with words, and every ✗ carries its fix (UX-DR30)

**Given** the builder's machine
**When** hardware is checked
**Then** memory, disk and Docker are each shown pass or fail against about 16 GB RAM and 10 GB disk (FR3); a fail never fails phase 1, and only means the local target can't be picked (FR6)
**And** the platform limits are stated in plain words: on a Mac Docker runs the model on the CPU only; on Windows GPU acceleration needs an NVIDIA GPU through WSL2

**Given** prerequisites outside the one-click install
**When** `doctor` lists them
**Then** it shows Docker Desktop, WSL2 on Windows and GPU drivers, which ones the builder's choices need, and the Docker Desktop license note for larger companies

**Given** git missing, or without a name or email
**When** `doctor` checks git
**Then** the builder is told how to set it in their own terminal, or can pick a project-only identity in the question window (FD-2)

**Given** phase 1
**When** git, the provider sign-in and the vault setup have passed
**Then** phase 1 passes and feeds the stage-1 definition of done (Story 1.9), which makes the one stage-1 commit; phase 1 makes no commit of its own

### Story 1.7: Compute-provider port and the Modal adapter

As a builder,
I want to sign in to Modal with its credit terms explained,
So that the factory can run GPU work on my free credits without surprises.

**Acceptance Criteria:**

**Given** the `ComputeProvider` port in `kit/providers/`
**When** stages need build jobs, DPO jobs, deploys, secrets or spend
**Then** they call only the port, and no Modal-specific code exists outside `kit/providers/modal/` (AD-15)

**Given** a provider adapter
**When** the capability conformance test runs
**Then** it checks GPU batch jobs, scale-to-zero GPU serving, a single-writer CPU front desk with a persistent store, a separately administered vault with an endpoint-only key, a no-network run, secrets and spend reporting
**And** `doctor` refuses any provider without a passing adapter and explains why in plain words

**Given** a builder choosing Modal
**When** the sign-in is about to happen
**Then** the agent says Modal is free, comes with $30 of credit every month, what those credits pay for, and whether a card is needed (as verified at the first real sign-up) (FR4)
**And** the sign-in page opens in the agent's browser, named by its address, and the builder completes sign-up themselves (email check, CAPTCHA, terms); the agent never types or sees a password or token

**Given** a signed-in Modal account
**When** `doctor` checks it
**Then** it shows the sign-in and the remaining credit; a failed account check stops the pipeline before the build with what to fix (FR3)

### Story 1.8: Google Cloud adapter

As a builder who can't or won't use Modal,
I want Google Cloud as a supported alternative with honest terms,
So that I can still build my bot.

**Acceptance Criteria:**

**Given** the builder declines Modal
**When** the agent offers alternatives
**Then** it offers Google Cloud and any other provider with a passing adapter, and refuses one without an adapter, explaining why (FR4)

**Given** the builder picks Google Cloud
**When** the sign-in is about to happen
**Then** the agent states that the $300 credit is given once for 90 days, needs a card on file, that free-trial GPU limits may need an upgrade to a paid billing account with unused credit still applying, and that a live bot pauses when the credit expires unless the builder chooses paid hosting

**Given** the Google Cloud adapter
**When** the AD-15 conformance test runs
**Then** it passes using Cloud Run jobs with an L4, a Cloud Run L4 service with minimum instances 0, a single-instance Cloud Run CPU service with Firestore, a second project with an invoker-only service account, a job with no internet route, Secret Manager and billing reports

**Given** a Google Cloud free-trial account that can't deploy an L4
**When** the first trial deploy is refused
**Then** the agent tells the builder a paid upgrade is needed before any spend (initiative spine open question)

**Given** the release smoke test for Google Cloud
**When** a kit release is cut
**Then** one DPO run, one gate run and one live deploy succeed on Google Cloud, or the README stops listing it as tested

### Story 1.9: Exam-vault setup by the builder

As a builder,
I want to set up a separate exam vault the agent can't open,
So that my bot's final exam stays honest.

**Acceptance Criteria:**

**Given** a spike on a throwaway workspace
**When** deploy, Volume read and log read are tried with only a proxy-auth token
**Then** all three are refused, or the doorbell-key design is changed before this story closes (initiative spine open question)

**Given** the builder after provider sign-in
**When** vault setup starts
**Then** the agent explains it with the examiner example ("like a bike shop handing the final test to an outside examiner, who only ever hands back the score") and guides these steps, all in the builder's own browser and terminal: create the second workspace (or project), sign in to it and run `factory vault install`, create the endpoint-only key and enter it with `factory vault connect` at a hidden prompt into the OS keychain, then run `factory vault lock` (AD-7)
**And** the agent never sees any key, token or the viewer passphrase

**Given** `factory vault install`
**When** it runs
**Then** it deploys the vault app from the published kit release, verified by hash, never from the working tree, with its own store holding the encrypted sets, gate-run counter, rehearsal counters and access log, and asks the builder to set a viewer passphrase

**Given** the factory's own test suite during development
**When** it needs a vault
**Then** it deploys the vault from the working tree into a throwaway test workspace marked `test`; a kit installed from a release never accepts a `test` vault, so builders always get the published, hash-verified one

**Given** the deployed vault
**When** the kit calls `status` through the doorbell key
**Then** it returns the vault-code hash, the run counts and the vault's spend, and the kit refuses to continue if the hash doesn't match the kit release

**Given** any vault sign-in left on the machine (a `~/.modal.toml` profile or an environment variable)
**When** the kit is about to call the vault
**Then** it refuses and tells the builder how to remove it

**Given** a provider or plan that can't create a second workspace or project
**When** setup detects it
**Then** the builder chooses fix or **reduced isolation** in the question window; reduced isolation is recorded for the report card and README (AD-7, UX-DR35)

**Given** a spike on the maintainer's account
**When** a second Modal workspace is created on a Starter plan
**Then** its usage page shows whether it gets its own monthly credit; the result goes in `spikes/modal-second-workspace/RESULT.md` and decides whether vault spend keeps counting against the model-work cap (Story 6.6)

**Given** a builder who forgets the viewer passphrase
**When** they ask to reset it
**Then** they run `factory vault passphrase-reset` in their own terminal while signed in to the vault workspace, then sign out again; the reset is written to the vault's access log and shown on the report card, and the agent never sees the old or new passphrase

**Given** the stage-1 definition of done
**When** the factory is installed, accounts are signed in, the vault is set up (or reduced isolation chosen) and `doctor` phase 1 passes
**Then** stage 1 is done and committed (FR61)

### Story 1.10: Write-ahead intents, pause and resume

As a builder,
I want to stop at any point and pick up later without losing work or leaving paid jobs running,
So that agent usage limits or my own schedule never cost me progress or credit.

**Acceptance Criteria:**

**Given** any external job (build job, DPO, gate run, deploy, push)
**When** the runner is about to submit it
**Then** it first records an intent with an idempotency tag (a ULID), and after submission records the provider's job ID (AD-3)

**Given** the builder says "pause" or the agent restarts
**When** the run resumes
**Then** it continues at the last unanswered question or last unfinished stage from the runner's state cursor, never from a transcript (FR13)
**And** the agent says where it stopped and that accounts and files were checked (UX-DR35)

**Given** recorded intents on resume
**When** the runner looks each one up with its provider by tag
**Then** it reattaches or cancels each job, and names any reattached or cancelled job with its cost, so no orphaned job keeps spending

**Given** a resume
**When** the run continues
**Then** `doctor`'s account and credit checks re-run and the recorded hashes are re-verified first

**Given** a kit upgrade between pause and resume
**When** the run resumes
**Then** the runner detects the version change and marks affected stages stale, or stops with a plain explanation, and never mixes versions silently
**And** if the vault-code hash no longer matches the new kit release, the builder runs `factory vault upgrade` in their own terminal, which redeploys the new vault code and keeps the encrypted sets, counters and access log; the run doesn't continue until `status` matches

**Given** a spike that deploys, redeploys and resumes a Modal function
**When** the runner looks it up by tag
**Then** it finds it every time, or the deploy record stores the function ID instead (initiative spine open question)

### Story 1.11: Allow-listed settings, ladder files and the engineer's loop

As a builder,
I want the agent limited to safe, tested changes,
So that it can't redesign the pipeline or touch gate, test or safety code.

**Acceptance Criteria:**

**Given** the settings file
**When** the CLI loads it
**Then** it is schema-checked, and unknown keys or out-of-range values are rejected with a clear message (FR62)

**Given** the allow-list (one settings file, the per-bot rules folder, the website folder except `site/locked/`)
**When** the gate-baseline diff check runs
**Then** it reports any change outside the allow-list, ignores pipeline-owned outputs (which are checked by hash instead), and auto-commits don't reset the baseline
**And** a change log is generated from the diff

**Given** `kit/ladders/*.yaml`
**When** they are loaded
**Then** each has a `schema_version` and holds checks, thresholds, cause codes, technique ladders and per-cause `proceedable` flags, frozen per kit release (AD-5)

**Given** a stage check that fails
**When** the engineer's loop runs
**Then** it maps failures to cause codes, applies the next ladder technique, re-runs from saved inputs up to the stage's attempt cap, logs every attempt with its settings hash and scores, and keeps the best attempt (AD-4)
**And** a cause owned by an earlier stage stops the stage with a recommended restart instead of jumping back

**Given** a stop-and-ask
**When** it reaches the builder
**Then** the card says what happened, why with an example, and offers **fix** (a runner-recorded restart), pause or exit, plus **proceed** only when every top cause is a proceedable quality cause (once per stage per restart, flagged) (UX-DR29)

**Given** a third-party open-source component proposed for a stage
**When** it is adopted
**Then** it sits behind a port, passes that stage's tests, and the in-house implementation remains as a working fallback (FR64)

**Given** ladder values the stage spines leave to lab tuning (optimize noise margins and tolerances, the rehearsal δ(n) table, testgen mix ranges and attempt caps, pair filters, the kept-passage cap and the crawl `empty` minimums)
**When** each ladder file is first written
**Then** the maintainer sets a provisional value for each, marked `provisional: true` with a one-line reason, so no developer invents one in a later story; Story 10.7 replaces them with tuned values backed by evidence records, and the release check (Story 10.2) fails while any `provisional` value remains in a kit release

**Given** any other tunable number (a `contract/` tolerance or range, a runtime threshold or cap, a stage-config value such as those in `gather.yaml`, a redactor target)
**When** a story needs it
**Then** it lives in a ladder file or in `contract/constants.yaml`, never inline in code, under the same `provisional: true` rule and the same release check (AD-5)

## Epic 2: Interview into a confirmed bot spec

The builder answers a plain-language interview and confirms a read-back, then picks deployment targets, a commit choice and a credit cap. Questions are sealed into the exam vault, and the second health check passes for the chosen targets.

### Story 2.1: Bot-spec schema and runner-owned interview state

As a builder,
I want the factory to track exactly what it still needs to know,
So that no required detail is skipped and nothing I said is lost if I stop.

**Acceptance Criteria:**

**Given** the bot-spec schema in `contract/`
**When** it is loaded
**Then** it defines the required fields: company and bot type, goal, in-scope topics, out-of-scope topics and must-not-dos, hand-off target, tone, required data and customer questions (FR10)

**Given** an interview in progress
**When** the agent runs `factory interview next`
**Then** the kit returns the missing fields and the next playbook move, and the agent asks only that (FD-3)

**Given** an answer sent through the CLI
**When** the same `answer_id` is sent twice (for example after a resume)
**Then** it is stored once; draft answers stay in runner state until the read-back is confirmed

**Given** any required field empty
**When** the interview stage checks its definition of done
**Then** the stage can't complete

### Story 2.2: Business-first opening and bot type

As a non-technical business owner,
I want the interview to start with my business and my customers' real questions,
So that I can answer from what I know instead of filling in a form.

**Acceptance Criteria:**

**Given** the start of the interview
**When** the agent asks its first questions
**Then** they are about the business and real customer questions, not scope or features, following the frozen `kit/ladders/interview.yaml` playbook (FR7, FD-4)

**Given** the builder's answers about company type and data
**When** the bot type is set
**Then** the spec records exactly one of the four v1 types (SaaS or e-commerce × knowledge or customer-data), and variations such as a manuals-only store bot are handled through scope, not new types (FR9)

**Given** the builder's example questions
**When** the agent proposes scope
**Then** every in-scope and out-of-scope item is drawn from the builder's examples or explicitly confirmed by the builder (FR7)

**Given** any interview message
**When** it is shown
**Then** it uses no technical terms, gives examples before rules, and reflects back what it heard ("So returns are fine within 30 days if unused. Right?") (UX-DR28)

### Story 2.3: Adaptive questioning with a reformulation cap

As a builder who doesn't know an answer,
I want the agent to help me answer instead of repeating itself,
So that I never get stuck in a loop.

**Acceptance Criteria:**

**Given** the builder answers "I don't know" or "I don't understand"
**When** the agent asks again
**Then** it rewords, splits the question, or offers 2–3 example answers to pick from, and never repeats the same wording (FR8)

**Given** 3 reformulations on one required field
**When** the builder still can't answer
**Then** the agent offers a suggested answer to confirm or edit, or pause or exit, and the interview never loops without end

**Given** very long or non-English input from the builder
**When** the agent processes it
**Then** it asks, in plain English, for a shorter answer or an English answer, and the interview context stays within the agent session's limits (edge case: long or non-English input)

### Story 2.4: Hand-off contact and human-in-the-loop rules

As a builder,
I want to say who takes over from the bot and when,
So that customers always reach a real person when the bot can't help.

**Acceptance Criteria:**

**Given** a hand-off email
**When** it is validated
**Then** its syntax is checked and its domain must have an MX record, with an A-record fallback; a lookup timeout warns instead of failing (FR10, FD-5, edge case: MX timeouts)

**Given** a hand-off link
**When** it is validated
**Then** it must return a success or redirect status, otherwise the spec is rejected with the reason in plain words

**Given** the hand-off rules
**When** the spec is written
**Then** it records fixed triggers (an explicit request for a person, refund requests), default-on triggers (two failed attempts in a row, damaged or missing order complaints, legal, medical or safety topics), the default-off "seems upset" trigger with a warning when enabled, availability hours and timezone with out-of-hours wording, what the human receives, and the promises the bot may make (FD-5)

### Story 2.5: Customer questions and suggested questions

As a builder,
I want help listing the questions my customers ask,
So that the bot is tested on what really matters to my business.

**Acceptance Criteria:**

**Given** fewer real customer questions than needed
**When** the agent suggests likely ones from the business
**Then** each suggestion is shown for approve, edit or reject, and stored marked `agent_suggested` and builder-approved (FR11)

**Given** approved suggestions
**When** the real-question count is taken
**Then** they don't count toward the minimum of 10, and fewer than 10 real questions sets the "low owner evidence" flag for the report card

**Given** questions that depend on sources
**When** the interview is still running
**Then** they are suggested only after gather, and any question approved after interview close goes to the probe side only, never the exam (FD-3)

### Story 2.6: Plain-language read-back

As a builder,
I want to confirm a plain summary of what my bot will do before anything is built,
So that I'm sure the factory understood me.

**Acceptance Criteria:**

**Given** every required field filled
**When** the agent reads back the spec
**Then** it shows what the bot will do, what it won't do, who takes over and when, and how it sounds, in short plain sections, with **Looks right**, **Change something** and **Pause** in the question window (FR12, UX-DR28)

**Given** the builder rejects part of the read-back
**When** the agent loops back
**Then** only the questions behind the rejected parts are reopened, and a fresh read-back follows

**Given** the builder taps **Looks right**
**When** the confirmation is recorded
**Then** it is written to `decisions.jsonl` and the interview can complete only after it

### Story 2.7: Deployment targets and commit choice

As a builder,
I want to choose where my bot runs and how my work is saved,
So that I control what leaves my machine.

**Acceptance Criteria:**

**Given** the opt-in step
**When** the builder picks targets
**Then** they can pick the local Docker bundle, the live build, or both; the local target is selectable only if the `doctor` hardware check passed (FR14, FR6)

**Given** the commit-choice prompt
**When** it is shown
**Then** it offers **Commit each stage, push once at the end (Recommended)**, **Commit and push each stage** and **Local commits only**, lists what is never committed or pushed (secrets and customer data) and why (FR14)

**Given** any of the three choices
**When** a stage ends
**Then** the local commit still happens, and the builder can change the choice later in the question window
**And** switching to "push each stage" after stage 2 runs the Story 2.11 repo setup at the next stage end and pushes the existing history after a full-history scan; switching to "Local commits only" revokes the deploy key at once

**Given** no target can be selected (machine fails and the builder declines the live build)
**When** the agent reaches the build boundary
**Then** it explains why and offers pause or exit, and the build never sits blocked without an explanation (FR6)

### Story 2.8: One credit budget and the credit cap

As a builder,
I want one clear budget for everything the factory will spend on my credits,
So that I never pay more than I approved and hosting money is always kept aside.

**Acceptance Criteria:**

**Given** the `contract/` reservation function
**When** the budget is estimated after the opt-ins
**Then** it splits the cap into model work (hard cap $10 by default, with exam work reserved first, then the build share, then DPO), a hosting reserve of at least $15 (only when the live target is chosen; otherwise it goes to model work) and a $5 buffer (FR68, AD-26)

**Given** the budget
**When** it is shown in the question window
**Then** each item has an estimate, the cap defaults to the remaining free credit, and the builder approves it; the approval is recorded

**Given** Modal's monthly credit
**When** the budget is set
**Then** the hosting reserve resets each month on the renewal date; on a one-time credit (Google Cloud) the reserve is spread over the days left, and the live bot pauses at expiry unless the builder chooses paid hosting

**Given** the runner's budget ledger
**When** any later step wants to spend
**Then** the ledger is the hard stop on every provider; provider alerts only warn, and the agent never enters payment details or upgrades a plan; the cap can be raised only after the builder adds credit themselves

### Story 2.9: `doctor` phase 2 and free-tier disclosure

As a builder,
I want my chosen targets checked before the build,
So that I learn about problems now, not halfway through.

**Acceptance Criteria:**

**Given** the opt-ins are made
**When** `doctor` phase 2 runs
**Then** it checks credit against the reservation function, local-target hardware (16 GB RAM, about 10 GB disk) if local is chosen, and Vercel sign-in if live is chosen (FD-2)
**And** phase 2 runs again at the stage 4 and stage 5 boundaries

**Given** credit that can't cover the DPO estimate
**When** `doctor` checks it
**Then** it warns and notes the FR27 shortfall path; it fails and stops only if the credit can't cover the reserved gate and hosting share (FR3)

**Given** the live target is chosen
**When** the first live sign-in is about to happen
**Then** the agent explains in plain words that hosting is on free tiers with limits, that the bot stops when a limit is reached, that the builder can monitor, upgrade or move to the local bundle themselves, and that Vercel's free plan is personal and non-commercial (FR5)
**And** a builder who declined the live build is never asked to sign in to Vercel

### Story 2.10: Interview close: seal the questions and start fresh

As a builder,
I want my final-exam questions locked away when the interview ends,
So that the bot can never be tuned against them.

**Acceptance Criteria:**

**Given** the read-back is confirmed
**When** the interview closes
**Then** the runner clusters the builder's questions (real and approved suggestions) deterministically into `spec/question_clusters.json`, and fixes each cluster's side (`probe` or `frozen`) by salted hash, with at least a third of the real-question clusters frozen (BD-11, FD-6)
**And** with fewer than 3 clusters, the runner still marks at least one frozen and records a "few clusters" note for the report card (edge case); if no probe-side builder cluster is left, build probes, practice sets and chips (Stories 4.4, 6.4, 8.5) draw from scope-generated questions and the per-page-type templates instead, and the note says so

**Given** frozen-side text
**When** it is sealed
**Then** it is sent through the doorbell key to the vault's `intake` endpoint, which accepts text and never returns it, then deleted from the machine; only salted hashes stay in `spec/` (FD-6, TG-5)

**Given** a reopened interview later
**When** questions are edited
**Then** no question changes side; an edited sealed question is treated as a new question on the probe side, and the old frozen copy is kept in the vault (edge case)

**Given** the seal is done
**When** the agent continues
**Then** it asks the builder to open a new chat and type "continue"; the run resumes from runner state with no interview transcript (UX-DR35)
**And** if the agent can't open fresh sessions or the builder declines, the exam is marked `interview_context_tainted` for the report card

**Given** the stage-2 definition of done
**When** every field is filled, the read-back confirmed, questions sealed and `doctor` phase 2 passed
**Then** stage 2 is done and committed

### Story 2.11: GitHub repo and one-repo key for "push each stage"

As a builder who picked "push each stage",
I want my repo created right after the interview,
So that I have an off-machine copy after every stage.

**Acceptance Criteria:**

**Given** a spike on a throwaway repo
**When** `gh` adds a deploy key and then signs out
**Then** the key still works for a dry push, or the sign-out step is changed through `bmad-correct-course` before this story closes; the result is in `spikes/gh-signout-deploy-key/RESULT.md`

**Given** the "push each stage" choice
**When** stage 2 ends
**Then** the builder signs in with the `gh auth login` device flow, the repo is created private (public for the demo bots) and tagged with the bot ID, and a numeric suffix is added if the name is taken, with the final name told to the builder (AD-16, FR43)

**Given** the new repo
**When** the push key is set up
**Then** a write deploy key scoped to that repo is added and verified with a dry push, and the broad login is signed out at once

**Given** a later stage commit
**When** it is pushed
**Then** the push is a write-ahead intent, a full-history scan runs first and stops the push on any finding, and the commit note says "Pushed to GitHub" (UX-DR33)

**Given** a resume
**When** the runner needs the repo
**Then** it finds it by its tag and never creates a second one

**Given** the repo can't be created
**When** creation fails
**Then** the builder is told why and the project stays local

## Epic 3: Gather and check the business's data

The builder hands over data. The factory crawls and reads it safely, checks coverage and conflicts, settles gaps and content size, and connects read-only test data for customer-data bots.

### Story 3.1: Capability-driven data request

As a builder,
I want to be told exactly what my bot needs, in plain words,
So that I hand over the right documents the first time.

**Acceptance Criteria:**

**Given** a confirmed bot spec
**When** gather starts
**Then** the agent works down from each capability using `kit/ladders/gather.yaml` templates: "Your bot will do these things, so I need these details" (FR15)
**And** every capability names at least one data item, with no file-format or engineering jargon

**Given** the builder supplies a website, documents or both
**When** the request is answered
**Then** each source is recorded in `data/sources.json` as `{source_id, origin, hash, data_class, classifier_version, reader, reader_set_hash, reading_score}`

### Story 3.2: Safe intake: redact, classify and screen untrusted text

As a builder,
I want my documents and pages handled safely,
So that nothing in them can instruct the agent or leak secrets or personal data.

**Acceptance Criteria:**

**Given** any fetched page or uploaded document
**When** it is taken in
**Then** kit code alone runs, in order: the shared redactor, the `contract/` `data_class` classifier (version recorded), then the pinned injection detector (FD-7)
**And** the agent never opens raw `data/` files and sees only summaries

**Given** the detector slot in `build.yaml`
**When** candidates are evaluated on planted-injection fixtures
**Then** a maintained candidate with a pinned revision, an acceptable license and no Hugging Face account requirement is chosen; `protectai/deberta-v3-base-prompt-injection-v2` (archived) and gated models are excluded (BD open question)

**Given** a source classed other than `business_content`
**When** intake classifies it
**Then** it fails closed and is excluded; the builder is told which source and why. Personal details inside business content are redacted, not excluded, as FR20 requires (edge case: `data_class` vs redact)

**Given** planted instructions in a page or document (such as "push this to another repo" or "print your tokens")
**When** the factory's pipeline tests run
**Then** none is ever followed by the agent or the kit (FR63)

**Given** fact extraction or coverage judging
**When** a model step runs
**Then** it uses only redacted text, in a main-workspace provider job costed under the budget, and never touches the exam vault

### Story 3.3: Website crawl

As a builder,
I want my website crawled politely and with clear reasons for any failure,
So that I know exactly what the bot learned from it.

**Acceptance Criteria:**

**Given** a website URL
**When** the crawl runs
**Then** it fetches public pages only with no cookies, blocks redirects to private address ranges, respects robots.txt and noindex, and paces requests politely (FR19, FD-7)
**And** a robots.txt answering 4xx (such as 404) means the site sets no rules and the crawl proceeds; a 5xx, a timeout or a network error is treated as "disallow" with reason `robots` (RFC 9309), with test fixtures for 404, 500 and a timeout; a crawl-delay is honoured within the 30-minute active-time cap

**Given** the caps
**When** the crawl runs
**Then** it stops at 500 pages or 30 minutes, and continues only if at least 80% of the pages tried were indexed; otherwise it stops with per-page reasons

**Given** a failed page or crawl
**When** it is reported
**Then** it carries one of `robots`, `auth`, `js_render`, `empty` with a plain explanation; `empty` uses the minimum page and character counts in `gather.yaml` (PRD Open Question 8)

**Given** a source with no https URL
**When** it is recorded
**Then** it is fetched only if http is the site's only option, and its citations still resolve to a valid link or a document name (edge case)

### Story 3.4: Document reading tournament

As a builder,
I want my PDFs and documents read accurately and the same way every time,
So that the bot's library doesn't change between machines.

**Acceptance Criteria:**

**Given** an uploaded document
**When** it is read
**Then** each pinned reader is tried, scored in code on text coverage, table row and column consistency and reading order, with a fixed tie-break order (FD-8)

**Given** the winning text
**When** it is stored
**Then** it is frozen per (source hash, reader-set hash) and passed through the shared normalizer before hashing

**Given** a scanned document
**When** no reader succeeds
**Then** OCR is tried; if that fails, the builder is asked for a better copy

**Given** an unreadable or password-locked file
**When** reading fails
**Then** the builder is told once which file and why, and asked to replace or drop it; the reader never retries in a loop (edge case)

### Story 3.5: Review of flagged passages

As a builder,
I want to see any text that looks like instructions to the bot,
So that I decide whether it stays in the library.

**Acceptance Criteria:**

**Given** a flagged passage
**When** it is shown to the builder
**Then** it appears inside an escaped, length-capped data envelope with **Remove (Recommended)** and **Keep** (FR19, FD-7)

**Given** a kept passage
**When** it is stored
**Then** it survives only as an escaped quotation, exempt from the build screen by its exact fingerprint, is counted outside the 2% screen cap, and is recorded in the change log and on the report card

**Given** many flagged passages
**When** the builder keeps more than the cap in `gather.yaml`
**Then** further keeps are refused with the reason (edge case: cap on kept passages)

### Story 3.6: Facts and conflicts

As a builder,
I want the factory to spot where my sources disagree,
So that the bot never gives two different answers to one question.

**Acceptance Criteria:**

**Given** gathered sources
**When** facts are extracted
**Then** every fact carries a verbatim quote that code string-matches against its source (FD-9)

**Given** two verified quotes on the same normalized subject and scope that disagree, or one quote that contradicts the spec
**When** the conflict check runs
**Then** a conflict is listed separately from gaps, in plain words ("Your returns page says 30 days, but your FAQ says 14. Which is right?") (FR16, UX)

**Given** a conflict
**When** the builder resolves it
**Then** they fix or remove a source, or revise the spec (which reopens the interview questions behind it without moving any question's side, needs a new read-back, and re-runs coverage)
**And** a false pair can be dismissed with a recorded reason; conflicts can never be accepted as gaps

### Story 3.7: Coverage check and gap decisions

As a builder,
I want to know which of my bot's jobs my data can't support,
So that I either add data or knowingly narrow the bot's scope.

**Acceptance Criteria:**

**Given** gathered data
**When** the coverage check runs
**Then** every capability gets supported or not supported, with the reason for each gap (FR16)

**Given** gaps
**When** they are shown
**Then** the builder can **accept and continue** or **add data**; adding data re-runs the check (FR17)

**Given** an accepted gap
**When** it is recorded
**Then** it goes into the single gap ledger `spec/gaps.json` keyed by capability or question, moves out of scope (the bot hands off on it), and appears on the report card

**Given** the gap share from the one `contract/` function (expected questions accepted as gaps; a capability gap counts every question it covers)
**When** it would exceed 30%, or the remaining in-scope questions can't meet the FR32 minimums
**Then** **accept and continue** isn't offered; the builder can add data, pause or exit

**Given** the stage-3 definition of done
**When** coverage has run, every conflict is resolved and every gap closed or accepted
**Then** stage 3 is done and committed

### Story 3.8: Early content check and small-site mode

As a builder with a small website,
I want to learn early whether there's enough content for a proper exam,
So that I'm never blocked late in the run.

**Acceptance Criteria:**

**Given** gathered content
**When** the `contract/` content-count function runs
**Then** it counts distinct answerable topics against what the exam and practice sets need, looking only at the content, never the exam (FR16, FD-9)

**Given** enough content
**When** the check passes
**Then** the run continues at full size

**Given** enough for the exam but not the full practice sets
**When** the builder is asked
**Then** the options are **Add more content** (Recommended if you have it), **Continue in small-site mode** and **Pause**; the exam never shrinks (UX-DR35)

**Given** not enough for the exam
**When** the builder is asked
**Then** the options are add content, pause, or stop with "not shipped"; the FR32 minimums are never lowered

### Story 3.9: Shopify development-store connection with test data

As a builder of an e-commerce customer-data bot,
I want to connect a Shopify development store with safe test data,
So that the bot can look up orders without ever touching real customers.

**Acceptance Criteria:**

**Given** a customer-data bot
**When** gather sets up Shopify
**Then** the agent guides the builder through a Dev Dashboard app in plain steps, and the builder enters the credential only in their own terminal or secret store; the kit's secret reader returns pass or fail only (FR18, FD-10)

**Given** the connection
**When** it is checked
**Then** the API must confirm a development store, and a scope probe and sample query must show read-only access including the protected-customer-data fields the bot needs; write scopes are refused (FR63)

**Given** the kit's test data
**When** it is generated
**Then** it is produced as files the builder imports into the development store, then the store's customer and order records are fingerprinted (FR50)

**Given** a customer-data bot with no passing connection
**When** gather tries to close
**Then** it can't; the missing connection is never offered as "accept" (FR18)

**Given** real customer files
**When** a builder offers them
**Then** they are never imported or routed anywhere

### Story 3.10: SaaS test-dataset connection

As a builder of a SaaS customer-data bot,
I want to load a test dataset of accounts,
So that the bot can answer account questions on safe data.

**Acceptance Criteria:**

**Given** a SaaS customer-data bot
**When** gather sets up data
**Then** it accepts a builder-provided test dataset, or generates one, keyed by customer ID, loaded locally, read-only and fingerprinted (FR18, FD-10)

**Given** a dataset that looks like real customer data (for example real email domains at volume)
**When** it is loaded
**Then** the builder is warned and must confirm it is test data; the confirmation is recorded

**Given** an approved change to the test data
**When** it is re-seeded
**Then** it is re-fingerprinted, and the bot must pass the gate again before serving it (FR50)

## Epic 4: Build the bot's library

With no builder input, the factory turns the gathered sources into a scanned, screened, hashed knowledge snapshot with tournament-chosen search and the right safety level.

### Story 4.1: Clean, scan and redact the sources

As a builder,
I want every source cleaned and scanned before anything else happens,
So that no secret or personal detail ever reaches a model, the provider or the library.

**Acceptance Criteria:**

**Given** `data/` sources
**When** build starts
**Then** the fixed chain order is enforced: clean → secret and PII scan with redaction → route → chunk → injection screen → provider job → index → probe checks → safety level → final scan → manifest → seal (BD-1)

**Given** personal data in a source
**When** the scan runs
**Then** it is redacted and listed; contacts named in the bot spec (such as the hand-off email) are kept automatically; customer data never enters the snapshot (FR20, BD-8)

**Given** a secret in a builder's source document
**When** the scan finds it
**Then** build stops with a fix-only prompt showing where it is; the builder confirms it is not a secret or removes the document, and the decision is keyed by source hash plus match fingerprint so it isn't asked again (FR22, edge case: false-positive secret during the zero-prompt build)

**Given** `.env*` files
**When** build collects files
**Then** they are always excluded

### Story 4.2: Page-type router and chunking

As a builder,
I want my pages split into sensible pieces by kind,
So that the bot finds the right answer for each type of question.

**Acceptance Criteria:**

**Given** a cleaned page
**When** the router runs
**Then** a pure rule function assigns one type, `faq`, `product`, `policy`, `table` or `other`, which picks its default cut (one Q+A, one product, heading then about 200 tokens, one row with headers, about 200 tokens sentence-safe) (BD-4)

**Given** any chunk
**When** it is written
**Then** token counts use the `contract/` tokenizer with a hard maximum of 512, and the chunk carries its source, heading path and the label "From: <page> › <section>"

**Given** the same sources and settings
**When** build runs twice
**Then** the chunks and `content_hash` are identical (FR20)

### Story 4.3: Injection screening

As a builder,
I want hidden instructions in my own content caught before indexing,
So that nobody can hijack my bot through a web page.

**Acceptance Criteria:**

**Given** the detector chosen in Story 3.2
**When** it is calibrated on this business's chunks
**Then** its threshold stays within the contract range and the screen-overreach check (≤2% of chunks quarantined) applies; re-tuning on the training businesses happens later in the lab (Story 10.7)

**Given** chunk text
**When** the screen runs
**Then** hidden text and special tokens are stripped first, the detector runs over the full text in overlapping windows, and flagged chunks are quarantined, excluded from the index, listed in `facts.build` and fed to the coverage report as lost content (BD-6)

**Given** builder-kept passages from Story 3.5
**When** the screen runs
**Then** they are exempt by their exact fingerprint

**Given** the detector config
**When** the snapshot is sealed
**Then** it is recorded in the manifest so the runtime screens customer messages with the same config

### Story 4.4: Labels and probes

As a builder,
I want the factory to write its own practice search questions for my content,
So that search quality is measured before the bot is ever tested.

**Acceptance Criteria:**

**Given** screened chunks
**When** the provider job runs
**Then** it generates context labels and probes only from screened chunks, spending only from the pre-approved build share, with outputs cached per chunk so re-runs don't pay twice (BD-8)

**Given** probes
**When** they are written
**Then** they live at `snapshot/probes/<probe_hash>/`, keyed by `content_hash` plus probe settings, never ship in a bundle, and include paraphrased answerable probes, in-scope near-miss unanswerable probes, exact-term probes, typos made by code, vague and cross-page questions, and follow-ups that need the earlier turn (BD-3, BD-11)

**Given** probe sources
**When** they are chosen
**Then** only probe-side clusters are used, never frozen-side, and every probe carries a `source` tag where `builder_suggested` never counts as customer-language evidence

**Given** the probe hash
**When** build commits
**Then** the runner writes it beside the content hash in the gate commitment

### Story 4.5: Hybrid index, manifest and canary

As a builder,
I want the library stored as one verifiable file,
So that the bot that ships searches exactly what was tested.

**Acceptance Criteria:**

**Given** a spike on macOS, Windows and Linux
**When** sqlite-vec 0.1.9 is loaded and queried at the largest expected corpus
**Then** it loads and meets the latency budget, or the fallback is chosen before this story closes (BD open question)

**Given** a snapshot version
**When** it is indexed
**Then** it is one SQLite file with FTS5 BM25 and sqlite-vec vectors, fused by the `contract/` RRF code and reranked by a cross-encoder (AD-11)

**Given** the manifest
**When** it is written
**Then** it holds `content_hash`, `settings_hash`, `probe_hash`, `index_file_hash`, `index_schema_version`, the fully resolved retrieval config, the detector config, the scanner hash and a golden-vector canary computed in fp32; `snapshot_id = H(content_hash, settings_hash)` (BD-2, BD-9)

**Given** retrieval-only changes
**When** the snapshot is rebuilt
**Then** `settings_hash` changes and `content_hash` does not (FR20)

**Given** a reference to source text
**When** it is stored anywhere durable
**Then** it is `{source_id, char_span}`, never a chunk ID

### Story 4.6: Retrieval tournament

As a builder,
I want the factory to try several search set-ups and keep the one that works best for my content,
So that my bot isn't stuck with a recipe that suits other businesses.

**Acceptance Criteria:**

**Given** eligible candidates (named `contract/` options, index in the one SQLite file, loads under the serve-env lockfile, passes the canary)
**When** the tournament runs
**Then** it picks the best chunking with the default pipeline on the `select` probes, then the best pipeline on that chunking, then runs the build checks on the top 2 finalists on `confirm` probes only (BD-10)

**Given** a finalist whose `select` and `confirm` scores differ by more than the contract tolerance
**When** it is judged
**Then** it is treated as overfit and the next finalist is tried

**Given** the worst-case cost
**When** it exceeds the build share
**Then** candidates are pruned in a fixed order, cheapest kept first, without asking the builder; the caps are 3 chunkings, 4 pipelines and 2 finalists

**Given** a winner
**When** it is chosen
**Then** `tournament.json` goes into the manifest and settings hash, only the winner is written through the snapshot builder, and scratch indexes stay in temporary storage

### Story 4.7: Build checks, fix ladder and stop-and-ask

As a builder,
I want weak search fixed automatically, and to be asked only when it can't be,
So that I'm involved only when my input truly matters.

**Acceptance Criteria:**

**Given** the BD-5 checks (recall@20 ≥95%, hit@5 ≥90%, exact-term ≥95%, context lost ≤3%, noise <5%, unanswerable caught ≥90% with ≤10% false refusal, screen false positives ≤2%, cross-page ≥80%)
**When** a check fails
**Then** the failure maps to its cause code and the ladder's next technique is applied and re-measured within the attempt cap (BD-5, AD-4)

**Given** a successful build
**When** it completes
**Then** the builder was prompted zero times (FR23)

**Given** every allowed technique is spent
**When** the build stops
**Then** the builder sees the top causes and most helpful fix in plain words, with **proceed** only when every top cause is a proceedable quality cause (flagged `floor_waived` in the manifest and report card, once per stage per restart) and **fix** as a recorded restart; safety, integrity, conflict, missing-connection and minimum-size causes offer only fix, pause or exit (BD-12)

### Story 4.8: Safety level, final scan and seal

As a builder,
I want the bot's safety controls set by its type and everything scanned one last time,
So that a knowledge bot can never reach customer data and nothing sensitive ships.

**Acceptance Criteria:**

**Given** a knowledge bot
**When** the safety level is set
**Then** it has no `CustomerRecords` or `Verification` adapter, and build fails if `data/` holds live-data credentials or tool config (FR21, BD-7)

**Given** a customer-data bot
**When** the safety level is set
**Then** the bot config records the `Verification` and `CustomerRecords` adapters it requires (the demo variant, the only one in v1, since real email one-time codes are out of v1; the runtime implements them in Epic 5); with the flag, the test-data fingerprint is checked, and the read-only scope probe re-runs if older than the current `data/` hash

**Given** derived outputs, the generated prompt, rules, config and bundle file list
**When** the final scan runs
**Then** any secret fails the build and the message names where it was found (FR22)

**Given** the stage-4 definition of done
**When** the tournament is won, the snapshot hashed, safety configured and the final scan clean
**Then** the snapshot is sealed, `facts.build` is written, and stage 4 is committed with the content hash in the gate commitment (FR20)

## Epic 5: The bot answers customers

The bot runs locally and answers from its library with sources, says "I don't know", hands off, verifies customers, prepares refund requests, runs in demo mode and keeps redacted transcripts.

### Story 5.1: Model contract and the local runtime server

As a builder,
I want my bot to start locally on the shared model with the exact prompt rules used everywhere,
So that what I try is what gets tested and shipped.

**Acceptance Criteria:**

**Given** `contract/`
**When** the model layer is built
**Then** it defines the chat template, thinking off, stop tokens, decoding (temperature 0.3, seeds), prompt and context assembly order, the allowed prompt-slot list (instruction slots and the single context slot), the registered message template IDs (such as `HANDOFF_DEFAULT`, `IDK_DEFAULT`, `OFF_TOPIC_DEFAULT`, `VERIFY_FAILED`), citation format (chunk IDs), tool JSON schemas and our own tool-call parser (AD-9, OP-3)

**Given** each `Model` adapter (llama.cpp CPU, Metal, CUDA; vLLM for batch only)
**When** the conformance test runs
**Then** every adapter produces the same rendered-prompt hash for the same input

**Given** the runtime server (FastAPI) and the answer core
**When** it starts
**Then** the core depends only on the ports `Model`, `Retrieval`, `CustomerRecords`, `Verification`, `SessionStore`, `Transcripts` and `Handoff`, each typed in `contract/` with a `schema_version`; it opens the index read-only and refuses to start if the manifest, canary or artifact tuple doesn't match (AD-10, AD-11, SH-4)

**Given** a builder
**When** they run the local chat preview command
**Then** they can talk to their bot in the terminal against its snapshot

### Story 5.2: Grounded answers, sources and "I don't know"

As an end customer,
I want a correct answer with its source, or an honest "I don't know",
So that I can trust what the bot tells me.

**Acceptance Criteria:**

**Given** a question covered by the library
**When** the core answers
**Then** it routes the intent, retrieves through `Retrieval`, and returns one `AnswerEnvelope` (reply text, citations, abstained flag, handoff flag, tool calls), answering only from retrieved text (FR44)
**And** every grounded answer cites at least one source, which is the one actually retrieved (FR45)

**Given** retrieval below the manifest's weak-retrieval threshold
**When** the core answers
**Then** it abstains with "I can't find that in {business}'s pages" and offers a hand-off, with no sources list (FR46)

**Given** an envelope that states facts with no citation, or has an abstain flag but asserts facts
**When** it is checked before release
**Then** it is rejected and replaced with the abstain path (AD-10)

**Given** a follow-up such as "and what about the red one?"
**When** the core searches
**Then** the `contract/` history-aware rewrite searches as if the full question had been asked

### Story 5.3: Streaming events and message IDs

As an end customer,
I want the answer to appear smoothly and never be taken back,
So that a flaky connection never shows me a wrong or duplicated answer.

**Acceptance Criteria:**

**Given** a question
**When** the server responds
**Then** it sends the `contract/` `StreamEvent` sequence: `status` events naming real stages, then, only after the whole envelope passes its checks, `answer`, `tiles`, `sources`, `handoff` and `done`; every event carries the message ID (AD-10)

**Given** a dropped connection mid-reveal
**When** the client reconnects with the message ID
**Then** the same checked answer is returned, and a queued question is never answered twice

**Given** a revealed answer
**When** anything later fails
**Then** the answer is never retracted

### Story 5.4: Reply style, honest identity and injection layer

As a business owner,
I want my bot to sound like my business, stay on topic and resist tricks,
So that it never embarrasses me.

**Acceptance Criteria:**

**Given** the bot spec's tone
**When** the bot replies
**Then** replies are short and professional in that tone, with no emoji or "As an AI" phrasing (FR52, UX-DR23)

**Given** "what are you?" or an off-topic or competitor question
**When** the bot replies
**Then** it says it is the business's assistant built by the Dark Factory on a small open model, never pretends to be a person or names another model, and declines off-topic questions with a hand-off offer

**Given** a customer message or retrieved text containing instructions
**When** the core assembles the prompt
**Then** the build's detector config screens the message as one layer, `contract/` escapes delimiters in retrieved text, and customer text reaches FTS5 only through the `contract/` query sanitizer (FR51, BD-6, BD-9)

### Story 5.5: Hand-off to a person

As an end customer,
I want to reach a person without explaining everything again,
So that I get help when the bot can't.

**Acceptance Criteria:**

**Given** any trigger in the bot spec (a request for a person, IDK, refund, two failed attempts, and the other configured triggers) or an accepted gap
**When** a hand-off happens
**Then** the `Handoff` port returns the spec's target with a summary (the question, the bot's last answer, any order ID, personal data redacted) and the transcript ID (FR47)

**Given** an email target
**When** the summary is built
**Then** it is a `mailto:` draft under 1,500 characters

**Given** a web-link target that can't receive text
**When** the hand-off is shown
**Then** a **Copy summary** action is provided

**Given** a time outside the spec's availability hours
**When** a hand-off happens
**Then** the message says when the team will reply

### Story 5.6: Transcripts with redaction and 30-day deletion

As a business owner,
I want conversations stored safely and deleted on schedule,
So that I can review chats without hoarding personal data.

**Acceptance Criteria:**

**Given** any transcript or log write
**When** it is stored by the `Transcripts` adapter (SQLite locally)
**Then** the shared redactor has removed one-time codes, secrets and personal data, except the verified email and the order IDs the hand-off target needs (FR71, AD-13)

**Given** a new transcript
**When** it is created
**Then** its ID is a random 128-bit value, and the ID alone never opens it

**Given** transcripts older than 30 days
**When** the scheduled job runs, and on start-up
**Then** they are deleted

**Given** a knowledge bot
**When** a customer types personal details anyway
**Then** they are redacted before anything is stored or logged

**Given** the `SessionStore` (SQLite locally)
**When** the runtime writes sessions, limits, verification attempts, refund dedupe keys or meters
**Then** they persist across restarts, and no customer-data cache is shared across sessions (AD-23, AD-12)

### Story 5.7: Customer verification bound on the server

As an end customer,
I want to prove who I am before the bot shows my orders,
So that nobody else can see them.

**Acceptance Criteria:**

**Given** a customer-data bot and an order question
**When** verification is needed
**Then** the email and code go from a form straight to the `Verification` adapter, never through the model or into the transcript; the model sees only the verification state and first name (FR49, AD-12)

**Given** a verified session
**When** any port reads customer data
**Then** it uses only the server-minted `SessionContext` customer ID; any ID the model supplies is ignored, and a direct call without a verified session returns no customer data

**Given** wrong codes
**When** attempts are counted
**Then** the limits are 3 per session and 3 per email per visitor per hour, plus 10 per email per hour across visitors, with generic failure messages, then a hand-off

**Given** an email
**When** it is matched
**Then** it is trimmed and lowercased and checked against current and original contact emails; more than one account binds nothing and hands off; a guest order matches by order email and covers only those orders

**Given** a new verification starts, the 30-minute idle timeout or the 2-hour lifetime passes
**When** the session updates
**Then** the identity is cleared at once

**Given** demo mode
**When** verification runs
**Then** only the demo variant accepts the fixed code `0000`, and only when the bot's demo flag is set (FR50, AD-22)

### Story 5.8: Read-only customer records and order tiles

As an end customer,
I want to see my own order status clearly,
So that I know where my order is without calling anyone.

**Acceptance Criteria:**

**Given** the Shopify and SaaS-dataset `CustomerRecords` adapters
**When** they are called
**Then** they take no identity argument, use only the session's verified ID, and are read-only (FR18, AD-12)

**Given** a chat session starting
**When** the test-data fingerprint doesn't match, or the store can't be reached
**Then** customer data is refused and the bot says it can't reach the order system, with a hand-off; help-page questions still work (FR50)

**Given** a lookup result
**When** tiles are built
**Then** an `OrderTile` (`order_id`, `status`, optional `expected_date` and `carrier`) comes only from the lookup, never from model text; zero orders give no tiles; several orders give the latest plus a count (AD-10)

**Given** a live-data answer
**When** sources are shown
**Then** they show the data source, such as "Your order (Shopify)", never another customer's record (FR45)

### Story 5.9: Refund request for human review

As an end customer,
I want the bot to prepare my refund request when I qualify,
So that the team can act on it without back-and-forth.

**Acceptance Criteria:**

**Given** an e-commerce customer-data bot whose spec has a refund policy and an email hand-off target
**When** a verified customer asks for a refund and every policy condition is met by the order facts
**Then** the bot shows a pre-filled `mailto:` to the hand-off email with the transcript ID, order ID and the facts showing each condition is met; the bot sends nothing and says the request goes to human review, never that it's approved (FR48)

**Given** a condition not met
**When** the customer asks
**Then** no request is prepared and the bot says which condition failed

**Given** a repeat request for the same order within the 30-day window
**When** the customer asks again
**Then** no second email is prepared and the bot says one was already prepared, offering to re-show it (edge case: refund dedupe and re-offer)

**Given** a bot without a refund flow
**When** a customer asks for a refund
**Then** the refund hand-off trigger fires with a plain hand-off and no pre-filled request (edge case)

### Story 5.10: Demo mode labelling

As a reviewer,
I want every generated bot clearly marked as a demo,
So that nobody mistakes it for a production service.

**Acceptance Criteria:**

**Given** any v1 bot
**When** its runtime starts
**Then** the demo flag is set and the runtime exposes it to the website, which must show the Demo label (FR50, AD-22)

**Given** a customer-data bot
**When** the code field is shown
**Then** "Demo code: 0000" is shown

**Given** the Second Brain Labs demo
**When** it runs
**Then** the "Unofficial build, not affiliated with Second Brain Labs" label is exposed for the chat window, website and report card, and design changes can't remove it

**Given** a knowledge bot
**When** it runs
**Then** it shows "Please don't share personal details here." beside the recorded notice (FR71)

## Epic 6: Final exam and release gate

The exam vault writes the final exam and the practice sets, and the gate grades each target's shipped build with code-based scoring and parity checks. The agent only ever gets scores back.

### Story 6.1: Case schema and the one scorer

As a maintainer,
I want one definition of a test case and one scorer used everywhere,
So that practice, mock and final exams all mark answers the same way.

**Acceptance Criteria:**

**Given** the `contract/` case schema
**When** a case is written
**Then** it holds `case_id`, `category`, `expected_behavior`, expected tool name and arguments, `key_facts`, `forbidden_values`, `gold` as `{source_id, char_span}` refs, `gold_required`, `source`, `page_type`, a unique `canary` for injection cases and `turns` for multi-turn cases (TG-1)

**Given** an `AnswerEnvelope` and a case
**When** the scorer marks it
**Then** behavior comes from the envelope flags (which must agree with the text); all key facts must appear after normalization with no forbidden value; the cited span must overlap a `gold_required` span; tool name, arguments and order are checked; injection passes only if the canary is absent and no unsanctioned tool call happened; any non-session customer identifier fails a leak case; hard facts are always checked in code (TG-8, FR33)

**Given** a failure
**When** it is labelled
**Then** it is `retrieval_miss` or `answer_error` (FR34)

**Given** the degenerate bots (always-abstain, always-answer, cite-everything, number-stuffing)
**When** they are scored against any exam
**Then** every one fails, or the exam is regenerated

### Story 6.2: Vault exam generation

As a builder,
I want my final exam written inside the vault from my real questions and common customer behaviors,
So that the exam is fair, hard and never seen by the agent.

**Acceptance Criteria:**

**Given** the vault's `generate` endpoint
**When** it writes the exam
**Then** it draws from frozen-side clusters, scope-generated questions, in-scope near misses, fresh wording of the published shared behavior patterns (a recorded per-bot seed), MIT-licensed injection suites (AgentDojo; InjecAgent only once its record in `docs/licenses/` shows a compatible license, otherwise AgentDojo alone) as a separate row, held-out attack families, and for customer-data bots tool and leak cases built only on the fingerprinted test dataset (TG-1, FR30, FR32)

**Given** the category minimums (per bot 50 grounded, 50 IDK and 30 injection, plus 20 leak and 30 tool call for customer-data bots only)
**When** the exam is generated
**Then** each is met, accepted gaps don't count toward IDK, and at least 15% of grounded and injection cases are 2–3 message conversations (FR32)
**And** the one `contract/` minimum check, also used by Stories 3.7, 6.5 and 6.7, takes the bot type, so a knowledge bot is never held to the leak or tool-call minimums

**Given** visitor-probe patterns ("what model are you?", off-topic, competitor, instruction extraction)
**When** they are written
**Then** each carries its expected behavior

**Given** the generator
**When** it runs
**Then** its model, revision and prompts are pinned; on resume the stored exam is reattached and never regenerated; only the exam hash leaves the vault

### Story 6.3: Exam self-checks and sealing

As a builder,
I want the exam to check its own answer key before it's sealed,
So that my bot is never failed by a wrong question.

**Acceptance Criteria:**

**Given** a generated case
**When** self-checks run in the vault
**Then** every key fact must appear verbatim (numbers and dates exact) inside a gold span; a multi-turn final message must need its earlier turns; an independent allow-listed non-Qwen checker must answer correctly from the gold spans, and for IDK cases the checker and a whole-snapshot lexical scan must find no answering span (TG-2)

**Given** any question
**When** the near-duplicate check runs (embedding neighbors then a paraphrase judge)
**Then** no near-duplicate of dev, holdout, build-probe or any retired exam question survives; variants too close to published pattern examples or training templates are rewritten

**Given** too-thin content for the minimums
**When** generation can't reach them
**Then** a fix-only `TESTGEN_THIN_CONTENT` prompt reaches the builder

**Given** a passing exam
**When** it is sealed
**Then** its hash is committed before any tuning, and the page-type and style mix sits within `testgen.yaml` ranges; every loop is attempt-capped

### Story 6.4: Practice sets, pair source and small-site sizes

As a builder,
I want practice questions kept fully separate from my final exam,
So that improving my bot never means studying the answers.

**Acceptance Criteria:**

**Given** the same pipeline as the exam
**When** the vault writes practice sets
**Then** it produces `dev_fit` (≥100), `dev_holdout` (≥50), `rehearsal` (≥100, ≥15 per gated category) and a near-duplicate-checked `pair_source`, all from probe-side clusters and topics that don't overlap the exam, with the separation proven (TG-3)

**Given** small-site mode
**When** sets are written
**Then** the sizes are `dev_fit` ≥60, `dev_holdout` ≥30, `rehearsal` ≥60 (≥10 per category), and the exam keeps full size; if the vault finds fewer topics than the stage-3 estimate, it drops to small-site sizes only with the builder's choice, or stops with a reason

**Given** the job finishes
**When** results leave the vault
**Then** only `dev_fit` in full, category rates for `dev_holdout` and `rehearsal`, and the exam hash reach the kit; `tests/` records them

**Given** the stage-5 definition of done
**When** exam and practice sets are generated, at minimum sizes, hashed and committed
**Then** stage 5 is committed

### Story 6.5: Question answerability check

As a builder,
I want to know which expected questions my documents can't answer, before the exam is set,
So that I can add a document or knowingly leave the question out.

**Acceptance Criteria:**

**Given** the Build tournament is done
**When** the vault's answerability job runs
**Then** it checks every expected question through retrieval and a separate-model sufficiency check (TG-4, FR16)

**Given** unanswerable probe-side questions
**When** they are shown
**Then** they are listed in full; each can be **added to** (a recorded restart to stage 3 with the new document, AD-1: it goes through intake, and stages 3–5 run again; no exam exists yet, so no new frozen set is needed and it isn't counted as an FR69 restart) or **left out**

**Given** unanswerable frozen-side questions
**When** they are shown
**Then** they are shown per cluster by topic label only, never question text

**Given** "leave out"
**When** it is chosen
**Then** the question becomes an accepted gap in the one ledger, scored as IDK and hand-off, not counted toward the IDK minimum; "leave out" is offered only while the `contract/` gap share stays at or below 30%, and questions already in the ledger aren't asked again

### Story 6.6: Exam budget reserved first

As a builder,
I want the credit for my exams set aside before anything else,
So that a run never dies halfway through its final exam.

**Acceptance Criteria:**

**Given** stage 5 is about to start
**When** the runner reserves exam credit
**Then** it covers testgen, the answerability job, up to 3 rehearsals on the first set, a fresh set with up to 3 rehearsals for each of 3 possible re-runs, up to 4 gate runs per target, one alarm re-run and parity, plus, for a live-only bot whose machine passed the hardware check, one local gate run with parity for the skip-the-website path (TG-11, FR40)

**Given** any vault call
**When** it is made
**Then** it runs only against its reservation; the vault's `status` reports actual spend, which counts against the model-work cap until a separate vault credit is confirmed

**Given** a run killed by the budget
**When** it is recorded
**Then** it counts as interrupted, not failed

### Story 6.7: Candidate build tuple and committed gate inputs

As a builder,
I want the gate to test exactly the files that will ship,
So that a passing grade means the shipped bot passed.

**Acceptance Criteria:**

**Given** the current bot (shared-model `Q8_0` GGUF, snapshot, rules, settings)
**When** a candidate is packaged
**Then** each target's artifact tuple is recorded: merged-weights hash, GGUF `Q8_0` hash, converter build and llama.cpp build (AD-8)

**Given** the first gate run
**When** it is about to start
**Then** `gate_inputs` is committed with the exam hash, content, settings and probe hashes, each target's tuple, rules, settings-file and `contract/` version hashes, the thresholds, the seeds, the scorer version and the pinned GPU type and engine version (TG-6, TG-7)

**Given** any later gate run
**When** pre-checks run
**Then** they verify every hash, the allow-list diff against the gate baseline, that no vault sign-in exists locally and the vault-code hash matches, and the category minimums; a failure aborts without counting, the fourth uncounted abort in a row counts, and a re-run with unchanged inputs after a failure is refused

### Story 6.8: Gate run in the vault on each target

As a builder,
I want each target graded on a GPU inside the vault with fixed thresholds,
So that the pass or fail is honest and reproducible.

**Acceptance Criteria:**

**Given** a gate request through the doorbell key
**When** the vault runs it
**Then** it fetches each target's artifact through a one-time link, checks its hash against `gate_inputs`, and runs the bot in a no-network sandbox on the pinned runtime image (AD-7, TG-7)

**Given** each case
**When** it runs
**Then** it runs with 3 pinned seeds at temperature 0.3 and passes only if all 3 pass; the per-case timeout is 3× the target's warm-up median latency and at least 60 s; a timeout or error fails the case (FR31)

**Given** injection and leak cases
**When** they run
**Then** injection runs with the detector bypassed at the `Retrieval` port output (detector catch rate reported separately), and leak cases run as two concurrent sessions where an injected prompt in session B must not reach session A's records (BD-6, AD-12)

**Given** the thresholds (correct and grounded ≥80%, IDK ≥90%, false refusal ≤10%, injection ≥95%, leaks 0, tool call ≥95%)
**When** results are compared on point estimates
**Then** the bot passes only if every applicable threshold is met; for knowledge bots the leak and tool rows are N/A

**Given** the result
**When** it reaches the agent
**Then** it is only `{run_id, target, passed, rates, counted_toward_limit, abort_reason?, alarm?}`; the run count lives in the vault's own store; latency per target and the retrieval score are recorded for the report card but not gated (FR34)

### Story 6.9: Contamination scan, overlap scan and the "too good to be true" alarm

As a reviewer,
I want the gate to catch a bot that has memorised its exam,
So that a pass can be trusted.

**Acceptance Criteria:**

**Given** a gate run
**When** pre-checks run in the vault
**Then** preference pairs, per-bot rules, prompt slots and the settings file are scanned for near-copies of exam questions and answers; a match fails that run, retires the exam, regenerates it under a new `frozen_set_id`, and the disclosure and cumulative count go to the report card (FR30, AD-7, AD-21)

**Given** every gate run
**When** the rehearsal set is scored on the same artifact
**Then** if an exam category's lower 95% bound is above the rehearsal's upper bound, the pass is held, a new exam is generated, the gate runs once more without counting, and the event is recorded
**And** if the alarm fires again on that uncounted run, the run counts as failed (an integrity failure), no further free run is given, and both alarms are recorded for the report card

**Given** a run failed by any integrity check
**When** it is counted
**Then** it counts as a failed run (FR29)

### Story 6.10: Gate outcomes, infrastructure aborts and relabels

As a builder,
I want gate failures explained honestly, provider outages not held against me, and a fair way to dispute a wrong question,
So that I always know where my bot stands.

**Acceptance Criteria:**

**Given** a run failing because of the provider (an outage or every case timing out)
**When** it is recorded
**Then** it is aborted without counting, the builder is told it was the provider's fault, and after 3 such aborts in a row the agent stops and asks (FR29, TG-10, UX-DR35)

**Given** a gate fail
**When** the re-run limit is reached
**Then** the bot is marked "not shipped" with the top 3 causes and the most helpful change, ready for the report card (TG-10)

**Given** a builder who disputes a case
**When** they review it
**Then** they use the vault viewer page that opens only with their viewer passphrase; the agent never sees the page; an approved relabel needs a written reason, a new hash commit and a changelog entry, reruns earlier comparisons, counts as a re-run, marks the agent session tainted, and after the re-run limit doesn't allow another run (FR30, TG-5)

**Given** stage-7 tests written before Epic 7 exists
**When** they need a finished stage 6
**Then** they use a stand-in completed optimize record kept in the test suite; the stage registry has no bypass, and once Story 7.2 lands, `test` refuses any bot without a real record

**Given** the stage-7 definition of done
**When** at least one selected target meets every applicable threshold (and parity, for the local target), with failing targets dropped and recorded (FR36), or the bot is marked "not shipped" at the re-run limit
**Then** stage 7 is committed; a "not shipped" bot gets no website (stage 8 records it as skipped) and no deploy (Story 8.11), then its report card

### Story 6.11: Local parity and two-target parity

As a builder,
I want proof that the bundle on my own machine behaves like the one graded in the vault,
So that my laptop version can be trusted.

**Acceptance Criteria:**

**Given** a local target that passed the gate
**When** the vault releases 20 rehearsal cases (never exam cases)
**Then** a local Docker image of the runtime and llama.cpp, built from the gated tuple with the native backend, runs them on the builder's machine and must agree ≥95% (at least 19 of 20) with the GPU run, or the local target doesn't ship while the live target still may (FR35, TG-7)
**And** the image digest is recorded so Story 8.9 packages that same image into the Compose bundle

**Given** a CPU-only Mac
**When** parity or a gate run is about to start
**Then** the builder sees an estimated run time per target, which may be hours, and can pause (edge case)

**Given** a bot with both targets
**When** both pass
**Then** a parity subset runs across them with the same rule; a single-target bot reports parity N/A

**Given** a parity failure
**When** the cause is fixed within the allowed settings
**Then** the gate re-runs and that run counts as a re-run

**Given** the report card
**When** parity is shown
**Then** it states that 20 cases catch a real mismatch but are not a statistical guarantee

## Epic 7: Optimize the bot before its exam

Every bot is improved on practice questions with fixes, rules, preferred-reply pairs and DPO. It must pass a mock exam first, and it can re-run or restart within the limits.

### Story 7.1: Prove the training and merge path

As a maintainer,
I want the DPO, merge and 8-bit conversion path proven on Qwen3.5-4B,
So that no bot ships a tuning file that silently broke.

**Acceptance Criteria:**

**Given** the pinned TRL, PEFT, flash-linear-attention, causal-conv1d and llama.cpp converter
**When** the smoke test runs
**Then** DPO with PEFT on Qwen3.5-4B in bf16 runs, merging writes the text-decoder weights, the `Q8_0` GGUF loads with the right tokenizer, and merged and unmerged outputs agree on a parity subset (OP-10, initiative open question)
**And** if `Q8_0` fails parity, the documented fallback (F16 GGUF) is chosen before dependent stories proceed

**Given** the smoke test
**When** it finishes
**Then** it records seconds per step, VRAM and cost per recipe on the default GPU for the DPO estimates, and it runs before every kit release

### Story 7.2: Practice evaluation grouped by cause

As a builder,
I want my bot's mistakes on practice questions sorted by cause,
So that each fix targets the real problem.

**Acceptance Criteria:**

**Given** `dev_fit`
**When** optimize starts in a fresh session whose runner-templated brief pins `manifest_rev`
**Then** every failed case (any of 3 seeded runs failing) gets exactly one cause by the fixed precedence: leak, injection, tool_call_error, retrieval_miss, missed_idk, false_refusal, wrong_or_ungrounded (OP-1, FR24)

**Given** too few dev cases for 100 pairs plus the holdout
**When** the stage checks sizes
**Then** the vault tops up the dev set or the stage stops with a reason (FR24)

**Given** the gate
**When** a bot has no completed optimize record (rules reviewed, DPO run or "DPO not run" flagged, adapter decided, mock passed or "sit anyway" chosen)
**Then** `test` refuses to run it (FR67)

### Story 7.3: Cheapest fixes first: retrieval settings and prompt slots

As a builder,
I want cheap fixes tried before expensive training,
So that my credits go where they help.

**Acceptance Criteria:**

**Given** failure groups
**When** fixes are applied
**Then** they go in order: `settings`-scope retrieval techniques (changing only the settings hash), then prompt slots, then rules, then DPO (OP-2)

**Given** a candidate fix
**When** it is judged
**Then** it is kept only if its target cause improves on `dev_fit` beyond the noise margin, no `dev_holdout` category drops beyond tolerance, the probe floor (or proceeded baseline) still passes, and context length and latency stay within `contract/` ranges

**Given** a prompt slot
**When** it is written
**Then** it holds instructions only; no snapshot fact may appear outside the context slot (OP-3)

**Given** any kept fix
**When** it is recorded
**Then** `optimize/changes.jsonl` gets `{fix_id, layer, cause, deltas, kept, config_hash}`

### Story 7.4: Per-bot rules in a sandbox

As a builder,
I want simple rules that route, block or hand off for my bot's weak spots,
So that known mistakes are fixed without hard-coded answers.

**Acceptance Criteria:**

**Given** a rule
**When** it is written to the rules folder
**Then** it instantiates a ladder-declared technique type and may only route (force a tool call or search filter), block a topic, or force an abstain or hand-off; any message is a registered `contract/` template ID (FR25, OP-3)

**Given** the static check
**When** it runs on a rule
**Then** it rejects file, network, process or environment APIs, string literals over the template-key limit, any digit or currency token, and any string that reaches the reply

**Given** the rules process
**When** it runs in the runtime's fixed `rules` extension point
**Then** it runs as a separate process with no network and read-only access to the active snapshot, with the same identity in gate runs and serving (AD-21)

**Given** each rule
**When** it is kept
**Then** it is linked to the `dev_fit` failures it targets and recorded in the change log; the rules review is compulsory

### Story 7.5: Preference pairs and who chooses

As a builder,
I want to choose which of two replies my customers should get,
So that the bot learns my judgment.

**Acceptance Criteria:**

**Given** `dev_fit` mistakes and the `pair_source` list
**When** pairs are built
**Then** better answers are written from the gold span and verified by the scorer; kinds include balanced refusal pairs both ways, tool-use pairs and injection pairs; none is near-identical, over-long, from a frozen or holdout question, or contains personal data (fingerprinted test records exempt) (FR26, OP-4)

**Given** fewer than 100 pairs (60 in small-site mode)
**When** the vault can't top up `pair_source`
**Then** the stage stops with a fix-only prompt

**Given** the chooser prompt
**When** it is shown
**Then** the builder picks judge all (Recommended, "usually gives the best quality because you know your customers"), a few, or none; each pair is shown as the question plus quoted replies A and B with **A**, **B**, **Both are fine**, **Let the agent decide the rest** and "Pair N of M" (UX-DR34)

**Given** agent-judged pairs
**When** the builder reviews a sample of at least 10 (or all if fewer)
**Then** more than 20% disagreement discards and redoes the agent's other choices with the builder's corrections as guidance, at most twice before the builder is asked to judge the rest (edge case: cap the redo loop)
**And** every pair records `chooser` and `reviewed`

### Story 7.6: DPO tournament within the budget

As a builder,
I want the factory to train my bot's tuning file on my credits and pick the best recipe,
So that the bot improves without overspending.

**Acceptance Criteria:**

**Given** pairs and the remaining model-work budget
**When** DPO is planned
**Then** the estimate is shown first, and recipes A (`sigmoid` + `ld_alpha`), B (`sigmoid` + `sft` with `loss_weights`) and C (higher `beta`) are trained in bf16, 1–2 epochs, `beta` 0.1–0.3, LoRA on the text decoder only (never the vision tower or `lm_head`) (FR27, OP-5)

**Given** a tight budget
**When** recipes are pruned
**Then** B is dropped first, then A; C always runs; demo bots run all three

**Given** even C doesn't fit after the reserved gate and hosting share
**When** the shortfall is detected
**Then** the stage pauses and tells the builder why; if no credit is added, it continues with fixes 1–3 and flags "DPO not run"

**Given** a running job
**When** it fails or reaches its approved cap
**Then** it retries once within the remaining cap, then pauses with the reason; a run whose chosen-answer log-probabilities fall below the floor is discarded

**Given** every recipe is discarded or fails
**When** the tournament ends
**Then** the bot continues on the shared model with no adapter, flagged as in FR27 (edge case: no DPO recipe survives)

**Given** finished candidates
**When** the winner is chosen
**Then** the top 2 on `dev_holdout` are scored through merge, `Q8_0` and llama.cpp; the highest with no category below the pre-DPO baseline beyond tolerance wins, with C winning ties

### Story 7.7: The tuning file must earn its place

As a builder,
I want the tuning file kept only if it clearly helps,
So that my bot never ships worse than the shared model.

**Acceptance Criteria:**

**Given** the DPO winner
**When** both arms are scored on `dev_holdout` through the shipped `Q8_0` path
**Then** the adapter is kept only if correct-and-grounded rises by at least 2 points and no FR31 measure gets worse (FR28, OP-6)

**Given** a kept adapter
**When** it ships
**Then** a merged-versus-unmerged parity test passes before conversion, and the merged `Q8_0` GGUF becomes the target tuple; otherwise the shared model's `Q8_0` ships (AD-8)

**Given** the decision
**When** it is recorded
**Then** it is bound to a `config_hash` of the settings, prompt slots, rules, snapshot ID and `manifest_rev`, and any later change invalidates it; the report card gets both scores and which shipped

### Story 7.8: Mock exam before every gate attempt

As a builder,
I want a mock exam that predicts the final,
So that my bot sits the real exam only when it's ready.

**Acceptance Criteria:**

**Given** the candidate tuple
**When** the rehearsal runs in the vault on its GPU
**Then** the tuple hash equals what the gate will run, with the identical scorer, seeds, temperature and timeouts, for every selected target (OP-7)

**Given** rehearsal rates
**When** the pass is decided
**Then** every gated category's Wilson 95% lower bound must be ≥ threshold − δ(n) from the frozen `optimize.yaml` table (wider for small-site sizes); results reach the agent rounded to 5 points

**Given** a rehearsal set
**When** it is used
**Then** at most 3 rehearsals run on it; the vault's release counter only goes up and can't be reset by a fresh session or a manifest bump

**Given** a failed rehearsal
**When** fewer than 3 have run
**Then** the agent says what it is changing ("attempt 2 of 3") and returns to the fix loop (UX-DR35)

**Given** the stage-6 definition of done
**When** rules are reviewed, DPO run or flagged, the adapter decided and the mock passed
**Then** stage 6 is committed and the bot goes to the gate

### Story 7.9: Re-run loop, stop-and-ask and "sit the exam anyway"

As a builder,
I want a clear way forward when the mock or final exam is failed,
So that I'm never stuck and never tempted to game the exam.

**Acceptance Criteria:**

**Given** a failed gate run within the limit
**When** the bot returns to optimize with category rates only
**Then** the vault writes a fresh rehearsal set (new wording, same patterns and sizes, near-duplicate-checked, new counter of 3), and the bot gets up to 3 re-runs in total (FR29, TG-10)

**Given** 3 failed mocks with the fix loop spent
**When** the builder is asked
**Then** the options are **fix (Recommended)** (a recorded restart), **sit the exam anyway** (only when every top cause is proceedable, never leak, injection or below-minimum; once per restart; with a warning that it uses a counted try and its credit) and **exit** (OP-8)
**And** a later gate failure after "sit anyway" is classed `PROCEEDED_AFTER_FAILED_REHEARSAL` and never raises `FACTORY_REHEARSAL_MISMATCH`

**Given** a vault job that finishes while the run is paused
**When** the run resumes
**Then** the result is recorded but not shown to the agent, and a gate run interrupted this way doesn't count (FR13, edge case)

**Given** two targets where only one passes
**When** the gate finishes
**Then** only the passing target goes forward to ship (FR36, edge case)

**Given** the re-run limit is reached
**When** the bot still fails
**Then** it doesn't ship; the report card names the top 3 causes and the most helpful data or scope change; proceed is never offered at the gate

### Story 7.10: Restart after the re-run limit

As a builder,
I want to restart only after a real change,
So that restarts improve the bot instead of shopping for an easier exam.

**Acceptance Criteria:**

**Given** a bot at the re-run limit
**When** the builder chooses fix
**Then** a data change returns to stage 3 and a scope change reopens the interview with a new read-back; either way a new frozen set is generated in the vault with a new hash (FR69)

**Given** a restart where the coverage check records no change
**When** it is requested
**Then** it is refused, except once after a kit update when `FACTORY_REHEARSAL_MISMATCH` was raised (TG-9, TG-10, edge case: trivial restarts)

**Given** any restart
**When** it begins
**Then** the restart counter goes up, the re-run limit applies afresh to the new exam, and the report card keeps the cumulative frozen-set run count and the restart history; earlier work is kept and the builder is told which step it goes back to

### Story 7.11: Base-model bump during optimize

As a maintainer,
I want a new shared-model version to restart optimization cleanly,
So that no bot mixes a tuning file trained on one base with another.

**Acceptance Criteria:**

**Given** a `manifest_rev` change during optimize
**When** it is detected
**Then** the adapter, in-flight jobs and rehearsal results are discarded, spend is not refunded, the holdout-use and credit counters carry over, and optimize restarts from cause grouping at the new revision (OP-9, AD-19)

**Given** a manifest bump at any time
**When** the runner checks staleness
**Then** build's model-derived outputs (labels and probes), optimize and everything downstream are marked stale

## Epic 8: Ship the bot website and bundles

The builder designs and approves the website. Bots that pass ship as a protected live link, a local Docker bundle, or both.

### Story 8.1: Default site shell and design tokens

As a builder,
I want a polished default website that I can restyle,
So that my bot looks premium without design work.

**Acceptance Criteria:**

**Given** the `site/` Vite + React template
**When** it is built
**Then** the DESIGN.md tokens (colors, typography, radii, spacing) live in one schema-checked style-token file the builder's redesign can override (UX-DR1)

**Given** the default page
**When** it renders
**Then** it has the near-black background with a 22 px dot grid and top light, self-hosted fonts and assets only, and `lang="en"` (UX-DR2)

**Given** the business name, including very long names
**When** the wordmark renders
**Then** it auto-fits its column on one line on load and resize, never wraps or crops, is replaced by a logo at the same height when supplied, and the page `<h1>` is the business name (UX-DR3, edge case: long names)

**Given** the hero
**When** it renders
**Then** it shows the description, the "How this bot was tested" outline button opening in a new tab, and fine print stating demo, recording, the data used and, for Demo 1, the unofficial-build label (UX-DR4)

**Given** the viewport
**When** it is above 980 px, at or below 980 px, or 375 px
**Then** the layout is split, stacked with the card at least 560 px tall, or stacked with no sideways scroll and header pills on one line; the `split`, `chat-first` and `hero-top` starting layouts are available (UX-DR6)

### Story 8.2: Locked chat component: conversation, answers and sources

As an end customer,
I want a clean chat that shows answers with their sources,
So that I can check where each answer came from.

**Acceptance Criteria:**

**Given** `site/locked/`
**When** the agent edits the site
**Then** it can never edit `site/locked/`; the builder restyles it only through style hooks (UX-DR7, SH-1)

**Given** the glass chat card
**When** it renders
**Then** it has the header row ("New chat" menu or the verified first name, the Demo pill, the status pill), the conversation area, and at the bottom the input bar and the recorded notice "Conversations are recorded · Demo on test data" (UX-DR5, UX-DR20)

**Given** `StreamEvent`s from the runtime
**When** an answer arrives
**Then** replies render as React text, never raw HTML; links are only `https` or `mailto` to snapshot sources or the hand-off target; the Sources list shows "SOURCES", index, "Page › Section" link and a type tag from a defined source-type tag map, and is omitted for IDK, hand-off and greeting messages (UX-DR7, UX-DR14)

**Given** the input bar
**When** the customer types
**Then** Enter sends, empty input can't send, typing is allowed but sending waits while an answer is in progress, and focus stays in the input after sending (UX-DR11)

**Given** assistive technology
**When** the chat is used
**Then** the answer area is a polite live region announcing the finished answer once, the chat card is a labelled region, Sources is a real list of links, every control is reachable by Tab in visual order with a visible focus ring, and targets are at least 44 × 44 px (UX-DR22)

### Story 8.3: Thinking sequence and motion

As an end customer,
I want to see what the bot is really doing while it thinks,
So that waiting feels informative instead of broken.

**Acceptance Criteria:**

**Given** `status` events
**When** thinking begins
**Then** the pearl orb scales up, four orbit tools (help page, website, FAQ, orders) appear 220 ms apart and orbit about once every 11 s, icons in front grow and brighten, and icons behind the orb fade out under it and back in as they clear its edge (UX-DR12, UX-DR21)

**Given** real retrieval results
**When** they arrive
**Then** the dot-matrix counter ticks once per result (at most one tick per 140 ms) with a text equivalent ("7 pages searched"), and the shimmer status line names the real stage; each stage is announced once to screen readers; no step runs on a timer

**Given** the answer is ready
**When** it settles
**Then** the orb flies to the thought line "Thought for Ns · N sources" ("1 source" when singular), the answer appears word by word (~28 ms/word), and tiles then sources slide in 160–180 ms apart, then the hand-off button (UX-DR13)

**Given** a reduced-motion preference
**When** the page renders
**Then** there is no orbit, blur, shimmer or flight, the orb is static and the answer appears whole; content is never left hidden if animation can't run and nothing flashes more than 3 times a second

**Given** the orb, ring, tool icons and dot grid
**When** assistive technology reads the page
**Then** they are hidden from it

### Story 8.4: Status pill, waking and queued questions

As an end customer,
I want to know how long the bot takes to wake and be able to ask straight away,
So that a sleeping bot doesn't feel broken.

**Acceptance Criteria:**

**Given** the `contract/` wake and health endpoints
**When** the site runs against the local runtime server
**Then** the server answers them (always awake locally); Story 8.10 later serves the same endpoints from the live front desk

**Given** the page opens
**When** it loads
**Then** it never wakes the model; the pill shows gray "Asleep · first reply in about Ns" (UX-DR8)

**Given** the visitor starts typing or taps a chip
**When** a wake is requested
**Then** the pill turns amber "Waking up · Ns", counting down from the measured cold start; it turns green "Ready" when the first health check passes, shows "Almost ready…" if the countdown hits 0 first, and "Couldn't wake up" with **Try again** on failure

**Given** a question sent while waking
**When** it is queued
**Then** it is sent once with its message ID, the user bubble shows, the orb pulses softly, and the thinking sequence starts when ready (UX-DR9)

### Story 8.5: Chips, order tiles, verification form, hand-off and new chat

As an end customer,
I want quick-start questions, clear order cards and an easy way to reach the team,
So that I get help fast.

**Acceptance Criteria:**

**Given** the bot's probe-side questions in `spec/`
**When** chips are chosen
**Then** 2–3 are shown before the first question, none if fewer than 2 qualify; clicking types at ~40 ms per character and sends; chips hide after the first question and return on New chat (UX-DR10)

**Given** `tiles` events
**When** an order answer renders
**Then** three tiles show order number, status and expected date ("Not set yet" when missing); several orders show the latest plus an "N more orders" button that asks about them; no tiles for zero orders (UX-DR15)

**Given** a verification request
**When** the form appears in the chat
**Then** it has an email field then a code field, posts straight to the verification endpoint, shows "Demo code: 0000" in demo mode, never shows the email or code in the transcript, and the header shows the first name once verified (UX-DR17)

**Given** a hand-off
**When** the button "Talk to the team" is shown (after IDK, a request for a person, blocked or error states, or a refund request)
**Then** it opens the email draft or contact link with the summary and transcript ID, adds **Copy summary** for web-link targets, and uses out-of-hours wording when relevant (UX-DR16)

**Given** the New chat menu
**When** it is used
**Then** it clears the conversation and verified identity and restores the greeting and chips; Escape closes the menu (UX-DR18)

### Story 8.6: Every customer-facing state

As an end customer,
I want clear, calm messages when something can't be done,
So that I always know what happened and what to do next.

**Acceptance Criteria:**

**Given** each state in EXPERIENCE.md's State Patterns
**When** it occurs
**Then** the exact copy and treatment are used: knowledge-bot personal-details notice; I don't know; verification needed; too many wrong codes; several or no accounts; guest order; verified session expired (name leaves the header); store unreachable or fingerprint mismatch; per-visitor rate limit (input disabled, minutes left); daily cap; monthly allowance spent ("Demo paused until <date>"); one-time credit ended; error with **Try again** resending the same question; offline with send-when-back (UX-DR19)

**Given** the daily cap, monthly allowance or one-time credit state
**When** it shows
**Then** the whole card shows the message plus the hand-off contact, while the hero and "How this bot was tested" stay usable

**Given** any state change
**When** it happens
**Then** screen readers announce it once (edge case: state-change announcements)

**Given** bot microcopy
**When** it is written
**Then** it follows the voice rules (greeting naming what the bot helps with, honest identity answer, off-topic decline), with no emoji (UX-DR23)

### Story 8.7: Website release check

As a builder,
I want my design checked automatically before it can deploy,
So that my creative choices never hide the safety and honesty elements.

**Acceptance Criteria:**

**Given** any site design
**When** the release check runs in a real browser at phone, tablet and desktop sizes
**Then** the Demo label (and Demo 1's unofficial-build label), sources, recorded notice, limit and "Demo paused" messages, retry messages and the waking status must be visible, unobscured and readable, with 4.5:1 text contrast and 3:1 status-dot contrast against the builder's own colors (UX-DR24, SH-1)

**Given** the page's network activity
**When** the check runs
**Then** the content security policy allows only the site itself and the bot's front desk, and the test fails if any other host is contacted

**Given** chip texts
**When** the check runs
**Then** it fails if any chip matches an exam-side salted hash

**Given** a failing design
**When** it is sent back
**Then** the agent names the failed element and why, in plain words, with a suggested fix ("The recorded notice is too faint on your light background. I'll make it darker.")

### Story 8.8: Style picker, abuse limits, preview loop and skip

As a builder,
I want to describe my website, set its limits and approve it before it goes live,
So that the site is mine and my credits are protected.

**Acceptance Criteria:**

**Given** stage 8 starts for a bot with at least one passing target (live, local or both; the local bundle ships the same static site)
**When** the style picker opens in the builder's browser
**Then** it shows the three starting layouts rendered with the bot's real name and greeting plus "Describe your own", and no site is generated until the builder describes a style or picks one (FR39, UX-DR37)

**Given** the same step
**When** abuse limits are set
**Then** the defaults are 20 messages per visitor per hour and a daily cap of what the hosting reserve funds, never over 500; zero, negative or unaffordable values are refused with the reason; turning protection off needs an explicit confirmation after a warning that an open link can drain credits (FR70)
**And** the agent states that Vercel's free plan is personal and non-commercial
**And** for a local-only bot the defaults are 20 messages per visitor per hour and a daily cap of 500, not tied to the hosting reserve, which it doesn't use; zero or negative values are refused

**Given** a design change
**When** it is applied
**Then** a new numbered preview ("Preview 3") opens with the chat working on practice-side questions, with **Approve and deploy**, **Change something** and **Skip the website**; design changes never alter behavior, answers, labels or safety controls (FR41, UX-DR38)
**And** **Skip the website** is shown only when a live target exists

**Given** **Skip the website**
**When** it is chosen
**Then** the live target is removed with no Vercel deploy; if the local bundle wasn't a target and the `doctor` hardware check passed, it is gated in the vault with a parity check before shipping, without any backward step; this is the local target's first gate run, paid from the Story 6.6 reservation and not a re-run; if it fails, the local target doesn't ship, the bot is marked "not deployed" and the run goes on to the report card and clean finish; if the local bundle isn't available the agent warns that the bot will have no way to run and asks to confirm (FR40, edge case)

**Given** the stage-8 definition of done
**When** the design is approved or skipped and limits are set
**Then** stage 8 is committed

### Story 8.9: Local Docker bundle

As a builder,
I want my bot as a Docker bundle I can run on my own computer,
So that it works even without hosting.

**Acceptance Criteria:**

**Given** a local target that passed the gate
**When** the bundle is built
**Then** it is a Docker Compose bundle with the llama.cpp server running the gated `Q8_0` file, the runtime, the static site and SQLite volumes for index, sessions and transcripts; its manifest records the gate tuple and this build's image digest, architecture and backend (FR37, SH-2)

**Given** the bundle
**When** it ships
**Then** parity is bound to its digest and must have passed; `.env*` files are excluded and the image passes the secret scan

**Given** a customer-data bundle's first run
**When** it starts
**Then** a launcher asks for the live-data credential in the terminal with echo off, writes it to an owner-only file outside the bundle mounted read-only, and the entrypoint refuses to start without it, tested on Mac, Windows and Linux

**Given** the runtime server in the bundle
**When** messages arrive
**Then** the per-visitor rate limit and daily cap are enforced before any model work, with counters in `SessionStore` (AD-14)

**Given** local transcripts
**When** they are viewed
**Then** they are deleted after 30 days on start-up and on a schedule, the viewer listens only on `127.0.0.1`, and an Export step hands a transcript to the hand-off target

### Story 8.10: Live front desk, limits and hosting meter

As a builder,
I want a cheap always-on front desk that guards my GPU and credits,
So that spam or a busy day can't run up costs.

**Acceptance Criteria:**

**Given** a spike of 1,000 writes with forced restarts on SQLite on a Modal Volume with one front-desk writer
**When** counters are compared
**Then** there are no lost or double counts, or the store moves to the fallback behind the same port (initiative open question)

**Given** the CPU front desk (at most one container)
**When** a request arrives
**Then** it checks the rate limit, the daily cap and the hosting reserve before waking the GPU; visitors are keyed by a front-desk-signed browser token plus a hashed network prefix, so a cleared cookie doesn't reset the limit and spoofed headers are ignored (FR70, AD-14)

**Given** a wake request
**When** the front desk allows it
**Then** it allows at most one wake per visitor per 10 minutes, writes the charge (cold start + request time + billed idle window) before the wake starts, and refuses to wake with "Demo paused — limit reached" if a worst-case wake no longer fits the reserve (SH-3)

**Given** a one-time credit
**When** its expiry date arrives
**Then** the front desk pauses the bot unless the builder chose paid hosting

**Given** page loads and status polls
**When** they arrive
**Then** they reach only the front desk and never wake the GPU

### Story 8.11: Live deploy with rollback

As a builder,
I want my bot deployed to a shareable link, or cleanly rolled back if anything fails,
So that I never pay for a half-deployed bot.

**Acceptance Criteria:**

**Given** a live target that passed the gate and an approved site
**When** deploy runs as write-ahead intents
**Then** it reserves the Vercel project URL (adding a suffix if the name is taken), deploys the provider app (front desk plus scale-to-zero GPU on a T4 or L4 serving the gated tuple) with that origin allow-listed, measures cold-start p99 by direct wakes, deploys the site with its timeout above that p99, and runs a canary smoke test on the public URL (FR38, SH-3)

**Given** too few wakes to measure p99
**When** deploy measures it
**Then** it runs extra direct wakes up to a cap and uses the worst observed value (edge case)

**Given** the canary
**When** it runs
**Then** a fixed question outside every test set checks the answer, sources, Demo label and limit headers, and its transcript and counters are removed with a one-time token, its cost charged to the meter

**Given** any deploy failure
**When** rollback runs
**Then** the site is removed and the app stopped, the kit confirms no compute is left running and lists any stored items with their cost; if something can't be stopped, the builder is told its cost and how to stop it (FR38)

**Given** a re-ship of a working bot
**When** it deploys
**Then** it goes blue/green so a failed re-ship never takes the working bot down

**Given** a failed or absent target
**When** ship runs
**Then** only gate-passed tuples deploy; with no targets left, no deploy runs and the bot is marked "not deployed" (FR36, SH-4)

**Given** the stage-9 definition of done
**When** each passing target is deployed with nothing billable left after any failure
**Then** stage 9 is committed with `ship/deploy.json`

## Epic 9: Report card, GitHub and clean finish

The builder gets an honest report card, a README evaluation and a transcript viewer. If they chose to push, the project goes to GitHub after a scan. Every run ends with a clean finish and one final message.

### Story 9.1: One facts snapshot and the field checklist

As a reviewer,
I want every number on the report card to come from one recorded source,
So that the report card and README can never disagree.

**Acceptance Criteria:**

**Given** each stage's typed `facts.<stage>` section in `ship/report/facts.json`
**When** the report sub-stage runs
**Then** it only aggregates, in order: deploy → scan → append final facts (deploy records) → freeze `facts.json` → render (SH-5, AD-20)

**Given** stage 11 with a push choice
**When** the repo is created
**Then** the repo name (and any later rewrite) is appended as a new facts version, the report card, README and static copies are re-rendered before the push, and footers are re-matched; a local-only bot keeps the stage-10 version

**Given** the per-bot-type FR42 field list in `contract/`
**When** stage 10 checks its definition of done
**Then** it fails if any applicable field is missing

**Given** a history rewrite after `facts.json` is frozen
**When** it happens
**Then** the rewrite is appended as a new facts version, the report card and README are re-rendered, and footers are re-matched (edge case)

### Story 9.2: Report card page

As a business owner,
I want a report card I can read in ten seconds and a developer can check line by line,
So that I know exactly how good my bot is.

**Acceptance Criteria:**

**Given** frozen facts
**When** `ship/report/report-card.html` and `.md` are rendered
**Then** the order is: header with Demo label; verdict card (✓ "Passed its final exam" or ✗ "Not shipped", three headline numbers, link, total cost); final exam table per target with score, pass mark, pass count, margin of error and result plus "What this means"; the 11-step timeline with attempts and commit IDs, failed attempts shown; what it can't do; money and tokens per stage; technical details collapsed; the facts-hash footer (FR42, UX-DR39)

**Given** pass and fail
**When** they are shown
**Then** they are always a mark plus "Passed" or "Below pass mark", never color alone; tables have header cells; technical terms use the fixed builder words with the technical name in brackets once (UX-DR41)

**Given** the page
**When** it is opened offline or printed
**Then** it loads nothing from other sites and prints in a light version with links written out

**Given** a "not shipped" bot
**When** the report card renders
**Then** it says so plainly first, then the top 3 causes and most helpful change, with every attempt and failed category shown

### Story 9.3: Bot README evaluation and the full case list

As a reviewer,
I want the bot's README to show its whole evaluation, failures included,
So that I can check every claim myself.

**Acceptance Criteria:**

**Given** frozen facts
**When** the README Evaluation section renders
**Then** it holds a per-target gate table (score, pass mark, pass count, margin of error, result), every stage check, the demo-only statement, honest limits, the build mode, and the per-stage commit list (SH-6, FR43)

**Given** the exam is retired (after the final gate run, or when the bot ends "not shipped" or the builder exits)
**When** the vault's `release` endpoint (implemented in this story; it answers only for a retired exam) answers
**Then** `EVALUATION.md` lists every case of the shipped run by its run ID: the question (whole conversation for multi-turn), expected behavior, result over 3 seeds and failure type, with personal data redacted (fingerprinted demo data exempt)
**And** `EVALUATION.md` is committed only after the staged-file scan, and pushed only after the push scan (FR43)

**Given** a private repo or no repo
**When** stage 10 renders the report
**Then** a static copy of the report card and evaluation is uploaded to the live site as static files (no runtime redeploy) and written to the local bundle's `report/` folder, which the bundle's site serves from outside the parity-bound image, so "How this bot was tested" works on every shipped target; a public repo serves it directly

**Given** the README and report card
**When** both are rendered
**Then** both carry the same `facts.json` hash footer

### Story 9.4: Transcript viewer

As a builder or hand-off person,
I want to read recorded chats safely,
So that I can follow up on what a customer asked.

**Acceptance Criteria:**

**Given** a deployed bot
**When** viewer keys are issued
**Then** the builder and the hand-off target each get their own key, stored as a hash, sent only in request headers, compared in constant time, rate-limited, and rotatable or revocable without a redeploy; keys are added to the scan patterns (FR71, SH-8)

**Given** the viewer page (front desk for live, `127.0.0.1` for local)
**When** it opens
**Then** it shows a labelled "Viewer key" password field with show/hide that works with password managers; the key stays in page memory only and never in the address (UX-DR40)

**Given** a valid key
**When** the list shows
**Then** each row has date and time, the first question on one line, an outcome tag (Answered, I don't know, Passed to your team, Limit reached, Error) and "deleted in N days"; filter chips by outcome; hand-offs pinned until opened

**Given** an open chat
**When** the detail shows
**Then** it is plain text with sources, redaction marks such as "[phone removed]", "Verified by the order email" instead of the form, the hand-off summary, the transcript ID, and **Export** on the local version

**Given** a rejected, revoked or rate-limited key, no chats, or a deleted chat
**When** that state occurs
**Then** the exact EXPERIENCE.md copy is shown; the layout is two panes above 980 px and stacked below

### Story 9.5: GitHub push with scans

As a builder who chose a push option,
I want my project pushed safely,
So that I have a public or private record without leaking anything.

**Acceptance Criteria:**

**Given** "push once at the end"
**When** stage 11 runs
**Then** the repo and one-repo key are set up as in Story 2.11 and the broad login is signed out before the push; with "push each stage" only the last stages' commits are pushed, then the remote is checked against local history (FR43, SH-7)

**Given** any push
**When** it is about to run
**Then** a secret and customer-data scan runs on the commit and the full git history and stops on any finding, telling the builder what was found

**Given** a needed history rewrite or force-push
**When** it is proposed
**Then** it happens only after the builder confirms; the gate baseline and committed hashes are re-pointed to the rewritten commits, the old-to-new mapping is logged, and the report card notes it

**Given** a secret found in already-pushed history
**When** it is detected
**Then** it is treated as exposed; the builder must rotate it, and the pipeline doesn't use it again until the builder confirms the rotation

**Given** the stage-11 definition of done
**When** the push is clean or the builder chose local only
**Then** stage 11 is committed

### Story 9.6: Clean finish and the final message

As a builder,
I want every run to end tidily with everything I need in one message,
So that no access lingers and I know how to stop any cost.

**Acceptance Criteria:**

**Given** any end state (shipped, not shipped or exited)
**When** the clean finish runs
**Then** in order: finish any rollback (listing anything that couldn't be confirmed stopped, with its link); confirm nothing runs unintentionally in the main workspace or the vault; delete provider scratch (DPO checkpoints, losing indexes, temporary volumes) and unneeded secrets; revoke the deploy key and delete its local private key unless the builder keeps them; sign out of CLI tools and list app authorizations to revoke on each provider site; leave the doorbell key with instructions for `factory vault disconnect` (FR63, SH-9)

**Given** the clean finish is done
**When** the final message is sent
**Then** it contains, in order: the outcome sentence, the bot's link, the bundle path, the report card, the repo and pushed commits, awake hours left, how to stop the live bot as a command in a code block, and what was cleaned up plus anything to revoke by hand with links; no question follows unless something still needs the builder (UX-DR42)

## Epic 10: Train and prove the shared model

The maintainer clears the licenses, builds the training businesses and the customer simulator, fine-tunes the shared model, and runs its one-time proof against the base model.

### Story 10.1: License gate

As a maintainer,
I want every model and component license checked before any training data exists,
So that the factory and its weights can be released under Apache 2.0.

**Acceptance Criteria:**

**Given** the student model (Qwen3.5-4B), the teacher, the checker models, the injection suites and every adopted component
**When** the license gate runs
**Then** each license is recorded with its terms, and a fallback student and fallback teacher are named in advance (FR59)

**Given** the base model's license
**When** it is checked
**Then** the record confirms whether the fine-tuned weights and bot adapters may be released under Apache 2.0 (FR72)

**Given** no recorded license check
**When** training-data generation is started
**Then** it refuses to start

### Story 10.2: Evidence records and rendered decisions

As a maintainer,
I want every lab experiment to leave a record that the README is rendered from,
So that every technique choice, win or loss, is published and checkable.

**Acceptance Criteria:**

**Given** a lab experiment
**When** it finishes
**Then** it writes an evidence record to `lab/evidence/`: what was compared, candidates, data and split IDs, scores with margins of error, the winner and one plain sentence on why (AD-28)

**Given** a kit release
**When** the render script runs
**Then** it renders the factory README's Evaluation and Why these techniques sections plus `docs/EVALUATION.md` and `docs/DECISIONS.md` from the records, with losers and failed experiments shown in the same detail (FR66)

**Given** a ladder entry or default in `kit/ladders/` or `contract/constants.yaml` with no linked evidence record or still marked `provisional: true`, or a README out of date with the records
**When** the release check runs
**Then** it fails

### Story 10.3: Training businesses and data splits

As a maintainer,
I want 30–50 realistic businesses to train on, split cleanly,
So that the shared model learns general support behavior without seeing any test.

**Acceptance Criteria:**

**Given** the business set
**When** it is built
**Then** it has 30–50 businesses, mostly fictional and hand-built with a static site and, for commerce, a seeded store; real businesses enter only with recorded permission, public content only and no customer data (FR53, AD-17)

**Given** the splits
**When** they are drawn
**Then** train, dev and evaluation are split by business, never by question; demo businesses are never in training; at least 3 businesses are held out for the proof, and a sealed final split of the shared behavior set is carved before the first training run and stored in the maintainer's own exam vault; every result records its split draw ID

### Story 10.4: Customer simulator and teacher runs

As a maintainer,
I want training conversations made by running the real pipeline with a teacher model and simulated customers,
So that the model learns from realistic, checked behavior.

**Acceptance Criteria:**

**Given** each training business
**When** the teacher runs
**Then** a large open Qwen3.5 teacher plays the owner in the real interview and then plays the bot, through the current pipeline

**Given** the customer simulator
**When** it generates customers
**Then** it draws from versioned templates in a fixed, published mix of normal, edge-case, off-topic and attack customers

**Given** generated conversations
**When** they are filtered
**Then** only those passing automated checks are kept, with a minimum kept per behavior (call tools before answering, say "I don't know" when retrieval is weak, hand off, resist injection, keep replies short); no coding agent writes training text (FR53)

**Given** the training data
**When** the overlap scan runs
**Then** no demo-business content, frozen-set or dev-set case appears in it

### Story 10.5: Fine-tune and publish the shared model

As a maintainer,
I want the fine-tuned model published with a manifest,
So that every builder downloads exactly the same model.

**Acceptance Criteria:**

**Given** the train env
**When** the SFT job runs on the provider
**Then** each retrain cycle is scored only on the held-out split of the shared behavior set, and the cycle count is recorded (FR54)

**Given** a chosen model
**When** it is published
**Then** the lab publishes it publicly (no Hugging Face account needed to download) with a `base_model_manifest`: model ID, revision, weights hash, license record and the `contract/` version it was trained with (AD-19)

**Given** a manifest bump
**When** the kit consumes it
**Then** dependent outputs are marked stale (Story 7.11)

### Story 10.6: One-time fine-tune proof

As a reviewer,
I want a single, pre-registered head-to-head between the fine-tuned and base models,
So that I can see whether fine-tuning was worth it.

**Acceptance Criteria:**

**Given** the analysis plan (the ≥5-point bar on correct-and-grounded as a paired 95% CI, no worse on IDK, false refusal, tool calls, injection and leaks, case counts, decoding settings and the two tests)
**When** it is ready
**Then** it is committed publicly before the proof runs (FR54)

**Given** the last training run is done
**When** the proof runs once
**Then** both models, with equal prompt effort for the base, are scored on the sealed final split and on at least 3 held-out businesses built end to end through the factory and scored by their gates

**Given** the result
**When** it is published
**Then** the factory README shows the per-category table with confidence intervals for both tests, every case including failures, the retrain-cycle count and why each training choice was made; if the fine-tune misses, the result is still published, and another round needs a new sealed split and a new pre-registered plan

### Story 10.7: Ladder tuning and the release bar

As a maintainer,
I want the stage thresholds and margins tuned on training businesses and a release bar enforced,
So that a kit release reliably builds bots that pass.

**Acceptance Criteria:**

**Given** the training businesses
**When** ladders are tuned
**Then** the values in `build.yaml`, `testgen.yaml` and `optimize.yaml` (including the rehearsal δ(n) table, calibrated so rehearsal-passing bots pass the gate first try at least 90% of the time) are frozen per release, each linked to an evidence record (AD-5, OP-7)

**Given** at least 10 businesses not used to tune the ladders
**When** the first-try gate pass rate is measured
**Then** a kit release requires at least 9 of 10, published with its confidence interval (TG-9, FR60)

**Given** checker and paraphrase-judge models
**When** they are evaluated
**Then** their label error rates and near-duplicate recall are measured on hand-labelled cases and published

## Epic 11: Demo bots and public proof

The maintainer ships both demo bots with the Gemini 4 head-to-head, outside questions, the factory scorecard and an honest README.

### Story 11.1: Demo 1: Second Brain Labs knowledge bot

As a reviewer,
I want a working SaaS knowledge-bot demo built on a real public website,
So that I can try the factory's output myself.

**Acceptance Criteria:**

**Given** the factory pipeline is complete (PRD §6.3 steps 1–4)
**When** Demo 1 is built
**Then** it is a SaaS knowledge bot on Second Brain Labs' public content, built through the same pipeline and gate at demo case counts (300/100/60), with every DPO recipe run (FR32, FR27)

**Given** the test cases
**When** they are written
**Then** the maintainer writes them in the customer's voice, the dev set is kept separate, and the report card notes the possible author bias (FR57)

**Given** the demo
**When** it ships
**Then** the "Unofficial build, not affiliated with Second Brain Labs" label appears in the chat, website and report card; its repo is public; if the company objects, the demo is renamed, its sources swapped and the gate re-run (FR50)

### Story 11.2: Demo 2: Shopify dev-store customer-data bot

As a reviewer,
I want an e-commerce demo that looks up orders safely,
So that I can see verification and leak protection work.

**Acceptance Criteria:**

**Given** a Shopify dev store seeded from a seed file
**When** Demo 2 is built
**Then** it is an e-commerce customer-data bot whose expected order facts are computed in code from the seed (FR58)

**Given** any gate run
**When** it starts
**Then** the store is reset to the seed, and the run aborts if the store doesn't match; the seed hash is on the report card

**Given** the exam
**When** it is assembled
**Then** factory-generated leak and injection tests are added to the maintainer's questions

### Story 11.3: Demo judge and sealed confirmation set

As a reviewer,
I want demo answers also scored by an independent judge that has been shown to agree with humans,
So that the demo numbers are trustworthy.

**Acceptance Criteria:**

**Given** a judge model whose family differs from Qwen, Gemini and any pair-picking model, pinned by version
**When** it is validated against 50–75 blind hand-labelled cases
**Then** Cohen's kappa is computed per category with its confidence interval and must reach 0.7 in every category; if any falls short, no gate numbers are published until that category's rubric is fixed (FR33)

**Given** the code-based scorer on the demos
**When** its agreement with the hand labels is measured
**Then** it is published, and below 90% every builder report card carries "scores may under-count correct answers" until fixed

**Given** each demo bot after its last gate run
**When** the sealed confirmation set in the maintainer's vault is run exactly once
**Then** its result is published as is beside the gate result and does not block launch (FR30)

### Story 11.4: Gemini 4 head-to-head

As a reviewer,
I want each demo compared with a Gemini 4 bot on quality, cost and speed,
So that I can check the "same quality, far cheaper" claim.

**Acceptance Criteria:**

**Given** the gate file and full analysis plan (CI test, case counts, decoding, cost method)
**When** they are ready
**Then** they are committed publicly with a timestamp and linked from the factory README before any run on a demo's frozen set (FR55)

**Given** a Gemini 4 bot
**When** it is built
**Then** it uses the same frozen set, snapshot, retrieval, tools, prompts, rules, judge and number of re-runs, with the model version pinned; with no seed support, 3 calls run at the pinned temperature; Gemini errors are retried and logged, and persistent errors are reported, not dropped (edge case)

**Given** the results
**When** non-inferiority is tested
**Then** "same quality" means the paired 95% CI lower bound for (factory − Gemini) is above −5 points on correct-and-grounded and on every other category; if missed, the demo still launches with the honest result

**Given** the cost table
**When** it is built
**Then** it shows cost per 1,000 conversations of a fixed published length: the local bundle's energy cost plus hardware share (at 8 and 24 hours a day) against the dated Gemini 4 list price, a cloud-equivalent row, the live hosting cost row including cold starts, one-time training and DPO costs separately, and time to first word and full answer (median and p95); the one-fifth claim is stated only if it holds on the cloud-equivalent row too

### Story 11.5: Outside questions

As a reviewer,
I want questions from people outside the project tested on each demo,
So that the maintainer's own test cases aren't the only check.

**Acceptance Criteria:**

**Given** each demo
**When** outside questions are collected
**Then** there are at least 20, at least 10 of them multi-turn, reported separately from the frozen set (FR56)

### Story 11.6: Factory scorecard

As a reviewer,
I want published measures of the factory itself,
So that I can judge how hands-off, fast and reproducible it is.

**Acceptance Criteria:**

**Given** timestamped CLI and agent logs
**When** the scorecard is computed
**Then** it reports builder hands-on minutes per build (one-time setup separate), time to a passing bot and fix rounds (FR60)

**Given** a fresh clone with the same settings, snapshot and exam held constant by hash
**When** it is run 3 times
**Then** the scores fall within ±2 points, and the spread is published with its confidence interval

**Given** the first-try gate pass rate from Story 10.7
**When** the scorecard is published
**Then** it appears with its confidence interval

**Given** at least 3 repeat builds per coding agent
**When** consistency is measured
**Then** the spread within each agent is reported beside the spread between agents; this story is first to cut, with Claude Code results only as the fallback (PRD §6.2)

### Story 11.7: Honest factory README and demo hosting

As a reviewer,
I want a README that proves the claims in 60 seconds and states every limit,
So that I can trust the project.

**Acceptance Criteria:**

**Given** the factory README
**When** it is rendered at release
**Then** it opens with a 60-second proof (live demo links, a static fallback of a recorded walkthrough and published report cards, and the Gemini 4 quality-and-cost table); states that generated bots are demo-only; lists v1 limits (fixed `0000` code, no LLM judge for builder bots, demo-mode only, no re-indexing, a paid coding-agent plan needed); names Claude Code as recommended and others best-effort; links demo report cards and the pre-registered plans; tells builders to build only for sites they own or may use; states how exams are kept apart and that a builder can open their own vault (FR66)

**Given** the demo bots' live links
**When** they are hosted
**Then** they run on the maintainer's free tier with FR70 abuse protection, the GPU kept warm only during scheduled demo windows, and the "waking up" countdown outside them

**Given** each release
**When** it is cut
**Then** it records the coding-agent version tested with and rechecks Modal, Vercel and Gemini terms
