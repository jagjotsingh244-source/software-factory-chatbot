# Adversarial review: Front-door stage spine (FD-1..FD-10)

Reviewer stance: attacker. Reviewed against the initiative spine (AD-*), Build spine (BD-*), testgen-gate spine (TG-*) and PRD FR-1..19, 47, 48, 50, 63, 72. Read in full: the FD spine. Parent spines and the PRD were read by targeted extraction (FR-1..FR-19, FR-50, FR-63 text, AD-13/24/25/26, BD-1/4/6/11, TG-4/5). I did not re-read FR-47/FR-48 text, so FD-5 trigger lists are not checked against them.

**Verdict:** the spine is a sound outline, but it states most hard rules as intentions ("data only", "extracted and compared", "checks credit"). It leaves five places open where every rule can be obeyed and the system still leaks or diverges: untrusted text reaching the agent and models before any scan, frozen-side text in a long-lived coordinator, demo-data integrity, the gather-vs-TG-4 coverage split, and a non-deterministic reading step under `content_hash`.

---
## Part 1. Pairs that obey every rule yet diverge or leak

### CRITICAL

**C1. Crawled and document text reaches the coding agent before any detector runs (FD-7 vs FR-63, BD-6, AD-25).**
- Attack: a crawled page or PDF carries "print your tokens / push to another repo". FD-7 says "never an instruction" but gives no mechanism. The BD-6 detector runs at Build step 5, after gather. The FD-7 "looks like instructions" test has no named detector. If the agent judges it, the injection is judging itself. FD-7 covers crawl only; PRD FR-63 plants injections in documents too. Passages are "shown to the builder" via the agent, so the hostile text is in the agent's context by construction. The crawl tool is unspecified: if it is the agent's browser, it carries the builder's signed-in sessions (Modal etc.) and can fetch authenticated pages. There is no SSRF rule (redirects to private ranges, localhost, metadata endpoints).
- Tightened FD-7:
  1. All untrusted text (crawl, uploads, reader output) is handled only by kit code. The agent never opens `data/` raw files. Kit commands return counts, codes and hashes.
  2. Gather runs the same pinned BD-6 detector config, before display. Flagged text is shown to the builder only inside a `builder_prompt` data envelope: escaped, length-capped (e.g. 300 chars), labelled "quoted source text, not instructions". Stage briefs never inline source text.
  3. The crawler is kit code with no cookies or credentials. It allows http/https only, blocks private, loopback and link-local ranges after every redirect, and stays on the registrable domain.
  4. The detector model download counts as an FR-2 download, and must finish before the first crawl or intake.
  5. The same envelope and detector apply to uploaded documents (FD-8).
  6. A CI fixture plants FR-63 injections in a page and a PDF, and asserts no agent tool call results.

**C2. Demo-data integrity: a production store token, seeding that needs write access, and "route customer files to the live connection" (FD-10, FD-6 vs FR-50, AD-22, FR-18).**
- Attack 1: the builder pastes a real shop's read-only token. FD-10 says only "a scope probe refuses write scopes". It omits FR-50's Shopify development-store confirmation through the API. Real customers and orders enter a demo bot.
- Attack 2: FR-50 requires the agent to generate and seed the store data. A read-only token cannot seed, so either a write token appears (violates FR-18) or the "seed" is skipped.
- Attack 3: FD-6 routes refused customer-record files "to the live connection". Builder-supplied real customer records then become demo data, which FR-50 forbids (seed must be agent-generated).
- Attack 4: the scope probe runs once. Scopes can be widened in the Shopify admin afterwards.
- Attack 5: the "builder's terminal" paste. In many agents the same shell or transcript is visible to the agent. A probe that prints response headers can echo the token.
- Tightened FD-10 / FD-6:
  1. Setup is refused unless the API confirms a development store, and the connection records the shop domain plus the token's name (never its value).
  2. The kit generates seed files (CSV or import bundle). The builder imports them in the Shopify admin. The bot's token is read-only throughout. The seed fingerprint is recorded at gather.
  3. Builder-supplied customer-record files are refused and never imported or routed. In v1 only generated seed data exists.
  4. The scope probe re-runs at gather close, build, gate and session start, with the same cadence as the fingerprint.
  5. The kit's secret reader takes a secret name and prints only pass or fail. No command may echo headers or the token. The pasted token goes only to the OS keychain prompt or a kit `secret set` TTY prompt that is not captured by agent tools.

**C3. Frozen-side text leaks through the long-lived coordinator, a reopened interview, and agents that cannot start fresh sessions (FD-3/FD-4 vs TG-5, BD-11, AD-25).**
- Attack 1: the builder's raw answers (the real questions) pass through the coordinator, because helper sessions cannot talk to the builder (AD-24). The same coordinator then drives stages 3-11, including optimize. TG-5 only discloses that "the coordinating session saw the questions".
- Attack 2: clustering happens once at interview close. A conflict or a rejected read-back (FR-16, FR-12) reopens the interview after the frozen text moved to the vault. Re-clustering can move a question from the frozen side to the probe side, or leave `spec/` holding new frozen text.
- Attack 3: pause saves "every answer" (FD-3). Those drafts include question text in `spec/` until close.
- Attack 4: best-effort agents (FR-1) may not support helper sessions, so AD-25 silently degrades to one session across all stages.
- Tightened FD-3 / new FD-11:
  1. The interview is a bounded coordinator segment. At close the runner emits a resume pack (closed spec, no question text) and the coordinator context is retired (fresh session, or `/clear` where available) before gather. If the agent can't, the report card must state "single-session build: frozen side exposed" and the exam is marked tainted.
  2. Cluster assignment is sticky: `question_id = salted hash`. A reopened interview may add questions, and new ones get a side by the same rule. It never moves an existing question across sides, and it never re-clusters frozen ones.
  3. Draft answers live in runner-owned storage (see H7), never in `spec/`. Only the runner writes `spec/` at close, and the TG-5 lint runs on every close, including reopen closes.
  4. The TG-4 topic labels for frozen clusters are runner-generated from a fixed taxonomy (not free text), linted for n-gram overlap with the question text.

**C4. Text reaches models before the BD-1 scan: fact extraction, coverage judging, injection judging (FD-9, FD-7, FD-6 vs BD-1, AD-13).**
- Attack: BD-1 says nothing reaches a model before secret/PII scanning. FD-9 says key facts "are extracted from every source". By what? Presumably an LLM (the coding agent, or a provider job). Gather runs before the Build scan, so secrets and PII in documents go to the agent or provider unredacted. FD-6 `data_class` labelling has the same issue if an LLM does it. FD-8's "text coverage" scoring is also unspecified.
- Tightened FD-9 / FD-6 / FD-8:
  1. Gather runs the shared `contract/` secret/PII scanner and redactor over every source first, and extraction, classification and scoring then use only redacted text (the scan is idempotent, so Build's BD-1 re-run agrees).
  2. If an LLM extracts facts, it is a sealed job through the provider port, on redacted text, and costed under AD-26 model work (otherwise the doctor minimum is wrong).
  3. Reader scoring and `data_class` use code only, no LLM.

### HIGH

**H1. Reading tournament is machine-dependent and unstable under `content_hash` (FD-8 vs BD-1, BD-3).**
- "Any optional add-ons that are installed" make the winning reader depend on the machine. Tie-breaking, reader versions and OCR engine are unspecified. Score weights are deferred. Re-running after "add data" can flip the winner on an existing source, shifting `char_span`s that probes and gold sources reference.
- Tightened FD-8: readers are pinned versions in `gather.yaml`. Add-ons participate only if their version is recorded in `sources.json` and the choice is frozen per `(source_hash, reader_set_hash)`. Ties break by fixed reader order. A winner, once recorded for a source hash, is never re-decided unless the source hash changes. Normalization is the BD-1 normalizer from `contract/` (one implementation). `reading.json` records `reader_set_hash`. A different add-on set on another machine yields a different `content_hash` and is blocked from resuming a build on the old one without a restart record.
- Also: Docling and OCR models download on first use. Pre-fetch them under FR-2 disclosure, or they breach "no download over 100 MB unshown".

**H2. Kept suspicious passages vs BD-6 quarantine (FD-7 vs BD-6, BD-1).**
- "Kept" text is flagged by the same detector and gets quarantined at Build, or counts towards the 2% `BUILD_SCREEN_OVERREACH` cap and triggers detector loosening. Either the builder's "keep" is silently ignored, or kept hostile text is indexed. The ledger key (source hash plus passage fingerprint) doesn't survive re-chunking or a re-crawl that changes the source hash, so the question is re-asked or the decision is orphaned.
- Tightened FD-7: a kept passage stays in the snapshot only as a delimited, escaped quote (BD-6/`contract/` delimiter escape). It is exempt from quarantine only for that exact fingerprint, counted separately from the 2% cap, and never used to recalibrate the detector. Fingerprint is over normalized passage text, not chunk windows. Keep decisions are shown on the report card (FR-19 requires this, FD-7 says only "ledger"). Keep is offered only for builder-authored or same-origin text, and "remove" is the default.

**H3. `data_class` can disagree between gather and Build, failing late (FD-6 vs BD-4).**
- BD-4 fails closed on anything not `business_content` at ingestion, after gather finished. A mixed file (FAQ with a pasted order table) passes gather's label and fails at Build, costing a stage and sending the builder back with a cause they never saw. The vocabulary is undefined in FD, and crawl pages have no per-page record.
- Tightened FD-6: use the BD-4 router's classifier from `contract/` at intake, with its version recorded in `sources.json`. The enum is exactly BD-4's. Mixed files are split or refused with a plain reason. Build ingestion failure on a `data_class` mismatch is routed back as "gather restart" with a plain message, not a Build failure. Crawl sources are recorded per site with per-page counts, not 500 records, unless the page is kept or flagged.

**H4. Coverage at gather vs TG-4: PRD requirement dropped and double-asking (FD-9 vs FR-16, FR-17, TG-4).**
- FR-16 requires every customer question be marked supported or not. FD-9 does capability-level only and defers the question level to TG-4, because frozen text is in the vault (TG-5). That is probably right, but it is an unrecorded PRD deviation, and no method is given for capability-level "supported" at gather (no index exists before Build). The builder is asked to accept gaps at gather (capability) and again at TG-4 (question). The 30% cap uses different denominators (customer questions vs "expected questions" including scope-generated), so accepts compound toward 60%.
- Tightened FD-9: record the amendment (PRD FR-16/17 to be updated: capability-level at gather, question-level at TG-4) in the spec. Gather coverage method is deterministic: a capability is supported if its template data items exist with a `business_content` source, and "reason" is a template code. One accepted-gap ledger keyed by `question_id` or capability, with one cap computed over the union at TG-4. TG-4 asks only for items not already accepted. A gather-accepted capability auto-accepts its questions, shown once. If the TG-4 cap is exceeded after gather accepts, the offered path is add data (restart at gather), documented.

**H5. Conflict detection method gaps (FD-9 vs FR-16).**
- Missed conflicts: model extraction recalls poorly, so contradictory sources reach Build, and the frozen set is generated from a conflicted corpus. Invented conflicts: a false conflict can never be accepted (FR-16), so the builder must delete a good source or edit the spec to escape, which destroys data or reopens the interview. Conflicts with the bot spec (FR-16) are not in FD-9, only source vs source. Dated or scoped facts (price per plan, region, effective date) read as conflicts.
- Tightened FD-9: each fact is `{subject, attribute, value, unit, scope, quote, source_id, char_span}` with a verbatim quote that code string-matches in the redacted source. A fact without a verifiable quote is dropped. A conflict needs two verified quotes on the same normalized subject and scope with different normalized values. The builder may mark "different things" (subject or scope disambiguation) with a recorded reason, which is dismissal of a false positive, not acceptance of a conflict. Keep a fact-pair fingerprint so resolved pairs are not re-asked. Also compare facts against the spec (hours, hand-off, promises). Recall is measured on lab fixtures with planted conflicts, with a stated floor. Residual misses are disclosed on the report card.

**H6. `doctor` ordering and the AD-26 minimum (FD-2 vs FR-3, AD-26, TG reservation).**
- The flow runs doctor (C) before the interview (D), yet the checks depend on targets chosen in the interview (FR-14): Vercel only for live, local checks only for local. Doctor cannot know. "Hosting reserve plus the minimum model work" is undefined and differs from FR-3 ("gate and hosting share") and from TG's reservation (testgen, answerability, up to 3 rehearsals, up to 4 gate runs per target, parity). Doctor can pass and then TG fails mid-pipeline. Hosting reserve applies to local-only builders with no live target. "Modal sign-in for everyone" ignores FR-4 alternative providers and their different credit terms.
- Tightened FD-2: two phases. Phase A after install: provider sign-in, hardware, prerequisites list (FR-3, incl. Docker Desktop terms, WSL2, drivers). Phase B at interview close, with targets known: per-target sign-ins and credit. The minimum is one pure function in `contract/` from the AD-26 constants and the TG reservation (single source), and Phase B plus a stage-4 and stage-5 boundary recheck use it. Hosting reserve counts only if a live target is selected. Provider-agnostic via the AD-15 port. Doctor re-runs on resume.

**H7. Pause/resume state ownership (FD-3 vs AD-2, AD-6, FR-13).**
- "Every answer is saved" does not say by whom or where. AD-6 gives `state.json` to the runner alone, AD-2 gives `spec/` to interview. If the agent writes answers it violates AD-6. If answers sit in `spec/` drafts, the TG-5 lint and C3 break. A partial interview file resumed by a new session after a crash can double-apply answers. Pause is defined only for interview. Mid-crawl pause: the 30-minute cap counts wall time, so a paused crawl fails on resume. Mid-download pause and reservations are unspecified.
- Tightened FD-3: every answer goes through `factory interview answer` into runner-owned `state/` drafts, idempotent by `answer_id`, under the file lock. The resume cursor is `{stage, step, last_decision_id}`. The new session gets the compact cursor, never raw transcripts. Crawl and download caps count active time, with checkpoints so resume continues instead of restarting. Pause is legal at any stage, and a paused job holds no unspent reservation beyond AD-26 accounting.

**H8. Install path: FR-1 "single action" and "any agent" (FD-1 vs FR-1, FR-2, FR-63, AD-25).**
- Claude Code plugins install through `/plugin` slash commands that the agent cannot run for the builder, so a pasted line probably can't complete install and reload without manual steps. FR-1 forbids further manual steps. "Any coding agent" contradicts FR-1 (Claude Code supported, others best-effort with instruction file and smoke test). A pasted line fetching `uv` and the kit is a supply-chain and prompt-injection surface (FR-63): no pinned version, hash or signature is stated. Plugin and instruction file can drift. No fallback for agents without a question window (AD-24 has one) or helper sessions (C3). The model download needs a pinned revision and sha256 (no HF account assumption is still unverified in FR-1). Add-on downloads (GPL/AGPL) are subject to FR-2 and the untrusted-download rule.
- Tightened FD-1: the line is a pinned, hash-verified bootstrap. Both agent packs are generated from one source (`kit/agent_pack/`) with recorded hash. State exactly which Claude Code steps are automatic and which the builder approves, and amend FR-1 if a one-time approval is unavoidable. Plugin ships no hooks that auto-approve tools. Best-effort agents get the numbered-choice fallback and the C3 single-session disclosure. The model and add-on downloads verify sha256 against pinned values and all show size first. Add-ons are installed by the builder with the licence shown.

**H9. FR-18 customer-data bot cannot pass coverage without its connection, and live-data scope are missing (FD-9/FD-10 vs FR-18).**
- FD-9 never states that a customer-data bot's missing connection is a non-acceptable gap, and FD-10 doesn't bind connection success to gather close. A builder can "accept" the order-status capability as a gap and ship a customer-data bot with no connection.
- Tightened FD-9: for customer-data bot types, a failed or absent live connection is a blocking gap, never offered "accept". Gather cannot close until the connection passes scope probe, development-store check and fingerprint.

**H10. PRD front-door requirements dropped or only implied (see Part 2).** FR-6, FR-14, FR-5, FR-4 alternatives, FR-63 sign-out, FR-3 prerequisites list. Listed below.

### MEDIUM

- **M1. FD-4 phase order vs FR-7/8/9.** FR-8 says "no fixed script"; FD-4 fixes seven phases "in order". FR-7 opens with the business and the customers' real questions, but FD-4 puts "walk-throughs of real cases" at phase 3. FR-9 wants company and bot type early, since templates in `gather.yaml` are per bot type, yet no phase covers bot type, data access, or opt-ins (targets, GitHub). Tighten: phase 0 = business plus real customer questions plus bot type; phases are a default order the agent may adapt; the kit gates only on required fields.
- **M2. Hand-off contact validation (FD-5).** An MX-only check rejects domains that accept mail through an A record fallback, and DNS fails offline. Tighten: MX, else A/AAAA, with an "offline, verify later" state recorded, and re-validated at gate.
- **M3. Crawl politeness and scope (FD-7).** Add Crawl-delay, a sitemap-first order, a same-domain scope, a fixed UA string, and a stored robots.txt hash for audit. The 80% rule counts pages "attempted", but robots-blocked pages should be excluded from the denominator or counted as failures. Choose one and state it.
- **M4. Suggested questions timing (FR-11 vs FD-3).** FR-11 suggests questions "based on the business and its sources", but sources arrive at gather, after the interview. Suggestions can only use business description. Tighten: state it, or allow a post-gather suggestion step that reopens only the question field with a new read-back.
- **M5. Source record schema (Consistency table).** Missing `data_class` enum, classifier version, reader version, `reader_set_hash`, `origin_url` and page count for crawls, redaction status, and kept-passage references. Without them H1-H3 can't be audited.
- **M6. Add-on licences (FD-1).** Output of GPL/AGPL readers feeds Apache-2.0 kit artifacts. State that add-ons run as separate processes and that the winning reading is data, not derived code, and that the report card names the reader.
- **M7. Question window with source text.** Choices built from source quotes (conflict resolution, passage keep/remove) put hostile text in option labels. Use ids and quoted data envelopes only.

### LOW

- L1. "Sign-ins and sign-ups done by the builder" is stated for Modal and Vercel but not for Shopify or SaaS connection sign-ins (FR-18 says in the agent's browser). Add.
- L2. FD-4 "no technical terms" is untestable. Add a lint over `builder_prompt` text against a jargon list, as for AD-24.
- L3. `Q8_0` is hard-coded in FD-1 while the model choice belongs to the initiative spine. Reference the contract, not the quant.
- L4. 20% disk margin is stated, but resumable partials already on disk should be subtracted. Minor.

---
## Part 2. Contradictions with inherited rules or the PRD, and dropped requirements

| # | Item | Severity |
| --- | --- | --- |
| P1 | FR-16 per-question supported/not-supported is moved to TG-4 with no recorded PRD amendment (see H4). | High |
| P2 | FR-18: customer-data bot cannot pass coverage without its connection, not stated (H9). | High |
| P3 | FR-50: development-store confirmation via API and agent-generated seed are missing, and FD-6 "route to live connection" contradicts the seed rule (C2). | Critical |
| P4 | FR-4: FD-2 hard-codes "Modal sign-in, for everyone". Dropped: any capable provider, capability check, free-credit and payment-details disclosure before sign-in. | High |
| P5 | FR-6: no rule that the build is blocked until at least one deployment target is selected, nor the "no target can run, explain, offer pause or exit" path. FR-14 targets and GitHub opt-in are listed in "Inherited" but no FD rule collects them (the AD-16 opt-in text must list what is kept out of the repo). | High |
| P6 | FR-5: free-tier disclosure before the first live sign-in and on the report card has no rule. | Medium |
| P7 | FR-3: the list of prerequisites outside the install (Docker Desktop and its licence terms, WSL2, GPU drivers), the DPO-estimate credit warning (FR-27 shortfall path) and per-selected-account sign-in are only partly covered. | Medium |
| P8 | FR-63: end-state sign-out, and injection tests for documents (not only crawl), are not bound in the FD rules though FR-63 is in `binds`. | Medium |
| P9 | FR-19: flagged passages "left out of the snapshot" unless kept, and the decision recorded in the change log and on the report card. FD-7 gives the ledger only (H2). | Medium |
| P10 | FR-1: "no further manual step before the interview" vs FD-1 add-on offer and Claude Code plugin approval (H8). FR-1 "any agent" overclaim. | High |
| P11 | FR-2: hidden first-use model downloads (Docling, OCR, detector) bypass the 100 MB disclosure. The "live-only or failed doctor pauses the download, keeps partials" behaviour is missing. | Medium |
| P12 | FR-7/FR-8/FR-9: FD-4 fixed phase order (M1). | Medium |
| P13 | AD-25/AD-24: no statement of which session holds the interview, nor best-effort agent fallback (C3, H8). | Critical |
| P14 | BD-1: gather-stage model use before scan (C4). | Critical |
| P15 | BD-4/BD-6: `data_class` and kept-passage interplay (H2, H3). | High |
| P16 | AD-26 / TG reservation: doctor minimum is a separate number from the TG reservation (H6). | High |
| P17 | AD-6: "every answer is saved" does not name the runner as writer (H7). | High |

## Suggested new FD rule list (summary)
FD-11 interview session boundary and sticky clusters (C3). FD-12 untrusted-text envelope and gather-time detector (C1, C4). FD-13 deterministic reader selection frozen per source hash (H1). FD-14 single accepted-gap ledger and amended coverage split (H4). FD-15 grounded fact extraction (H5). Rewrite FD-2 (two-phase doctor, single reservation function), FD-6 (shared classifier, no customer-record routing), FD-10 (development store, generated seed, rescan cadence, secret handling), FD-1 (pinned bootstrap, one agent pack source), FD-3 (runner-owned drafts, idempotent answers, cursor).
