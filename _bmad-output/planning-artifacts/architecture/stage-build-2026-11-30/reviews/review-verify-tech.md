# Review: technology verification, Stage 4 Build spine (2026-11-30)

Method: ~9 web lookups. Confidence labels: CONFIRMED, PARTIAL (secondary sources only), UNCONFIRMED (not verified; flagged, not asserted wrong).
Overall: the spine commits to named tech without recording any evidence; the injection detector choice is the weakest. The retrieval stack is feasible but unpinned and several pieces were left unverified.

## Findings

### F1. HIGH - Injection detector protectai/deberta-v3-base-prompt-injection-v2 (BD-6)
- Issue (CONFIRMED on model card): Apache-2.0 license is fine, but the card says the project is archived and no longer maintained, so no fixes will arrive. It is English-only, does not detect jailbreaks, truncates at 512 tokens (chunks and long messages need windowing), and the card does not address indirect injection, which is exactly BD-6's build-time use (scanning business web content). The card also warns about false positives on system-prompt-like text.
- Issue (PARTIAL, 2026 arXiv re-evaluations): false-positive rates are strongly distribution dependent. One re-evaluation reports ProtectAI v2 flagging 30.1% of benign AgentDojo tool outputs and 66.9% of tau-bench JSON, but only 0.5% of web pages and 1.2% of emails. Another reports about 5% FPR in-distribution. No source tested FAQ or policy/business-boilerplate text (imperatives like "you must", "ignore if", "contact us"), which is the spine's corpus. A build-time false positive silently drops legitimate FAQ chunks, which hurts probe recall and is invisible beyond the report facts.
- Issue: runtime use on customer messages is an in-distribution use, but PINT-style scores (about 79%) show a detector that misses a lot; the spine treats it as "one layer", which is right, but the threshold has no calibration step.
- Evidence: https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2 ; https://arxiv.org/pdf/2610.03448 ; https://arxiv.org/pdf/2602.14161 ; https://github.com/CheckPointSW/pint-benchmark ; https://arxiv.org/pdf/2505.03574
- Fix: (a) record archived status as an accepted risk and pin a revision hash now, not "at implementation"; (b) at build, do not hard-drop flagged chunks: quarantine and list them, and calibrate the threshold on the business's own chunks (target flagged fraction, with a ladder entry for a high flag rate); (c) window chunks over 512 tokens; (d) add Prompt Guard 2 (86M) as a named fallback candidate in build.yaml and run a small bake-off on FAQ/policy text before freezing; (e) add a BUILD check for the flagged-chunk rate.

### F2. HIGH - sqlite-vec is pre-v1 and the version is unpinned (AD-10/AD-11, Stack)
- Issue (CONFIRMED): README states "pre-v1, so expect breaking changes". Releases continue in 2026 (0.1.7 to 0.1.9 stable, 0.1.10 alpha) per piwheels, so it is alive, but breaking changes are possible. The Stack table omits the version, and BD-3 hashes "library versions" into settings while the snapshot file format (vec0 tables) is tied to the extension version, so an upgrade can invalidate old snapshots.
- Issue (UNCONFIRMED): brute-force KNN scale limits and Python extension loading (stock macOS Python builds often disable `enable_load_extension`) were not verified. The user's own Mac is the implied target.
- Evidence: https://github.com/asg017/sqlite-vec ; https://www.piwheels.org/project/sqlite-vec/
- Fix: pin an exact version in the Stack and record it in the manifest; add a spike in the first story: load the extension on the target OS/Python, KNN latency at the expected corpus ceiling (state a max chunk count); state a snapshot-compat rule on extension upgrade.

### F3. MEDIUM - FTS5 + sqlite-vec RRF is feasible but not "built in" (AD-10)
- Issue (PARTIAL): feasibility is supported by Alex Garcia's SQL pattern (via Simon Willison) and a 200-line tutorial; RRF fuses by rank, avoiding score incomparability. But there is no library: the fusion, weights (BD-5 "raise BM25 weight") and rerank pool are hand-written. The spine does not name RRF k (commonly 60) or the weight representation. Also FTS5 default tokenization hurts exact-term probes (codes, prices like "$19.99", SKUs); BD-5's exact-term check will fail unless the tokenizer is chosen (unicode61 with tokenchars, or trigram).
- Evidence: https://simonwillison.net/2024/Oct/4/hybrid-full-text-search-and-vector-search-with-sqlite/ ; https://dev.to/soytuber/building-a-hybrid-rag-in-200-lines-sqlite-fts5-sqlite-vec-rrf-38h1
- Fix: state RRF k and weight parameters as settings-hash members; specify the FTS5 tokenizer and a code/SKU handling step; add it to the first spike.

### F4. MEDIUM - Cross-encoder reranker on CPU: candidates unvalidated (BD-5 ladder)
- Issue (PARTIAL): sources disagree widely. ms-marco-MiniLM-L-6-v2 is about 0.5 to 5 ms per pair via ONNX; bge-reranker-v2-m3 (568M params) was reported at about 20.9 s for 30 candidates at length 256 in one blog (untuned, unquantized) and about 286 ms for 200 candidates in a paper on different hardware. The ladder step "rerank pool 50 → next reranker candidate" assumes the heavier candidate fits the CPU budget; that is unmeasured. Candidate list is deferred, so nothing is wrong yet, but the latency budget is missing. Also ms-marco MiniLM is English and trained on web-search passages; multilingual shops need another candidate.
- Evidence: https://qdrant.tech/blog/oxidizing-cross-encoders/index.md ; https://arxiv.org/pdf/2605.06132 ; https://mixpeek.com/curated-lists/best-rerankers.md
- Fix: add a rerank latency budget (p95 for pool 50 on target CPU) to the BD-5 DoD; make ONNX/INT8 MiniLM-class default and bge-v2-m3 an opt-in rung only if measured under budget; record license per candidate.

### F5. MEDIUM - PII (Presidio) and secret scanning are not named in the spine (BD-8, AD-13)
- Issue: BD-8 and AD-13 refer to "the scans" and "the shared redactor" with no tool. Presidio: PyPI analyzer 2.2.362 (2026-03-15), Python >=3.10,<3.14, requires a spaCy model download (en_core_web_lg about 400 MB; sm works but lower recall); later builds (2.2.363/364) and a move to a community org "Data Privacy Stack" are reported by secondary sources only (UNCONFIRMED). Presidio recall on business text (names, addresses) is mediocre and regex-based for emails/phones; BD-8's "business contact details may be kept" needs an allowlist, since Presidio will flag the business's own phone/email on every page. For secrets: detect-secrets (Yelp, file-oriented, Apache-2.0) fits a Python pipeline scanning cleaned text; gitleaks/trufflehog are Go binaries aimed at git history (trufflehog adds live verification, which would call external APIs, a privacy issue). Maintenance claims for detect-secrets come from one secondary blog (PARTIAL).
- Evidence: https://pypi.org/project/presidio-analyzer ; https://microsoft.github.io/presidio/analyzer/nlp_engines/spacy_stanza ; https://appsecsanta.com/secret-scanning-tools ; https://tech-insider.org/trufflehog-vs-gitleaks-vs-gitguardian-2026/
- Fix: name the tools and versions in Stack (e.g. presidio-analyzer pinned plus a named spaCy model; detect-secrets or gitleaks run in no-verify/offline mode on cleaned text); add a business-contact allowlist rule; confirm detect-secrets repository activity directly before pinning.

### F6. MEDIUM - Chunking tools are asserted, not sourced (BD-4, BD-5 ladder)
- Issue (UNCONFIRMED): no research was recorded for page-type routing, "small-to-big", "topic-shift chunking" or "fact rewriting"; my lookups did not cover them, so no claim of correctness either way. Concerns: "about 200 tokens" default is a design choice with no evidence cited; "one row per chunk with headers repeated" for tables can create thousands of near-identical chunks; the page-type router has no named classifier (rules? LLM?) and mis-routing is the dominant failure mode; the contextual "From: page › section" label is a lightweight variant of contextual retrieval (Anthropic reported large retrieval gains from LLM-written context, not path strings), yet BD-2 runs labels via an LLM job.
- Fix: cite sources for each ladder technique in the explainer; specify the router mechanism (URL/heading/HTML rules first, LLM fallback) and a mis-route fallback to "other"; cap table chunk counts.

### F7. LOW - Probe-based self-check has a known bias (BD-1)
- Issue: probes generated from a chunk by an LLM share vocabulary with that chunk, inflating recall@20 and hit@5 (lexical leakage), so the 95%/90% thresholds are optimistic. Thresholds are described as tuned on training businesses, which is appropriate, but this bias is not acknowledged. (Reasoning, not web-verified.)
- Fix: instruct paraphrase-style probes and report the exact-term kind separately (already done); note the optimism in the explainer.

### F8. LOW - Spine does not record evidence or retrieval dates
- Issue: no "verified on" date or source links for any Stack item; the tech Stack has only two rows.
- Fix: add a Stack evidence column (URL, date, license, last release) for detector, sqlite-vec, SQLite version, embedder, reranker, Presidio, secret scanner.

## Not verified within the call budget
SQLite FTS5 availability in the stock Python build; sqlite-vec scale limits; Anthropic contextual retrieval and small-to-big tooling (e.g. LlamaIndex/LangChain parent-document retrievers); embedder candidates; current Presidio release on PyPI beyond 2.2.362; Prompt Guard 2 licence terms (Llama community licence) for the fallback.
