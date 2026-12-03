# Adversarial review: Build stage spine (stage 4)

Target: `stage-build-2026-11-30/ARCHITECTURE-SPINE.md` (status draft). Parent: initiative spine (AD-1..AD-23). PRD: FR-20..23, FR-34, FR-44..46, FR-51.
Reviewer stance: every pair below obeys all BDs and all inherited ADs as written, yet builds incompatibly. Ratings: C critical, H high, M medium, L low.

Verdict: the spine's central hashing and ID scheme (BD-3, chunk ID, `probes.jsonl` inside `snapshot/<id>/`) contradicts FR-20 and breaks testgen/gate; and its ordering (LLM job before scan, detector not in the chain) leaves the secret/PII/injection promises unenforced.

---

## Part 1: Compatible-by-the-letter, incompatible-in-build pairs

### C1. Build vs optimize retrieval tuning: chunk boundaries are in the content hash AND chunking is a settings knob
- BD-3 puts "chunk boundaries and chunk IDs" in the content hash and also puts "chunking strategy per page type" in the settings hash. The same fact is counted in both hashes.
- AD-2 lets `optimize` call the builder "with allow-listed retrieval settings". BD-5's ladders include 400-token chunks, small-to-big, topic-shift chunking. If any of those is allow-listed, optimize changes the content hash. That violates FR-20 ("retrieval tuning ... doesn't change the content hash") and makes AD-2 mark testgen, the frozen-set hash commitment and gate stale.
- If none is allow-listed, BD-5 ladders are unusable by optimize and the split is undeclared.
- Also: `snapshot/<id>/` is "content-addressed" (parent conventions: snapshot ID is its content hash). Two versions with the same content hash and different settings collide on the same directory, or one overwrites the other.
- Cleaning ladder steps ("stricter boilerplate removal", "near-duplicate page removal") change cleaned text, so they also change the content hash. Fine inside build before commit, fatal if optimize may invoke them.
- **Proposed BD-3 (replace):** content hash covers normalized cleaned documents only (text plus source IDs plus page types). Chunk boundaries, chunk IDs, labels, embeddings, probes and index are settings-derived. `snapshot_id = H(content_hash || settings_hash)`. The `build.yaml` ladder tags every technique `scope: content` (build only, before the gate-file commit) or `scope: settings` (callable by optimize). Optimize may call the builder only with `scope: settings` techniques. A `scope: content` step after the commit is a restart recommendation (AD-4).

### C2. Build vs testgen vs gate vs probes: chunk IDs are not stable, yet gold references and citations use them
- Conventions say chunk ID `<source-hash-8>:<ordinal>` is "stable across settings changes". It is not: changing chunk size, router choice or small-to-big changes ordinals; changing the cleaning step changes the source hash if it is taken after cleaning. 8 hex chars is a 32-bit prefix; two identical sources (duplicate pages) give one prefix and colliding ordinals.
- FR-34 requires "whether the right source was retrieved" per frozen question. Testgen writes gold references against one snapshot version. If optimize selects another version with different chunking, gold chunk IDs point at nothing, so the retrieval score is wrong or zero, and a miss is mislabelled "retrieval miss" instead of an answer error.
- Probes (`chunk_id` in the probe record) break the same way. Probes of version A cannot score version B, so tuning compares different exams.
- **Proposed BD-4a:** gold and probe references are `{source_id, char_start, char_end}` over the cleaned document (stable under the C1 content hash). A chunk "contains" a reference when its span overlaps at least 50% of it. Chunk IDs are per-version only, `H(snapshot_id, source_id, ordinal)` with full 128-bit hex (display-shortened), and are never stored in tests/ or probes. `Retrieval` returns `{chunk_id, source_id, span, score}` so the gate can score FR-34 with the same overlap rule.

### C3. Build vs ComputeProvider vs scanner: ordering sends unscanned data to a third party and bakes PII/secrets into derived artifacts
- The pipeline diagram runs probe/label generation (BD-2, provider job) before "secret + PII scan" (BD-8). AD-13's stated purpose is that secrets and customer PII never reach third parties; a source document containing a key or a customer email goes to Modal before anything checks it.
- Labels and probes are LLM outputs derived from the unredacted chunk. After BD-8 redacts the source, the labels, probes, embeddings and index still hold the PII ("What is Jane Doe's phone?"). Redaction after indexing changes cleaned text, so (C1) content hash, chunks, labels, probes and index are all invalid, but the diagram has no loop for it. `probes.jsonl` sits in `snapshot/<id>/` and ships.
- **Proposed BD-8 (reorder + tighten):** scan and redact run on cleaned text immediately after `clean` and before the page router and before any provider job. Redaction and builder keep/remove decisions are resolved there, so the content hash is final before anything derives from it. A second scan runs over every derived output (labels, probes, rewritten facts, manifest) before the snapshot is sealed; a hit fails the build. No chunk text leaves the builder machine until the first scan is clean.

### C4. Build vs runtime Retrieval adapter vs contract: ladder techniques change runtime behaviour and index schema outside `contract/`
- BD-5 ladders include query rewrite, multi-query, "model sufficiency check", small-to-big (parent lookup), "separate title and code index", weighted BM25 in RRF, rerank pool 50. Each is runtime behaviour or index layout. AD-9/AD-11 say fusion and scoring code and prompt assembly live in `contract/` and an adapter conformance test checks parity; AD-10 says engine and vendor code live in adapters and core is the same on both targets.
- Query rewrite, multi-query and the sufficiency check need model calls. They cannot sit in the `Retrieval` adapter (an adapter calling the `Model` port breaks the hexagon, and the calls bypass AD-14 rate-limit counting and the AD-9 prompt-hash conformance). Placing them in the core is a per-bot behavioural fork, which AD-10 forbids.
- Weighted RRF is not in AD-11's "RRF" as written. A "separate title and code index" is a different SQLite schema that the runtime adapter must know about. The gate's FR-35 "test what ships" cannot hold if the shipped retrieval path differs from the one the conformance test covers.
- **Proposed BD-5b:** every ladder technique that has a runtime effect is a named, parameterised option in `contract/` (fusion weights, rerank pool, parent-lookup, query-expansion mode, sufficiency check), implemented once in contract/core code, and enabled through the manifest's `retrieval_config`. Index layout options are enumerated by `manifest.index_schema_version`. Techniques that issue Model calls at query time are declared with their call count so AD-14 counts them and the conformance test covers them. A technique not in `contract/` cannot be a ladder entry.

### H1. Build vs testgen vs vault: probes in `snapshot/`, an overlap check that cannot run where it says
- BD-1: "`testgen`'s near-duplicate check runs against the probes". AD-7: testgen's only inputs are `spec/` and the snapshot content hash, and the frozen set never exists on the builder machine. The probes are therefore a third, undeclared input to the vault job (or the check runs builder-side against frozen content, which AD-7 forbids). Either the AD-7 input list or BD-1 is wrong.
- The check also biases the frozen set: excluding frozen items near probes removes the questions about exactly the sampled chunks, so the exam under-covers what retrieval was tuned on and reports retrieval optimistic or pessimistic depending on sampling.
- Ownership: probes are written by a provider job inside `snapshot/<id>/` (owned by the snapshot builder) but are meant to be reused by optimize across versions. Regenerated probes per version make scores incomparable; copied ones carry stale chunk IDs (C2).
- **Proposed BD-1:** probes are a separate content-addressed artifact `snapshot/<content_hash>/probes/<probe_settings_hash>.jsonl` written once per (content hash, probe settings) and reused by every settings version of that content. Their hash is an explicit input of testgen (and listed in AD-7's inputs by an amendment note). Overlap is measured and reported by the vault, with a threshold, and a hit rewrites the frozen question rather than deleting the topic. Probes never enter the runtime bundle, with a build assertion on bundle contents.

### H2. Build vs indirect injection: the detector is not in the chain and runs on text the LLM already consumed
- BD-6 appears nowhere in the Design Paradigm chain. The ladder step "fact rewriting" and the LLM-written labels (BD-2) produce text after any screening could have occurred, and the label/probe LLM reads raw, unscreened chunks (it can itself be injected, and its output flows into the index and FTS).
- The detector is DeBERTa with a 512-token window. A 400-token chunk plus label can exceed it, and a customer message can pad past it so the payload is truncated away.
- "Clean" is undefined: hidden text (display:none, aria-hidden, HTML comments, alt text), zero-width and Unicode tag characters, homoglyphs, and chat-template strings (`<|im_start|>`, delimiter lookalikes) pass through. Delimited-data prompting (AD-9) fails when chunk text contains the delimiter or a special token string.
- Excluding flagged chunks silently drops business content; nothing reconciles it with coverage (FR-17) or hand-off (FR-47).
- **Proposed BD-6 (tighten):**
  1. Chain order: clean (strip invisible/hidden text, normalise Unicode, neutralise special-token and delimiter strings) → scan → route → chunk → **detector on the final indexed text of every chunk after all LLM transforms** → index.
  2. Detector input is windowed over the full chunk (any window above threshold flags); runtime screens customer messages with the same windowing and applies a max-length cap before detection.
  3. The label/probe job receives only chunks that already passed the detector.
  4. Detector exclusions are written to report facts with source IDs and are fed back to the coverage check: a topic that loses its only chunk becomes a candidate accepted gap (decision recorded) so the bot hands off rather than guessing.
  5. `contract/` owns delimiter escaping at assembly time, tested with chunks containing the delimiter and special tokens.

### H3. Build detector vs gate injection test (FR-51, FR-35)
- FR-51's indirect case is "planted in indexed sources". With BD-6 the planted source is excluded from the index, so the gate's injection score measures the detector, not the model, or the test builds a different snapshot (detector off) and FR-35 "test what ships" is false.
- **Proposed rule:** gate indirect-injection cases are injected at the `Retrieval` port output (a test overlay through the same prompt assembly) with the detector bypassed, and a separate set measures detector catch rate on the build path. The report card shows both numbers separately.

### H4. Build vs AD-22 vs AD-12: BD-7's "Verification configured" is satisfied by the demo variant
- BD-7 customer-data DoD: "Verification is configured". AD-22's demo variant accepts `0000`. A real customer-data bot with the demo adapter "configured" passes BD-7.
- AD-22 requires the demo-dataset fingerprint to be checked at build; the stage spine never mentions it (and AD-22 is not in `binds`). The scope probe (AD-12) is run at connection setup, possibly stages earlier; BD-7 says only "passed", with no freshness or hash.
- The safety level comes from the spec, but nothing cross-checks it against `data/`/live-data credentials. A knowledge bot whose bundle lacks the adapters but whose `data/` or tool schemas still include customer-record tools or CSVs passes BD-7 as written.
- **Proposed BD-7 (extend):**
  - Adapter variant must be `production` unless the spec's demo flag is set; if set, the dataset fingerprint is verified at build and recorded.
  - The read-only scope probe result is recorded in the manifest with credential-fingerprint and timestamp and re-run at build if older than the connection or on credential change.
  - Build fails when `spec.bot_type=knowledge` and any live-data credential, customer dataset or tool schema exists; tool schemas in the assembled prompt are derived from the safety level, not from files present.
  - The fingerprinted synthetic demo dataset is the only allow-listed PII exception in the AD-13 scan; real data never is.

### H5. Build vs FR-22 and AD-13: scan scope narrowed from PRD
- FR-22: a planted secret in the bot's prompt, logs, tool results or the deployable bundle fails the build, and `.env` is excluded from the bundle and the push. BD-8 gates only "the snapshot". Prompt assembly, per-bot rules, logs, tool results and bundle are not scanned in the build stage; AD-13 runs the whole-project scan at push and bundle-build, which is stage 8-11, not "the build fails".
- Two scanners can disagree: the build scanner and AD-13's push scanner have no stated shared ruleset, so build passes and push blocks (or the reverse).
- **Proposed BD-8b:** one scanner and versioned ruleset in `contract/`, used by build and by the AD-13 gate; the manifest records `scanner_ruleset_hash`. Build scans the assembled system prompt, per-bot rules, config, the manifest and the would-be bundle file list, asserts `.env` and key files are absent, and a planted-secret test fixture lives in the stage's tests (FR-22 testability).

### H6. Build vs FR-23 and AD-15: "zero builder prompts" vs cost consent, secret confirmation and PII keep decisions
- FR-23: a successful build needs zero builder prompts. BD-2 shows a cost estimate "first" (consent), and BD-8 asks the builder to confirm or remove documents and to keep business contacts. Those are prompts. The PRD itself has the tension (FR-20/22 vs FR-23); the spine resolves nothing.
- Every ladder re-run (new chunking → new labels) repeats the provider job; nothing caps cumulative spend per build or reserves it in the AD-3 ledger.
- Business contact details (support email, phone) occur on nearly every page and are the hand-off target; redacting them breaks FR-47 and answers ("contact [REDACTED]").
- **Proposed BD-2/BD-8 (extend):**
  - Cost is pre-approved at stage 1/2 as a build allowance recorded in the AD-3 ledger; build reserves the maximum for `attempt_cap` provider jobs up front and shows no prompt. A job beyond the allowance is a stop with plain-language explanation (FR-23's second sentence), not a prompt.
  - Hand-off email, phone and business contacts in `spec/` are auto-keep (recorded in the ledger as `rule: spec_contact`), so zero prompts is the normal path. Anything else is a documented stop-and-ask state, not part of a "successful build".
  - Ledger entries for keep/remove are keyed by `{source_hash, match_fingerprint}` so a changed document invalidates the approval and a rebuild does not re-ask.
  - Label/probe cache keys are per chunk (`H(chunk_text, generation_settings, model_hash)`), so a ladder step that does not change a chunk's text does not respend.

### H7. Build vs optimize ladder ownership (AD-4)
- AD-4: causes owned by another stage stop the run. BD-5 cause codes are `BUILD_*` and optimize "retrieval tuning" uses `build.yaml`. So either optimize applies a build-owned cause (AD-4 violation) or retrieval tuning is a dead path.
- BD-5's selection basis conflicts: build DoD is probes; AD-4/AD-6 say best attempt is chosen by dev-set score. A snapshot version optimize selects on dev score may fail the probe floor; one that passes the probe floor may be worse on dev.
- `BUILD_CONTEXT_LOST` has no threshold ("—") and is "judged via" the same probe checks that also fire `BUILD_SEMANTIC_MISS`/`BUILD_RANKING_MISS`, so there is no deterministic cause mapping; the agent picks which ladder to walk (improvising, contrary to AD-5).
- The metric definitions disagree: "recall@20 after fusion" vs ladder "rerank pool 50"; hit is "the probe's chunk", so duplicate FAQ chunks count as misses.
- **Proposed BD-5 (tighten):** (a) each ladder row carries `callable_by: [build]` or `[build, optimize]`; optimize ladders are `OPT_RETRIEVAL_*` codes defined in `optimize.yaml` and reuse build techniques by reference. (b) Any snapshot version optimize may select must record BD-5 results and pass the floor; selection among eligible versions is by dev score. (c) Cause mapping is a deterministic table over probe attributes (e.g. gold span present in the answerable probe's source chunk but missing from top-20 → SEMANTIC_MISS; present in top-20, absent from top-5 post-rerank → RANKING_MISS; probe whose question terms are absent from the source chunk but present in its label/parent → CONTEXT_LOST) with the highest-priority cause first. (d) A probe hit counts if any chunk in the same duplicate group (near-identical text) is retrieved. (e) Define the fusion depth and rerank pool in the metric names.

### H8. Two chunking strategies: topic-shift and fact-rewriting break determinism, tokenization and provenance
- BD-3 says boundaries "are deterministic". Topic-shift chunking uses embedder similarity, so boundaries depend on the embedder; swapping the embedder (first BD-5 ladder) moves boundaries. Token counts (200, 400) use an unspecified tokenizer: the embedder's, the shared model's, or a whitespace count. Candidates differ.
- The router "assigns each page exactly one type" with no rule on how; an LLM-based or fuzzy router makes types, and therefore boundaries, nondeterministic. Misrouted customer CSVs ("table" → one row per chunk) put customer data into the snapshot before the scan can notice.
- "Fact rewriting" creates synthetic text that is not in the sources. FR-44 requires answering from sources, FR-45 requires the shown source to be the one retrieved; a rewritten chunk has no source span, so citations and gold references (C2) fail, and the LLM output makes the content hash non-deterministic.
- Max-size is unbounded: one-Q+A or one-product chunks over the embedder's max sequence length are silently truncated at embedding time.
- **Proposed BD-4 (tighten):** one tokenizer in `contract/` (the base model's) for all chunk-size arithmetic; topic-shift segmentation uses a fixed reference embedder, not the candidate embedder, and its identity is in the settings hash. The router is a pure rule function over `data/` metadata (source type, DOM/structure features), with its version in the settings hash; `data/` items carry a `data_class` and build ingests only `public` or `business` classes (customer-looking tables fail closed). Rewritten facts are stored as derived retrieval aids keyed to a source span: the index points to the source chunk, and the prompt shows source text only. Every chunk has a hard max (≤ embedder max sequence length minus label), with a sentence-safe split fallback.

### H9. Build vs runtime Retrieval: index schema and query-side details are not in the manifest; FTS5 query injection
- Runtime imports only `contract/` (parent). The embedder choice, query/passage prefixes (e5/bge conventions), pooling, normalisation, distance metric, FTS5 tokenizer, RRF k and weights, pool size, threshold and detector config all live in `kit/ladders/build.yaml`. A shipped bot has no `kit/`; the manifest must be self-describing. The stage spine lists the weak-retrieval threshold and detector version in the manifest but not the rest.
- A customer message passed raw into an FTS5 `MATCH` can inject query syntax (column filters, `NEAR`, `*`, unbalanced quotes → errors or behaviour changes); nothing in contract/ prevents it.
- **Proposed BD-3b / BD-9 (new):** the manifest embeds a resolved `retrieval_config` (embedder id and weight hash, prefixes, pooling, dim, metric, tokenizer, fusion params, rerank model and pool, threshold and the score it applies to, detector id/revision/threshold, `index_schema_version`, `ladder_hash`, `scanner_ruleset_hash`). The manifest schema is in `contract/schemas/` (stage spine only extends AD-11's field list informally). A contract-owned query sanitizer converts user text into quoted literal terms before FTS5, with a test corpus of operator strings; the index is opened read-only.

### H10. Build vs lab shared model: labels and probes written by a model that is not in the settings hash and not in AD-19's staleness
- BD-2 uses "the shared model at temperature 0 and a fixed seed". BD-3's settings hash lists "label and probe generation settings" but not the model's weights hash. AD-19: a base-model manifest bump marks optimize and everything downstream stale, not build, so a bump leaves labels and probes generated by an outdated model with no signal.
- Temperature 0 and a fixed seed do not give bitwise-reproducible outputs across GPU types, batch sizes or vLLM versions. Two rebuilds can have equal content hash and settings hash and differ in index bytes; the canary tests only a few fixed embeddings, not the index.
- **Proposed BD-3c:** settings hash includes `base_model_manifest` weights hash, vLLM version and the generation parameters. AD-19 clarifications: a manifest bump also marks build's derived outputs (not content) stale. The manifest adds `index_file_hash`, and the cache is the source of truth: derived outputs are reproduced from cache by key, never regenerated on a cache hit. FR-20's "same settings → same settings hash" is explicitly about the hash of inputs, not outputs.

### H11. Local build vs live/local runtime: canary and threshold across hardware
- Index is embedded on the builder CPU (BD-2); the live target embeds queries on GPU (bf16) and local on CPU. AD-11's canary says "refuses an index whose canary doesn't match its own computation", with no tolerance. Exact float equality fails across devices and torch versions, so either the check always fails (bot never starts) or someone adds a loose tolerance, defeating it.
- The rerank score scale, the RRF-fused score and cosine are not interchangeable, so "the weak-retrieval threshold" is undefined: which score? A threshold calibrated on CPU reranker scores can flip near the boundary on GPU.
- **Proposed BD-11:** `contract/` defines the canary comparison (cosine ≥ 0.999 on L2-normalised vectors and equal top-k order on the canary corpus) and runs the embedder in fp32 for canary and indexing on every target. The threshold is defined on one named score (rerank score, with its calibration device recorded), and the conformance test includes threshold-boundary cases on both adapters.

### H12. Build vs gate: FR-20 gate-file commit, abort-on-mismatch and report facts have no owner
- FR-20 requires the content hash be committed in the gate file before optimization, the settings hash recorded per gate run, and `test` abort on mismatch. AD-2 says build writes `snapshot/` only and gate writes `gate/`; the committed gate file is not assigned. The report card (AD-20) needs build facts in a typed section; the stage spine names only the detector exclusions.
- **Proposed BD-12:** build emits `facts.build` (content hash, settings hash, snapshot ID, BD-5 results with error bars, threshold, detector exclusions, scan summary, redaction list, ledger IDs) to `ship/report/facts.json` via the runner. The runner writes the gate-file commitment (content hash plus probe hash) at the optimize boundary; `test` aborts on any mismatch of content hash, settings hash or `snapshot_id`.

### H13. Weak-retrieval threshold calibrated on easy negatives and owned in two places
- The unanswerable probes are "topics outside the bot spec's scope", the easiest class. The real failure is the in-scope question the sources don't cover (near-miss). A threshold calibrated on far-off negatives passes the ≥ 90% catch check and ships a permissive threshold; the false-refusal ≤ 10% side is measured on answerable probes written from the chunk text itself (lexically biased, high scores). The check is weaker than the gate it is meant to feed.
- AD-9 says `contract/` alone defines the weak-retrieval threshold. BD-5 makes it a per-snapshot calibrated value in the manifest. The shared fine-tune's abstention examples (AD-17, lab) were built with one fixed threshold, so the per-bot value shifts the line between "retrieval weak, abstain" and "retrieval strong, answer" away from what the model was trained for.
- **Proposed BD-5c:** `contract/` defines threshold semantics (score, comparison, abstain behaviour) and a default; the per-snapshot value is a parameter inside a contract-declared range, with the range recorded. Unanswerable probes must include in-scope near-misses (a question about an entity or attribute present in sources but with the answer fact removed or absent) at a stated proportion, and answerable probes get paraphrase/lexical-shift variants before they count toward the false-refusal side.

---

## Part 2: BD vs inherited AD / PRD contradictions and dropped requirements

| # | Item | Type | Rating |
| --- | --- | --- | --- |
| 2.1 | BD-3 content hash includes chunk boundaries vs FR-20 and AD-2 (see C1) | Contradicts PRD | C |
| 2.2 | Chunk ID stability claim vs FR-34 and AD-9 citation format (C2) | Contradicts PRD / weakens AD-9 | C |
| 2.3 | BD-2 order (provider job before scan) vs AD-13 (C3) | Weakens AD | C |
| 2.4 | BD-5 ladders vs AD-9/AD-10 (runtime behaviour outside `contract/`) (C4) | Weakens AD | C |
| 2.5 | BD-1 probes as third input of testgen vs AD-7 inputs "spec/ and snapshot content hash" (H1) | Contradicts AD-7 | H |
| 2.6 | BD-5 weak-retrieval threshold per snapshot vs AD-9 "contract alone defines" (H13) | Weakens AD-9 | H |
| 2.7 | BD-2/BD-8 prompts vs FR-23 zero prompts (H6) | Contradicts PRD | H |
| 2.8 | BD-5 `BUILD_*` causes used by optimize vs AD-4 backward-step rule (H7) | Contradicts AD-4 | H |
| 2.9 | BD-1/BD-5 probe measurement vs AD-4/AD-6 dev-set best attempt (H7) | Weakens AD-4/AD-6 | M |
| 2.10 | `binds` omits AD-22 (fingerprint at build), AD-3 (provider-job intents, ledger reservations), AD-6 (probes vs frozen), AD-7, AD-19 (model staleness), AD-20 (facts, ledger), AD-1/AD-8 (artifact tuple) | Binding gap | H |
| 2.11 | AD-22 build-time fingerprint check dropped; "Verification configured" ambiguous (H4) | Dropped | H |
| 2.12 | FR-22: prompt, logs, tool results, bundle scan and `.env` exclusion reduced to snapshot only (H5) | PRD dropped | H |
| 2.13 | FR-20: gate-file commit of content hash, settings hash per gate run, `test` abort on mismatch; report card records hash (H12) | PRD dropped | H |
| 2.14 | FR-23: plain-language failure explanation, fix within allowed settings (§4.10) not stated as a rule in any BD | PRD dropped | M |
| 2.15 | FR-34: retrieval trace from `Retrieval` for miss-versus-answer-error marking; gold references (C2) | PRD dropped | H |
| 2.16 | FR-45: "source actually retrieved" requires core-side validation that cited chunk IDs belong to the retrieved set; rewritten facts have no source (H8) | PRD gap | M |
| 2.17 | FR-51 indirect: detector exclusion makes gate's planted-source test measure the wrong layer (H3) | PRD gap | H |
| 2.18 | FR-21: "no access to live-data tools" is only enforced by absence of adapters in the bundle, not prompt/tool schema assembly (H4) | Weakens PRD | M |
| 2.19 | FR-20: "customer data never enters the snapshot" enforced by PII scan only; no upstream data-class fail-closed (H8) | Weakens PRD | M |
| 2.20 | Parent convention: cause codes example `RETRIEVAL_EXACT_TERM_MISS` vs stage `BUILD_EXACT_TERM_MISS` | Naming drift | L |
| 2.21 | Working area between filters is not an AD-2 folder, has no owner and is not in the hashed-input rule | AD-2 gap | M |

---

## Part 3: Further findings

### Medium
- **M1. Stage input hashing (AD-2).** Build records hashes of `data/` and `spec/`, but not `build.yaml`/ladder hash, kit version, scanner ruleset, `base_model_manifest` or detector revision. A kit upgrade silently changes thresholds between build and gate. Proposed: record all of them in the build's input list and manifest; a change marks build stale.
- **M2. Detector supply chain.** "Revision pinned at implementation" means the model is fetched by hub name at some point. Proposed: pin by revision hash and weight hash in the manifest, bundle the weights, no network fetch at runtime. Also add it to the Stack and the serve env lockfile (AD-18), and measure its CPU latency within the 16 GB / no-GPU target.
- **M3. Candidate size envelope.** Embedder/reranker candidates and the detector add RAM and latency to a CPU local bundle that must also hold the Q8 model. Proposed: `build.yaml` candidates carry max params and measured p95 latency; the contract defines the hardware envelope and a candidate that exceeds it is not eligible.
- **M4. Probe validity.** Probes are written by the same model, from the same labeled chunk text, that produced the labels, so lexical overlap inflates recall@20 and hit@5; the "Exact-term" probe is listed in the schema but BD-1 never says how it is made. Proposed: mask the label when writing probes, produce exact-term probes by deterministic extraction (prices, codes, names from the cleaned text), and report confidence intervals so the 95%/90% gates are not applied to a sample too small to tell.
- **M5. Table and product chunks.** One row per chunk on a 10,000-row table explodes chunk count and probe sampling; sampling must be stratified by page type or small page types get no probes and pass unmeasured. Proposed: stratified sample with a floor per type, and a cap on chunk count per source.
- **M6. Citation format.** The model must copy `<source-hash-8>:<ordinal>` hex IDs. Hex tokens are error-prone for a 4B model and hallucinated citations then fail the FR-45 check. Proposed (AD-9 owner): per-request short aliases `[1]..[k]` mapped to chunk IDs by the core; the model never sees raw IDs.
- **M7. Demo datasets under the PII scan.** The AD-10 `saas_dataset` adapter's data is fake customer PII; the AD-13 scan would block the bundle. Needs the fingerprinted exception in H4.
- **M8. Unanswerable probe source.** If testgen's frozen generator also reads the spec's out-of-scope list, build probes and frozen IDK items come from the same distribution; threshold calibration then looks good on the gate for the wrong reason. Proposed: build probes draw only from a build-generated out-of-scope list not shared with testgen.
- **M9. Provider failure and resume (AD-3).** BD-2's single job has no write-ahead intent or idempotency tag stated, and "one job" for the whole corpus is not resumable; a failure at 95% repeats the spend. Proposed: shard the job by chunk batch with an intent per batch, resume by cache key.

### Low
- **L1.** Table chunks repeat headers; header text counted in the token budget changes size arithmetic (state it).
- **L2.** Probe records have no `schema_version` or span fields; add (C2 fixes the span part).
- **L3.** The stage spine says "stage's working area" and `<id>` interchangeably with parent snapshot ID; unify naming (`snapshot_id`, `content_hash`, `settings_hash`, `probe_set_hash`).
- **L4.** `schema_version` on `build.yaml` is listed but no compatibility rule says what happens on a mismatch; reject (AD config rule: unknown keys rejected).
- **L5.** Parent convention says cause codes "namespaced by stage", but the example uses `RETRIEVAL_`; align.
- **L6.** The Deferred table puts "probe sample size" in `build.yaml` as a maintainer-set value; add a floor so a small sample cannot make a gate pass on noise.

---

## Summary ranking

| Rating | Count | Items |
| --- | --- | --- |
| Critical | 4 | C1 hash/chunking contradiction, C2 chunk ID and gold reference instability, C3 provider job before scan, C4 ladder techniques outside contract |
| High | 13 | H1 probes owner and overlap check, H2 injection chain, H3 gate injection test, H4 BD-7/AD-22 demo variant, H5 FR-22 scope, H6 zero-prompt, H7 ladder ownership, H8 chunking determinism and rewriting, H9 manifest self-sufficiency and FTS5 injection, H10 shared model staleness, H11 canary tolerance, H12 gate commit and facts, H13 threshold calibration |
| Medium | 9 | M1..M9 plus 2.9, 2.14, 2.16, 2.18, 2.19, 2.21 |
| Low | 6 | L1..L6 |
