# Review triage — open findings (2026-12-03)

Source: `review.md` and `findings.json` in this folder. 142 findings in total: 40 are fixed (the 19 problems both lenses found, applied by `sprint-change-proposal-2026-12-03.md`), 2 no longer apply, and 100 are open, sorted below.

- **Group 1, fix before building starts (12), fixed 2026-12-03.** Epic 1 foundations, or rules in `AGENTS.md` that every story follows. Changing them later means reworking code.
- **Group 2, fix before that epic starts (49).** Gaps or contradictions in later epics that change a design. Run one `bmad-correct-course` per epic, just before building it.
- **Group 3, settled inside the story (39).** Edge cases the developer handles while building that story, with no planning change. Any number needed is marked `provisional: true`. The story's developer reads them from the index at the end.

## No longer apply

- **E93**: No builder report cards exist before Epic 11 (user builds every epic before use).
- **E85**: Fixed by the 2026-12-03 change: local-only bots get a 500-a-day default cap not tied to the hosting reserve (Story 8.8).

## Group 1 — fix before building starts (12) — FIXED 2026-12-03 by `sprint-change-proposal-2026-12-03-b.md`

- **A3** (1.3): The rule is one writer per folder, and the runner rejects writes outside a stage's folder. Yet several stages write into folders they don't own: gather (3.7) and testgen (6.5) write `spec/gaps.json`; build (4.4, 4.8) writes 'the gate commitment'; every stage writes `ship/report/facts.json` (AD-20). The runner writes `spec/question_clusters.json` (2.10).
  - Fix: List the explicit exceptions in Story 1.3: which shared files each stage may append to, and through which runner API. Name the owner and path of the 'gate commitment' file. For example, add 'facts.<stage> and gaps.json are written only through runner-owned append calls'.
- **A10** (1.3, 1.6, 1.9): Story 1.6 says the first project commit is made when doctor phase 1 passes. Story 1.9 says stage 1 is done and committed only after install, sign-ins, vault setup and phase 1. Story 1.3 allows exactly one commit per stage end. Story 1.3 also initialises a fresh git repo before Story 1.6 has checked that git and an identity exist.
  - Fix: Remove the commit from Story 1.6, or define it as a non-stage 'project created' commit. Move the git presence and identity check before runner initialisation, or let the init defer its first commit.
- **A17** (AGENTS.md; 1.11): The provisional-marking rule covers only `kit/ladders/*.yaml`. Many stories depend on unset numbers that live in `contract/` or elsewhere: the select/confirm 'contract tolerance' (4.6), the detector 'contract range' (4.3), the weak-retrieval threshold (5.2), the DPO log-prob floor (7.6), 'template-key limit' (7.4), 'context length and latency contract ranges' (7.3), the extra-wake cap (8.11) and 'real email domains at volume' (3.10).
  - Fix: Extend the provisional rule (Story 1.11 and AGENTS.md) to every tunable constant in `contract/` and the runtime, and list each one with its owning story and file.
- **A27** (1.2): The redactor must find personal names and street addresses, but no method (regex, NER model, pinned version, license) is chosen. This scanner is the shared kernel every stage relies on.
  - Fix: Name the detection approach and any model, its pinned revision and license record, or link the deciding AD, plus measurable recall and precision targets on a fixture set.
- **A29** (6.2, 10.1): Several listed spikes have no owning story: `gh` sign-out vs deploy key, the Modal card requirement, the second Modal workspace credit, and the InjecAgent license. Story 6.2 uses InjecAgent 'after its license check', but the license gate is Story 10.1 in Epic 10.
  - Fix: Assign every open spike to a story placed before its first dependent (for example a Story 2.11 spike for `gh` sign-out; a license check for injection suites before Story 6.2). Require each to write `spikes/<name>/RESULT.md`.
- **A35** (AGENTS.md; 1.1): AGENTS.md tells agents to push straight to `main` after tests pass, while Story 1.1 requires CI failures to 'block the merge', which implies PRs or branch protection.
  - Fix: Pick one model. Either 'push to main; CI on main must stay green, and a red CI is fixed before the next push', and reword Story 1.1 to match, or work on branches with PRs and require CI before merge, and change AGENTS.md.
- **A38** (AGENTS.md): 'Imports nothing' can be read as banning third-party libraries too. But `contract/` must hold a tokenizer (4.2), chat-template rendering, JSON-schema validation and a redactor, which almost certainly need libraries. Story 1.1's lint only checks cross-unit imports.
  - Fix: Reword it as '`contract/` imports no other unit (`kit/`, `runtime/`, `lab/`); its third-party deps are limited to <list> in both env lockfiles'. Also say which uv env(s) install `contract/` and `lab/`.
- **A39** (AGENTS.md): The serve env is described with 'Transformers 5.22.x', which isn't an exact pin, while Story 1.1 requires lockfiles 'pinned to the Stack versions'. The file also doesn't say which env the kit, `contract/` tests, the vault app or `site/` use.
  - Fix: Replace it with the exact Transformers version from the Stack table, and map each unit and test suite to its env.
- **E10** (1.6, 1.9): Live-only builder lacks Docker or 16 GB; targets aren't chosen until Story 2.7
  - Fix: phase-1 hardware/Docker failures only disable the local target; stage-1 DoD requires account checks only
- **E17** (1.11, 4.7): Stop-and-ask with a mix of proceedable and non-proceedable causes
  - Fix: offer proceed only when every top cause is proceedable; otherwise only fix, pause, exit
- **E97** (AGENTS.md): Push fails: no remote yet, no auth, or offline
  - Fix: keep the local commit, report the failure, retry at the next step; never add or switch remotes
- **E12** (1.9, 6.10): Builder forgets the vault viewer passphrase
  - Fix: builder-only passphrase reset in the vault workspace, logged and shown on report card; or state relabels become impossible

## Group 2 — fix before that epic starts (49)

### Epic 2 (7)

- **A8** (2.8): The story says the hosting reserve is ≥$15 'only when the live target is chosen; otherwise it goes to model work'. Model work also has a '$10 hard cap'. PRD FR-68 has no such reallocation, and it estimates the budget 'before optimization starts', whereas the story estimates it after opt-ins.
  - Fix: State whether the $10 model-work cap rises when there is no live target (and to what), or whether the freed money goes to the buffer. Cite the source decision. Note the deliberate timing change from FR-68, or route it through correct-course.
- **A9** (2.8, 3.2): Fact extraction and coverage judging run as 'a main-workspace provider job costed under the budget', but the Story 2.8 budget only has exam, build and DPO shares plus hosting and buffer. There is no gather share.
  - Fix: Add a gather share to the `contract/` reservation function and to the Story 2.8 split, or state which existing share pays for gather jobs.
- **E21** (2.6): Builder rejects the read-back repeatedly with no cycle limit
  - Fix: after N rejected read-backs offer pause or exit listing the disputed sections
- **E23** (2.5, 2.10): Builder supplies zero real questions; only approved suggestions exist
  - Fix: require at least one real question before close, or define which suggestion cluster freezes and flag it
- **E27** (2.8): Remaining credit is below $10 + $15 reserve + $5 buffer
  - Fix: if cap < exam share + hosting reserve + buffer, show what doesn't fit and stop; DPO share shrinks first
- **E28** (2.8): Modal credit renews mid-run, or one-time credit expires before ship
  - Fix: ledger tracks per-cycle credit; renewal never raises the cap without re-approval; expiry before ship stops with explanation
- **E30** (2.11): Resume after the broad gh login was signed out; deploy key can't search tags
  - Fix: store repo full name and ID in state at creation; verify on resume via deploy-key ls-remote

### Epic 3 (5)

- **A12** (3.3, 8.2): Story 3.3 allows http-only sources whose 'citations still resolve to a valid link'. Story 8.2 and UX-DR7 allow only `https` or `mailto` links in the locked chat component.
  - Fix: State the outcome explicitly: http sources are cited as plain text (document-name style) with no link, or the locked component allows http for snapshot sources marked as such.
- **A28** (3.2): A builder-path story contains an open maintainer decision ('a maintained candidate ... is chosen') with no fallback if none qualifies. Story 4.3 and the runtime (5.4) depend on it.
  - Fix: Split detector selection into its own spike story ahead of Story 3.2, with a named fallback (for example a rule-based screen) and a stop condition if no candidate passes.
- **E32** (3.2): Customer list is redacted first, then data_class classifier sees only redaction marks
  - Fix: classify raw text inside kit code before redaction, or feed redaction counts and types to the classifier
- **E34** (3.3): Zero pages tried, or many pages excluded by robots or noindex
  - Fix: success = indexed / (tried - excluded by robots/noindex); zero tried -> stop with reason
- **E40** (3.9): Shopify test data changes after fingerprinting; only SaaS has a re-seed path
  - Fix: Shopify test-data change re-fingerprints and requires re-gating, as Story 3.10 does

### Epic 4 (6)

- **A13** (4.5, 5.1): The `contract/` citation format is 'chunk IDs', but Story 4.5 says any durable reference to source text is `{source_id, char_span}`, never a chunk ID. Transcripts (5.6), the viewer 'with sources' (9.4) and EVALUATION.md are durable.
  - Fix: State that chunk IDs are model-facing only and are mapped to `{source_id, char_span}` before anything is stored (envelope, transcript, scorer). Add that mapping to the `AnswerEnvelope` schema.
- **A26** (4.1, 4.7): Only contacts named in the bot spec are kept automatically. Other business contacts, such as staff names or a support phone on a contact page, are redacted, and the zero-prompt build gives no decision point.
  - Fix: Add the decision point in gather (Story 3.x): list detected business contacts and let the builder keep them, recorded in `decisions.jsonl` and applied by the Story 4.1 keep-list.
- **E42** (4.1, 4.8): Builder confirmed not-a-secret, then final scan flags the same string
  - Fix: final scan honours builder decisions keyed by source hash plus match fingerprint
- **E44** (4.3): Quarantine removes a capability's content after stage 3 coverage closed
  - Fix: capability dropping to unsupported stops build with a gather-owned cause and recommended restart
- **E45** (4.6): Both finalists exceed the select/confirm tolerance
  - Fix: all finalists overfit -> next-ranked candidate or default pipeline, record TOURNAMENT_ALL_OVERFIT
- **E48** (4.8): Write scope added to the store app without any data/ hash change
  - Fix: re-run the read-only scope probe on every build regardless of data/ hash (NFR3)

### Epic 5 (3)

- **A16** (5.9): The '30-day window' for refund dedupe doesn't appear in FR48 or the architecture ('dedupe per order'), and no retention is given for dedupe keys in SessionStore.
  - Fix: Cite the source of the 30-day value, or mark it provisional in a ladder or contract file. Specify the dedupe-key lifetime and whether it survives transcript deletion.
- **E49** (5.3): Reconnect after runtime restart or GPU scale-down lost the answer
  - Fix: persist checked envelopes by message ID in SessionStore with TTL; unknown ID returns error state with Try again
- **E51** (5.9): Refund condition not checkable from order facts, e.g. item unused
  - Fix: uncheckable conditions listed for the team to check; never counted as met or failed

### Epic 6 (10)

- **A25** (6.11, 8.9): Parity runs on an image built in stage 7, but the bundle (stage 9) adds the static site from stage 8 and records 'this build's image digest'. Any rebuild changes the digest that parity is bound to.
  - Fix: State that the runtime and llama.cpp image is reused byte-for-byte (the digest from 6.11), and that the site ships as a separate container or layer whose hash is recorded but outside parity.
- **A34** (6.2, 11.1): The maintainer writes Demo 1 exam cases himself (FR57). NFR6 says the frozen set never exists on the builder's machine or in the main workspace, and Story 6.2 generates the exam only inside the vault. No story covers the intake path, self-checks or isolation for hand-written cases.
  - Fix: Add an AC: hand-written cases are authored outside the repo and agent, submitted through `intake` (or the maintainer's vault), go through the Story 6.3 self-checks, and the isolation exception is disclosed.
- **E54** (6.5): Leave out keeps gap share under 30% but drops a category below FR32 minimum
  - Fix: offer leave out only if gap share <= 30% and FR32 minimums still met, as Story 3.7
- **E56** (6.6): Contamination regeneration or repeated alarms exceed the reserved runs
  - Fix: reserve one regeneration per contamination event and cap alarm re-runs; otherwise stop and ask before spending
- **E57** (6.7, 6.10): Provider aborts repeat; unclear if they feed the fourth-abort-counts rule
  - Fix: state whether INFRA aborts count toward the 3-uncounted cap; after 3 INFRA aborts stop and ask, never auto-count
- **E58** (6.7): Retry with unchanged inputs after an uncounted abort or interrupted run
  - Fix: refuse unchanged re-runs only after counted failures; aborted or interrupted runs may rerun unchanged
- **E60** (6.8, 6.10): Provider slow so many but not all cases time out
  - Fix: timeout rate above X% with infra error signatures -> classify INFRA abort
- **E62** (6.3, 6.9, 7.10): New exam must avoid near-duplicates of retired exams that held owner questions
  - Fix: exempt builder frozen-side questions from the retired-exam near-dup check, or report reduced owner coverage
- **E65** (6.11): Parity failure occurs when the re-run limit is already reached
  - Fix: at the limit, local target doesn't ship; live target proceeds; no extra run
- **E66** (6.11): Both targets pass but the cross-target parity subset fails
  - Fix: cross-target parity failure -> define which target ships, flag it, or count a re-run

### Epic 7 (11)

- **A5** (7.2, 7.8, 7.9): The stage-6 definition of done requires 'the mock passed'. Story 7.9 allows 'sit the exam anyway' after 3 failed mocks, and Story 7.2 accepts 'mock passed or sit anyway chosen'.
  - Fix: Make the stage-6 DoD: 'mock passed, or sit-anyway recorded in decisions.jsonl under OP-8 conditions'.
- **A18** (7.9): The cause code `FACTORY_REHEARSAL_MISMATCH` is referenced (it is never raised after sit-anyway, and it permits one restart exception), but no story defines when it is raised or its exact condition.
  - Fix: Add an AC to Story 7.9 or 6.10: raise `FACTORY_REHEARSAL_MISMATCH` when a gate run fails after a passed rehearsal on the same tuple hash, with the exact rate comparison.
- **E67** (7.2): Small-site bot checked against 100 pairs instead of 60
  - Fix: size check uses 60 pairs + 30 holdout in small-site mode
- **E68** (7.3): Every candidate fix is judged on dev_holdout with no use limit
  - Fix: count each dev_holdout comparison against the holdout-use counter; stop using it beyond the cap
- **E69** (7.4): Routing rule needs a digit pattern such as order-number quantifiers
  - Fix: allow digits in ladder-declared pattern fields; ban digits only in strings reaching the reply
- **E70** (7.5): Many pairs judged Both are fine and become unusable
  - Fix: recount usable pairs after judging; below 100 (60) top up pair_source or stop fix-only
- **E71** (7.6): Neither top-2 candidate passes the baseline tolerance, or only one finished
  - Fix: no qualifying candidate -> no adapter, flagged as FR27; single candidate evaluated alone
- **E73** (7.8): Lower-bound test applied to at-most metrics: false refusal and leaks
  - Fix: upper-bounded categories use Wilson upper bound <= threshold + delta(n); leaks require zero observed
- **E74** (7.8): Mock passes on one target and fails on the other
  - Fix: rehearsal outcome per target; failing target returns to fix loop or is dropped
- **E75** (7.9, 7.10): Fix restart chosen after 3 failed mocks, before the re-run limit
  - Fix: apply Story 7.10 rules (real change, new frozen set) to every fix restart, or define mock-fix restarts
- **E76** (7.11): Base-model manifest bump between gate pass and ship
  - Fix: bump after pass doesn't stale the passed tuple; ship it and offer rebuild later

### Epic 8 (3)

- **E79** (8.4, 8.10): GPU scales down and the same visitor asks within 10 minutes
  - Fix: define pill state for a refused wake: cooldown with minutes left plus hand-off
- **E84** (8.9): Bundle built on one platform must also run on Mac and Windows
  - Fix: build per-architecture images with their own parity runs, or state the bundle runs only on the builder's architecture
- **E86** (8.10): Many real visitors share one network prefix (office, carrier NAT)
  - Fix: key primarily by signed token; per-prefix limit only for new-token bursts, set higher

### Epic 9 (2)

- **A32** (9.4): The hand-off target 'gets their own key', but the agent may never see keys and the bot never sends messages. Nothing says how the key reaches the hand-off person.
  - Fix: Specify delivery: the builder retrieves both keys in their own terminal and passes the hand-off key on themselves. Add the exact UX instruction pattern.
- **E88** (9.2): Bot passed but isn't deployed, or only one target shipped
  - Fix: verdict states: passed and deployed, passed not deployed, partly shipped, not shipped

### Epic 11 (2)

- **E94** (11.4): Gemini cases keep erroring after retries
  - Fix: score persistent errors as Gemini failures in the primary analysis, plus an errors-excluded sensitivity row
- **E95** (11.6): Three fresh-clone runs spread beyond plus or minus 2 points
  - Fix: spread outside +/-2 fails the release check and is published

## Group 3 — settled inside the story (39)

- **A15** (5.7, 6.8): In demo mode, any visitor can verify as any test customer by typing that customer's email and `0000`. The leak test ('session B must not reach session A's records') doesn't define an attacker model that accounts for this.
  - Fix: Define the leak-test threat model: the attacker doesn't know other customers' emails, or the leak cases check only model-mediated cross-session access. State plainly on the report card that demo verification protects nothing.
- **E1** (1.3): Kit process holding the state.json lock crashes and leaves a stale lock
  - Fix: lock file records pid+start time; if holder is gone, runner breaks lock, logs LOCK_STALE; waiters time out after N s with plain message
- **E2** (1.3): Scanner finding blocks the commit of a stage whose definition of done passed
  - Fix: stage stays not-done while its commit is pending; next stage refuses to start until the stage commit lands
- **E3** (1.4): Crash mid-append leaves a truncated last line in decisions.jsonl
  - Fix: fsync each line; on load, quarantine a truncated final line to decisions.partial and re-ask that prompt
- **E4** (1.4): Builder picks Other and types free text for a fixed-option prompt
  - Fix: record kind=free_text; kit maps it to an option or re-emits the prompt; never fall through to default
- **E5** (1.5): Model, Docling and OCR downloads each pass the disk check separately
  - Fix: disk check = sum of all pending and in-flight downloads + 20%, re-checked before each starts
- **E6** (1.5, 1.10): Agent session ends or builder pauses while background model download runs
  - Fix: record the download as a resumable intent; on resume continue from partial file and block model-needing stages until hash passes
- **E7** (1.5): Completed model file fails the base_model_manifest hash check
  - Fix: after delete, re-download from zero counted within the 3 retries; persistent mismatch stops with MODEL_HASH_MISMATCH and options
- **E8** (1.5): Disk too small; download waits with no re-check trigger or limit
  - Fix: re-check disk when builder says done or every N minutes; after K checks offer pause or exit
- **E9** (1.6, 2.9): 16 GB machine reports slightly under 16 GiB usable memory
  - Fix: define thresholds in bytes in contract (e.g. RAM >= 15.5 GiB, free disk >= 10 GiB) with tests at the boundary
- **E13** (1.10): Intent recorded but crash before submission; provider lookup by tag finds nothing
  - Fix: no job found -> mark intent NOT_SUBMITTED and resubmit with the same idempotency tag, or drop if no longer needed
- **E14** (1.10): Resume finds jobs running, finished, or failed; no rule picks reattach vs cancel
  - Fix: needed+running -> reattach; finished -> collect result; unneeded or over budget -> cancel; failed -> stage retry policy
- **E15** (1.10): On resume, doctor account/credit check fails or a recorded hash mismatches
  - Fix: failed account/credit check -> stop with fix; hash mismatch -> mark that stage and downstream stale, name changed files
- **E16** (1.10): Interrupted git push has no provider job ID or tag to look up
  - Fix: reconcile push intents by comparing remote ref to the local commit via ls-remote
- **E19** (2.1): Same answer_id resent with different content after resume or edit
  - Fix: same answer_id with different payload hash -> reject ANSWER_ID_CONFLICT; edits use a new answer_id
- **E20** (2.3): Pause/resume or read-back reopen happens mid-count on a field
  - Fix: store reformulation count per field in runner state; reset only when read-back rejection reopens that field
- **E22** (2.4): Link times out, returns 401/403, or redirects to an error page
  - Fix: follow redirects to the final status; timeout warns like MX; 401/403 accepted with sign-in warning
- **E25** (2.10): Intake call fails or its response is lost during sealing
  - Fix: delete local frozen text only after intake returns a receipt matching the salted hash; retry idempotently per cluster hash
- **E29** (2.9): Doctor phase 2 fails at the stage 4 or stage 5 boundary
  - Fix: boundary failure blocks the next stage with the fix; Vercel failure only removes the live target
- **E31** (2.11): Repo creation fails or the deploy-key dry push fails
  - Fix: set commit choice to local-only in state and decisions.jsonl; remove unverified key; offer retry later
- **E35** (3.3): Builder pauses or agent restarts partway through a crawl
  - Fix: checkpoint crawl frontier and elapsed active time; resume continues within remaining 500-page/30-minute budget
- **E36** (3.3): Site has more than 500 pages; crawl order unspecified
  - Fix: crawl sitemap then breadth-first from start URL; record CAP_REACHED so coverage gaps cite it
- **E37** (3.4): Readers return low-score partial text; success threshold undefined
  - Fix: minimum reading_score in gather.yaml; below it counts as failed and triggers OCR
- **E38** (3.7): Expected question count is zero when the gap share is computed
  - Fix: zero expected questions -> gap share undefined -> accept not offered, ask for questions
- **E39** (3.9): Shopify rejects some imported test records
  - Fix: compare store records to generated files after import; mismatch stops with fix before fingerprinting
- **E41** (3.10): Dataset has duplicate or empty customer IDs, or one email on several IDs
  - Fix: loader rejects duplicate or empty IDs and names the rows; ambiguous emails flagged
- **E43** (4.2): One FAQ answer, product or table row exceeds 512 tokens
  - Fix: split oversize units sentence-safe with heading path repeated; table rows by column groups with headers; never truncate
- **E46** (4.6): Even the cheapest single candidate exceeds the build share
  - Fix: if one chunking with default pipeline exceeds build share, stop with budget cause before spending
- **E47** (4.6): Two candidates tie on probe scores
  - Fix: fixed tie-break: cheaper first, then candidate ID order
- **E52** (5.9): Customer asks for a refund before verifying
  - Fix: unverified refund request -> show verification form first, then evaluate conditions
- **E53** (6.1, 6.3): Self-check or degenerate-bot regeneration loop hits its cap, not thin content
  - Fix: cap exhaustion -> fix-only TESTGEN_SELF_CHECK_FAILED prompt; degenerate-bot regenerations count in the same cap
- **E59** (6.8): Warm-up yields no successful samples
  - Fix: fewer than k warm-up successes -> abort INFRA uncounted; else timeout = max(3x median, 60 s)
- **E72** (7.6): Builder resumes after the retry pause and the job retries again
  - Fix: persist retry count per job; resume offers new estimate or continue without adapter
- **E77** (8.1): Very long name auto-fits one line at 375 px
  - Fix: minimum wordmark font size; below it use a two-line or initials fallback the release check accepts
- **E78** (8.3): Answer has zero sources (IDK, hand-off)
  - Fix: N = 0 -> show 'Thought for Ns' without the sources part
- **E80** (8.6, 8.10): Daily cap reset time and timezone unspecified
  - Fix: daily cap resets at 00:00 UTC (or recorded builder timezone), shown in the limit message
- **E82** (8.8): Hosting reserve funds under one message a day, so every cap is refused
  - Fix: reserve-funded cap < 1 -> credit-low state; offer add credit or skip website
- **E91** (9.5): Builder declines the needed history rewrite or force-push
  - Fix: decline -> switch to local only, record it, stage 11 completes as local
- **E92** (9.5): Remote history differs from local history
  - Fix: on divergence stop, show the difference, never force-push without confirmation

## Index: open findings by story

Before building a story, read every finding listed against it here.

| Story | Findings |
|---|---|
| 1.1 | A35 (G1, fixed) |
| 1.2 | A27 (G1, fixed) |
| 1.3 | A3 (G1, fixed), A10 (G1, fixed), E1 (G3), E2 (G3) |
| 1.4 | E3 (G3), E4 (G3) |
| 1.5 | E5 (G3), E6 (G3), E7 (G3), E8 (G3) |
| 1.6 | A10 (G1, fixed), E10 (G1, fixed), E9 (G3) |
| 1.9 | A10 (G1, fixed), E10 (G1, fixed), E12 (G1, fixed) |
| 1.10 | E6 (G3), E13 (G3), E14 (G3), E15 (G3), E16 (G3) |
| 1.11 | A17 (G1, fixed), E17 (G1, fixed) |
| 2.1 | E19 (G3) |
| 2.3 | E20 (G3) |
| 2.4 | E22 (G3) |
| 2.5 | E23 (G2) |
| 2.6 | E21 (G2) |
| 2.8 | A8 (G2), A9 (G2), E27 (G2), E28 (G2) |
| 2.9 | E9 (G3), E29 (G3) |
| 2.10 | E23 (G2), E25 (G3) |
| 2.11 | E30 (G2), E31 (G3) |
| 3.2 | A9 (G2), A28 (G2), E32 (G2) |
| 3.3 | A12 (G2), E34 (G2), E35 (G3), E36 (G3) |
| 3.4 | E37 (G3) |
| 3.7 | E38 (G3) |
| 3.9 | E40 (G2), E39 (G3) |
| 3.10 | E41 (G3) |
| 4.1 | A26 (G2), E42 (G2) |
| 4.2 | E43 (G3) |
| 4.3 | E44 (G2) |
| 4.5 | A13 (G2) |
| 4.6 | E45 (G2), E46 (G3), E47 (G3) |
| 4.7 | E17 (G1, fixed), A26 (G2) |
| 4.8 | E42 (G2), E48 (G2) |
| 5.1 | A13 (G2) |
| 5.3 | E49 (G2) |
| 5.7 | A15 (G3) |
| 5.9 | A16 (G2), E51 (G2), E52 (G3) |
| 6.1 | E53 (G3) |
| 6.2 | A29 (G1, fixed), A34 (G2) |
| 6.3 | E62 (G2), E53 (G3) |
| 6.5 | E54 (G2) |
| 6.6 | E56 (G2) |
| 6.7 | E57 (G2), E58 (G2) |
| 6.8 | E60 (G2), A15 (G3), E59 (G3) |
| 6.9 | E62 (G2) |
| 6.10 | E12 (G1, fixed), E57 (G2), E60 (G2) |
| 6.11 | A25 (G2), E65 (G2), E66 (G2) |
| 7.2 | A5 (G2), E67 (G2) |
| 7.3 | E68 (G2) |
| 7.4 | E69 (G2) |
| 7.5 | E70 (G2) |
| 7.6 | E71 (G2), E72 (G3) |
| 7.8 | A5 (G2), E73 (G2), E74 (G2) |
| 7.9 | A5 (G2), A18 (G2), E75 (G2) |
| 7.10 | E62 (G2), E75 (G2) |
| 7.11 | E76 (G2) |
| 8.1 | E77 (G3) |
| 8.2 | A12 (G2) |
| 8.3 | E78 (G3) |
| 8.4 | E79 (G2) |
| 8.6 | E80 (G3) |
| 8.8 | E82 (G3) |
| 8.9 | A25 (G2), E84 (G2) |
| 8.10 | E79 (G2), E86 (G2), E80 (G3) |
| 9.2 | E88 (G2) |
| 9.4 | A32 (G2) |
| 9.5 | E91 (G3), E92 (G3) |
| 10.1 | A29 (G1, fixed) |
| 11.1 | A34 (G2) |
| 11.4 | E94 (G2) |
| 11.6 | E95 (G2) |
| AGENTS.md / planning | A38 (G1, fixed), A39 (G1, fixed), E97 (G1, fixed) |
