---
name: 'Stage spine — Build (stage 4)'
type: architecture-spine
purpose: build-substrate
altitude: epic
paradigm: 'pipes-and-filters inside the stage: clean → scan → route → chunk → screen → enrich → index → probe → configure → seal'
scope: 'Stage 4 Build: knowledge snapshot, retrieval defaults and self-check, injection screening, safety level, secret and PII scans'
status: final
created: '2026-11-30'
updated: '2026-11-30'
binds: [FR-20, FR-21, FR-22, FR-23, FR-34, FR-44, FR-45, FR-46, FR-47, FR-51, FR-63, FR-68, AD-1, AD-2, AD-3, AD-4, AD-5, AD-6, AD-7, AD-8, AD-9, AD-10, AD-11, AD-12, AD-13, AD-14, AD-15, AD-18, AD-19, AD-20, AD-22]
sources:
  - ../architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
  - ../../research/technical-learning-resources-for-designing-an-slm-2026-11-29/resource.md
companions: [../explainer-notes.md]
---

# Architecture Spine — Build (stage 4)

## Design Paradigm

Inside the stage, the work is a fixed chain of filters. Each filter reads the previous filter's output and writes only its own. The order is itself a rule (BD-1): nothing leaves the builder's machine or reaches a model before it has been scanned and screened.

```mermaid
flowchart LR
  A[data/ sources] --> B[clean + normalize] --> C[secret + PII scan, redact] --> D[page-type router] --> E[chunk]
  E --> F[injection screen] --> G[provider job: labels + probes] --> H[embed + index]
  H --> I[probe self-check]
  I -->|DoD met| J[safety level + adapters] --> K[final scan of all outputs] --> L[manifest + canary] --> M[snapshot/&lt;snapshot_id&gt;/]
  I -->|check fails| N[next ladder technique] --> D
```

## Inherited Invariants

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-2 | initiative spine | Only the snapshot builder writes `snapshot/`. Versions are content-addressed, and `optimize` may call the builder for settings-scope techniques. |
| AD-3, AD-20 | initiative spine | The runner writes the gate commitment and the budget ledger. Build emits `facts.build` for the report card. |
| AD-4, AD-5 | initiative spine | Checks, cause codes and ladders live in `kit/ladders/build.yaml` and are frozen per release. |
| AD-7 | initiative spine | The frozen-set generator runs in the exam vault. It receives the probes and their hash as declared inputs, for its near-duplicate check (parent amended). |
| AD-9 | initiative spine | `contract/` owns the score definition and permitted range of the weak-retrieval threshold. The calibrated value lives in the manifest (parent amended). |
| AD-10, AD-11 | initiative spine | One SQLite file per version, with a manifest and a canary. Every retrieval technique is a `contract/` option. |
| AD-12, AD-22 | initiative spine | Customer data never enters the snapshot. Demo verification is allowed only with the demo flag, and the fingerprint is checked at build. |
| AD-13 | initiative spine | One shared scanner and redactor, and public pages only. |
| AD-15, AD-18 | initiative spine | LLM-heavy work runs through `ComputeProvider`. Indexing runs in the serve env. |
| AD-19 | initiative spine | A base-model manifest bump marks build's model-derived outputs stale (parent amended). |

## Invariants & Rules

### BD-1 — Fixed chain order: scan and screen before anything leaves

- **Binds:** FR-20, FR-22, FR-51, AD-13, AD-15
- **Prevents:** secrets or personal data reaching the compute provider or being baked into labels, probes and the index; unscreened text reaching a model
- **Rule:**
  - **Order:** clean → secret and PII scan with redaction → route → chunk → injection screen → provider job (labels and probes, on screened chunks only) → embed and index → probe checks → safety level → final scan → manifest → seal.
  - **Final scan:** covers derived outputs, the generated prompt, the per-bot rules, the config and the bundle file list.

### BD-2 — Hashes and IDs

- **Binds:** FR-20, FR-34, FR-45, AD-11, AD-19
- **Prevents:** retrieval tuning changing the content hash; snapshot ID collisions; broken references across versions
- **Rule:**
  - **`content_hash`:** covers only the normalized, redacted cleaned documents, and is stable under any settings change.
  - **`settings_hash`:** covers:
    - the router rules and per-type chunking options
    - the `contract/` tokenizer
    - label and probe generation settings
    - the base-model manifest hash and the vLLM version
    - embedder and reranker weight hashes
    - the resolved retrieval config
    - the detector revision and threshold
    - the scanner version
    - library versions
  - **`snapshot_id`:** equal to `H(content_hash, settings_hash)`.
  - **Chunk IDs:** valid only within one snapshot version.
  - **References:** every durable reference (probes, frozen-set gold sources, citations in the report card) is `{source_id, char_span}`, matched to chunks by overlap.

### BD-3 — Probes are their own artifact

- **Binds:** AD-6, AD-7, FR-34
- **Prevents:** probes leaking into the frozen set; probe scores that can't be compared across versions; easy probes that make retrieval look better than it is
- **Rule:**
  - **Storage:** probes are stored at `snapshot/probes/<probe_hash>/` and keyed by `content_hash` plus the probe settings, so they are reused across snapshot versions. Probes never ship in a bundle.
  - **Answerable probes:** paraphrased away from the chunk's wording.
  - **Unanswerable probes:** include in-scope near misses, not only off-topic questions.
  - **Gate commitment:** the runner commits the probe hash beside the content hash. The exam vault's frozen-set generator takes the probes and this hash as inputs for its near-duplicate check (AD-7).

### BD-4 — Rule-based page-type router and bounded chunks

- **Binds:** BD-2, BD-5
- **Prevents:** non-deterministic chunking; customer data slipping in as a "table"; synthetic text with no source
- **Rule:**
  - **Router:** a pure rule function that assigns each cleaned page one type, which picks its default cut:
    - `faq`: one Q+A per chunk
    - `product`: one product per chunk
    - `policy`: by heading, then about 200 tokens
    - `table`: one row per chunk, headers repeated
    - `other`: about 200 tokens, sentence-safe
  - **Data class:** every source carries a `data_class`. Anything other than `business_content` fails closed at ingestion.
  - **Chunk limits:** token counts use the `contract/` tokenizer, and the hard maximum is 512 tokens.
  - **Context label:** every chunk carries its source, its heading path and the label *"From: <page> › <section>"*.
  - **Fact rewriting and topic-shift cutting:** rewritten facts are retrieval aids only and always point back to their source span, which is what gets cited. Topic-shift cutting uses a fixed reference embedder.

### BD-5 — Checks, thresholds and ladders

- **Binds:** AD-4, AD-5, AD-9, AD-10
- **Prevents:** weak retrieval passing forward; techniques that fork the runtime; optimize undoing build's quality floor
- **Rule:**
  - **Initial values:** the values below are tuned by the maintainer on the training businesses, then frozen.
  - **Techniques are `contract/` options:** every technique is a named, parameterised option in `contract/`'s retrieval config, so the runtime and both model adapters run the same code. Query-time model calls (query rewrite, multi-query, the sufficiency check) are declared and count toward rate limits.
  - **Ladder row tags:** every ladder row is tagged with `scope`, either `content` (build only) or `settings` (build or optimize).
  - **Probe floor:** `optimize` may only select snapshot versions that still pass the probe floor below, or, after a BD-12 proceed, versions no worse than the proceeded baseline.
  - **Cause mapping:** causes come from a deterministic mapping of the failed checks.

| Check | Threshold | Cause code | Ladder, in order (scope) |
| --- | --- | --- | --- |
| Probe recall@20 after fusion | ≥ 95% | `BUILD_SEMANTIC_MISS` | next embedder (settings) → query rewrite (settings) → multi-query (settings) |
| Probe hit@5 after rerank | ≥ 90% | `BUILD_RANKING_MISS` | rerank pool 50 (settings) → next reranker (settings) |
| Exact-term probe hit@5 | ≥ 95% | `BUILD_EXACT_TERM_MISS` | raise BM25 weight (settings) → separate title and code index (settings) |
| Probe misses where the gold span is split across chunks, or the chunk lacks its heading terms | ≤ 3% of probes | `BUILD_CONTEXT_LOST` | better labels (settings) → small-to-big (settings) → topic-shift chunking (settings) → 400-token chunks (settings) → fact rewriting (settings) |
| Top-5 hits from boilerplate or duplicate pages | < 5% | `BUILD_NOISY_SOURCE` | stricter cleaning (content) → near-duplicate removal (content) |
| Unanswerable probes caught | ≥ 90% caught, ≤ 10% false refusal | `BUILD_ABSTAIN_OVERLAP` | recalibrate threshold within the contract range (settings) → model sufficiency check (settings) → stop with a data-gap report |
| Injection screen false positives on this business's chunks | ≤ 2% of chunks quarantined | `BUILD_SCREEN_OVERREACH` | recalibrate the detector threshold within range (settings) → next detector candidate (settings) → stop and list the quarantined sources |

- **Duplicate pages:** a hit on any chunk in the gold span's duplicate group counts as a hit.

### BD-6 — Injection screening

- **Binds:** FR-51, FR-63, AD-13
- **Prevents:** indirect injection through the business's own content; hidden payloads beyond the detector's window
- **Rule:**
  - **Detector slot:** the detector is a slot. Its candidates are listed in `build.yaml`, each with a pinned revision. A candidate is used only if it passes the BD-5 screen check and catches planted injections in the lab fixtures.
  - **Screening:** the detector runs over the full final chunk text in overlapping windows, after hidden-text and special-token stripping. Flagged chunks are quarantined: excluded from the index and listed in `facts.build`. They also feed the coverage report, so lost content counts as a data gap.
  - **Runtime:** the same detector config is recorded in the manifest and screens customer messages as one layer. `contract/` escapes delimiters in retrieved text.
  - **Gate testing:** the gate measures the model's own injection resistance with the detector bypassed at the `Retrieval` port output, and reports the detector score separately. The test-and-gate spine applies this (TG-7).

### BD-7 — Safety level fixes which adapters exist

- **Binds:** FR-21, AD-10, AD-12, AD-22
- **Prevents:** a knowledge bot that can reach customer data; a customer-data bot running on mock verification by accident
- **Rule:**
  - **Knowledge bots:** a knowledge bot has no `CustomerRecords` or `Verification` adapter. It fails the build if `data/` holds live-data credentials or tool config.
  - **Customer-data bots:** a customer-data build needs the production `Verification` variant unless the demo flag is set. With the demo flag, the test-data fingerprint is checked at build.
  - **Scope probe:** the live-data read-only scope probe is re-run if it is older than the current `data/` hash.

### BD-8 — Scans run with no builder prompts

- **Binds:** FR-20, FR-22, FR-23, FR-47, FR-68, AD-3, AD-20
- **Prevents:** build prompting the builder; inconsistent scanners; redacting the hand-off contact
- **Rule:**
  - **Scanner:** one versioned scanner and redactor in `contract/`, with its hash in the manifest, used by build, bundle and push. A planted-secret fixture test runs in CI.
  - **Secrets:** a secret fails the build, and the failure names the location. `.env*` files are always excluded.
  - **Personal data:** redacted automatically and listed. Contacts named in the bot spec, such as the hand-off email, are kept automatically.
  - **Ledger:** decisions are keyed by source hash plus match fingerprint, so a decision isn't asked again on a re-run.
  - **Spending:** build spends only from the build allowance pre-approved in the runner's budget ledger at setup. Label and probe outputs are cached per chunk, so ladder re-runs don't pay twice.

### BD-9 — Manifest, canary and runtime safety

- **Binds:** AD-9, AD-11, FR-20
- **Prevents:** the runtime and the kit disagreeing on retrieval settings; numeric drift across CPU and GPU; FTS5 query-syntax injection
- **Rule:**
  - **Manifest contents:**
    - `content_hash`, `settings_hash`, `probe_hash` and `index_file_hash`
    - `index_schema_version`
    - the fully resolved `retrieval_config`, including embedder prefixes, pooling, metric, fusion parameters and the threshold value
    - the detector config
    - the scanner hash
  - **Runtime:** reads only the manifest, never `kit/`. It opens the index read-only, and customer text reaches FTS5 only through the `contract/` query sanitizer.
  - **Canary:** the embedder runs in fp32 for indexing and the canary. The check is cosine ≥ 0.999 per probe text plus an identical top-k order, as defined in `contract/`.
  - **Gate commitment:** the runner writes the content hash and probe hash to the gate commitment, and `test` aborts on any hash mismatch.

### BD-10 — A full retrieval tournament on every build

- **Binds:** AD-4, AD-5, AD-10, AD-18, FR-64, BD-5
- **Prevents:** shipping one fixed recipe that suits some businesses and fails others; scoring one code path and shipping another; a winner that only looks good on the probes it was picked with
- **Rule:**
  - **Eligibility:** a tournament candidate must meet all four of these:
    - it is a named `contract/` retrieval option
    - its index lives in the bot's one SQLite file
    - it loads under the serve-env lockfile
    - it passes the canary

    The eligible families are:
    - chunking: page-type default, small-to-big, topic-shift, 400-token
    - pipelines: in-house hybrid with rerank, late-interaction (ColBERT-style) multi-vector, learned-sparse (SPLADE-style) with rerank, contextual labels on or off

    LlamaIndex and Haystack are lab reference baselines only and never run in a build. Every candidate is scored through the real `sqlite_hybrid` adapter.
  - **Probe split:** probes are split by intent cluster into `select` (about 60%) and `confirm` (about 40%).
    1. Pick the best chunking with the default pipeline, on `select`.
    2. Pick the best pipeline on that chunking, on `select`.
    3. Run the BD-5 checks on the top 2 finalists, on `confirm` only.

    Pass/fail and the manifest scores come only from `confirm`. If a finalist's `select` and `confirm` scores differ by more than the contract tolerance, it is treated as overfit and the next finalist is tried.
  - **Winner:** the highest `confirm` score that meets every BD-5 threshold. Results within one confidence interval count as a tie, broken in a fixed order of cheaper first, then lower index size.
  - **Cost and limits:** the worst-case cost is computed before step 1. The caps are 3 chunkings, 4 pipelines and 2 finalists. If the cost exceeds the build share of the model-work cap (AD-26), candidates are pruned in a fixed order, cheapest kept first, without asking the builder. Labels are cached per chunking.
  - **Determinism:** `tournament.json` (candidates, seeds, tie-break order, scores) goes into the manifest and the settings hash. Scratch indexes stay in temporary storage, and only the winner is written, through the snapshot builder.
  - **After the tournament:** `optimize` never re-runs it. If a finalist passes, the agent moves on without asking the builder. If none passes, the BD-5 fix ladder runs.

### BD-11 — Probe sources and per-type templates

- **Binds:** BD-1, BD-3, FR-10, FR-11, FR-30
- **Prevents:** one generic quiz that misses how customers really ask; builder questions leaking toward the frozen set; suggested questions counted as real customer evidence
- **Rule:**
  - **Clustering at interview close:** when the interview closes, the runner clusters the builder's questions deterministically into `spec/question_clusters.json`. That covers both the real customer questions and the agent-suggested ones the builder approved. Each cluster is marked either `probe` or `frozen`, and at least a third of the real-question clusters are `frozen`.
  - **What probes may use:** only `probe`-side clusters, expanded by the agent, plus:
    - per-page-type templates (FAQ paraphrase, product attributes, policy conditions and numbers, table lookups)
    - customer styles: keywords, typos (made by code, not the model), vague questions
    - cross-page questions
    - follow-up questions that need the earlier turn, testing the `contract/` history-aware query rewriting
    - in-scope near misses
  - **Source tags:** every probe carries a `source` tag, and `builder_suggested` never counts as customer-language evidence.
  - **Scanning:** builder text passes the BD-1 scan before any provider job.
  - **Cross-page check:** a cross-page probe passes only if both gold spans are in the top 10, and the check needs at least 80%. Its cause is `BUILD_MULTI_HOP_MISS`, with the ladder: search twice → split the question → domain-tuned embedder (lab-provided, settings scope).

### BD-12 — Stop and ask, for quality causes only

- **Binds:** AD-4, AD-20, FR-17, FR-23, FR-29, FR-32, FR-61, FR-69
- **Prevents:** silently shipping weak retrieval; blocking the builder with no way forward; "proceed" being used to bypass safety, conflict or data-minimum rules
- **Rule:**
  - **Triggers:** every trigger maps to a named cause code. A stop happens when no finalist or ladder attempt meets the thresholds, or on a detected problem: data gap, unreadable documents, contradicting sources or too little content.
  - **Explanation:** build explains in plain words, giving the top causes and the most helpful fix.
  - **Proceed:** offered only for causes marked `proceedable: true` in `build.yaml`, which are quality causes. Safety, integrity, conflict, missing-live-connection and below-minimum causes offer only fix, pause or exit.
    - Proceed is allowed at most once per stage per restart.
    - It records `floor_waived` with the waived checks in the manifest and on the report card.
    - `optimize` then requires "no worse than the proceeded baseline". Thresholds are never changed, and the release gate still decides.
  - **Fix:** a restart recorded by the runner. It re-enters at gather or interview, increments the restart counter, and regenerates the frozen set under a new ID if one exists (FR-69).
  - **Record:** every choice is appended to `decisions.jsonl`. A successful build never prompts.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Source ID | SHA-256 of the normalized source URL or document path, full width |
| Reference | `{source_id, char_span: [start, end]}` over the redacted cleaned text |
| Probe record | `{probe_id, ref, question, kind: answerable\|unanswerable_near\|unanswerable_off\|exact_term}` |
| Page type and data class | `faq`, `product`, `policy`, `table`, `other`; `business_content` is the only data class accepted |
| Ladder file | `kit/ladders/build.yaml`, with `schema_version`; each row has `scope` |

## Stack

| Name | Version |
| --- | --- |
| Injection detector | slot: candidates in `build.yaml` with pinned revisions (see Deferred) |
| sqlite-vec | 0.1.9, exact pin (pre-1.0, so breaking changes are possible) |

Everything else is inherited from the initiative spine's Stack.

## Open Questions

| Question | Resolve by |
| --- | --- |
| Which maintained injection detector passes BD-5 and BD-6? `protectai/deberta-v3-base-prompt-injection-v2` is archived. `vektor-guard-v2` (Apache-2.0) is unverified. Prompt Guard 2 is gated, which conflicts with "no HF account". | Lab evaluation on the training businesses' chunks plus planted fixtures |
| Do sqlite-vec loading on macOS, Windows and Linux and the KNN speed at the largest expected corpus work? | A small spike before the build stage is implemented |

## Deferred

| Item | Why it can wait |
| --- | --- |
| Exact tournament candidate list, finalist count and reranker CPU latency budget | Filled in `build.yaml` by the maintainer on the training businesses, under BD-10. |
| Probe sample size | Tuned for tight error bars on the BD-5 checks. |
| Chunks passed to the model (K) | Needs the model; tuned in `optimize` on the dev set. |
| Crawl and parsing, `data_class` tagging at intake | Stage 3 (gather) spine. |
| Gate injection measurement details | Testgen and gate stage spine (constraint from BD-6). |
| Medium and low reviewer findings | `reviews/`; story-level. |
