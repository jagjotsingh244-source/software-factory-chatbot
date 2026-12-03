# Full review: PRD, architecture spines and bot website design (2026-12-03)

**What was reviewed:**
- the PRD (`prds/prd-dark-factory-chatbot-2026-11-29/prd.md`)
- the six architecture spines (`architecture/*/ARCHITECTURE-SPINE.md`)
- the bot website design (`ux-designs/ux-dark-factory-chatbot-2026-12-03/DESIGN.md`, `EXPERIENCE.md`)

**Lenses:**
- **Adversarial and edge-case hunter:** across all documents together.
- **Structure, then prose:** per group (PRD, architecture, UX).
- **Verification gap:** not run, because it applies to code only.

The structure and prose findings are in the `findings-*.md` files beside this report.

---

## Adversarial: 32 findings

| # | Where | Problem | Fix |
|---|---|---|---|
| 1 | EXPERIENCE Status pill / Key Flow 1 vs SH-3, AD-14 | "Waking up" shows on page load, which implies opening the page wakes the GPU | Page load and polling hit only the CPU front desk; the GPU wakes on the first admitted message (or an explicit start); test that 100 page loads cause zero GPU wakes |
| 2 | AD-26, AD-14, FR-68, FR-70, SH-3, EXPERIENCE | The $15 reserve, the 500/day cap and the awake-hours meter are never reconciled; the visitor key is undefined; "monthly limit" has no monthly period | Worked budget table; daily cap derived from the reserve; defined visitor key; front-desk and Volume costs in the meter; fix the wording |
| 3 | FR-4, glossary vs EXPERIENCE ("monthly limit"), §8 | One-time $30 vs a monthly allowance is unverified and inconsistent | Verify Modal's terms; use one fact everywhere |
| 4 | FR-68, AD-26 vs FD-2; the $10 cap | The hosting reserve is held even for local-only builders; the $10 model-work cap has no cost model | Reserve only when the live target is chosen; per-stage cost table from the lab; fail fast before stage 4 |
| 5 | FR-4, §8 vs AD-7, AD-15, AD-23, SH-3 | "Any capable provider" is promised, but the vault, Volume SQLite, front desk and audit are Modal-only | Extend the provider port with a capability checklist, or limit v1 to Modal |
| 6 | AD-7, TG-12 | An agent with the builder's Modal session can deploy, read and delete code between audits | Continuous audit or log comparison, or a separate vault workspace; or soften the claim |
| 7 | FR-30, FR-66 vs TG-12 | The PRD says "isolated"; only the architecture states the limit | Add the TG-12 sentence to FR-30, the FR-66 README list and the FR-42 report card |
| 8 | FR-35 vs FR-3, FR-37, AD-9, AD-10, TG-7 | "Exactly what ships" is false: CUDA gate vs CPU local; Metal isn't possible in Docker on a Mac; 20-case parity is noise-sized | Reword FR-35; remove Metal from the bundle; size parity from measured variance |
| 9 | FR-1 vs FR-35 | A manual checklist vs CI on Mac and Windows | Choose one |
| 10 | FR-61 vs TG-4, OP-7, OP-8, FD-6, AD-1 | New sub-steps (answerability, rehearsal, fresh session, doctor phase 2) are not in the PRD's stage list | Add them as sub-stages to FR-61 and FR-68, or mark them as non-stage jobs |
| 11 | FR-29, FR-69 vs OP-7, OP-8 | A restart after a failed rehearsal (before any gate run) and "sit anyway" are not in the PRD | Add them to FR-29 and FR-69, or route through the existing stop-and-ask |
| 12 | OP-7 + FR-29 + TG-11 | 3 rehearsals per exam vs up to 3 gate re-runs that each need a rehearsal: deadlock | Rehearsal cap per gate attempt, with cost reserved |
| 13 | TG-3, TG-2 vs FR-24, FR-32, §2 | A small site can't supply about 450 disjoint cases; it's blocked late | Minimum-content check at the coverage stage; weaker-evidence mode for small sites |
| 14 | FR-11, FR-16 vs FD-3, FD-6, BD-11 | Suggested questions that arrive after gather aren't sealed or clustered | Re-seal post-gather suggestions, or suggest before gather only |
| 15 | FR-17 vs FD-9 vs TG-4 | Three different formulas for the 30% cap | One formula in `contract/` |
| 16 | FR-47, FR-71, FD-5, EXPERIENCE hand-off | The hand-off target gets a transcript ID it can't open; link targets can't receive a summary | Put the summary text in the draft; key issuing for the hand-off holder; define what link targets get |
| 17 | FR-50 vs DESIGN, EXPERIENCE, SH-1 | The Demo 1 "unofficial build, not affiliated" label is missing; "made-up data" is wrong for Demo 1 | Add an unofficial-label component and a data-kind notice variant; lock them |
| 18 | EXPERIENCE "How this bot was tested" vs FR-43, SH-5, SH-6 | The link 404s, because the report sits in a private repo | Deploy a static report copy with the site, or hide the button |
| 19 | FR-49 vs EXPERIENCE verification | "Try again in 15 minutes" vs hand-off and an hourly block; anyone can lock out a customer by email | Align with FR-49; key limits per session, email and source |
| 20 | EXPERIENCE vs FR-49, FR-50, FR-71 | Missing states (session expired, multiple accounts, guest orders, fingerprint mismatch, stale connection); the email and code go through the chat into the model | Add the states; a verification widget that posts directly to the Verification port |
| 21 | EXPERIENCE chips, tiles, streaming vs AD-10, FD-6 | Chips could leak exam-side questions; no stream or tile contract | Chips from a probe-side list only; a `StreamEvent` and `OrderTile` contract |
| 22 | DESIGN vs FR-39, FR-41, SH-1, AD-5 | The PRD promises free-form design; the template allows tokens only (dark only) | Reword FR-39 and FR-41 to "choose from the template's options" |
| 23 | AD-17 vs PRD §5.1, FR-53 | The split design conflicts; real businesses vs "fictional only" | Choose one design; reconcile |
| 24 | FR-54, §6.2, §6.3 | No plan B if the fine-tune can't beat the base; the F16 fallback affects FR-38 and FD-2 | Pre-register a plan B and a deadline; state the F16 consequences |
| 25 | FR-60, SM-5, TG-7, TG-9 | ±2 points across fresh clones and the 90% release bar are statistically unsupported | Hold the exam constant by hash; state the CI; fix the number of held-out businesses; use a binomial bound |
| 26 | FR-55, FR-33, SM-1, SM-2 | The cost basis (8 h a day on a laptop) favours the factory; no latency in the claim; SM-1 and SM-2 contradict "launch anyway" | Add latency and live-cost rows; reword SM-1 and SM-2 |
| 27 | TG-1, TG-5, SH-6, FR-30 | The shared behaviour set is published in every bot's EVALUATION.md, so it's never retired and leaks into training | Rotating published portion plus a private versioned one; overlap scan in CI |
| 28 | SH-9, SH-3, FR-63, FR-38 | The vault, secrets, volumes and checkpoints aren't cleaned up; the broad `gh` scope lasts until stage 11 | A cleanup step; sign in to GitHub only at stage 11, then drop it |
| 29 | AD-3, AD-23, SH-3 | Unverified Modal behaviours (lookup by tag, Volume SQLite commits, counter survival) | Spikes with pass criteria and fallbacks |
| 30 | PRD §9, §11, "final" labels, Deferred cross-references | Resolved questions are still open in the PRD; the wrong question number is cited (UX is OQ4); no viable injection detector yet | Update §9 and §11; fix the references; interim rule-based screening |
| 31 | FR-19, FR-71, AD-13 vs §1, §2.2 | Demo knowledge bots could reach real customers, who may type personal data | A "Don't enter personal details" warning; a PII pre-filter before logging; a stated boundary |
| 32 | EXPERIENCE Key Flow 2 | "Tue 2 Dec" is a Wednesday in 2026 | Derive the date from the seed fixture |

## Edge-case hunter: 64 findings (condensed)

**Verification and sessions**
- 3 wrong codes behaviour conflicts with FR-49.
- No-match, ambiguous and guest emails have no state.
- Re-verifying as a different email leaves the old customer's data in the history.
- An expired session still shows the name.
- The email and code reach the model.

**Streaming and answers**
- Streamed text later fails the citation or abstain checks (needs buffering or a retract event).
- The stream drops mid-answer.
- New chat or a reload while a request is in flight.
- A queued question while waking or offline is lost or sent twice.
- The countdown hits 0 before ready.
- Blocked or error states have no hand-off route.
- An answer states facts with no citations.

**Limits and money**
- The daily cap and reserve-spent states share wording.
- The visitor key can be spoofed.
- Builder limit values aren't validated (0, negative, unaffordable).
- The meter crashes before committing a charge.
- The kit ledger diverges from the provider balance.
- The cap is below reserve plus buffer, or shared by several bots.
- The "build allowance" has no line in AD-26.

**Optimize and gate**
- No DPO recipe survives.
- The pair redo loop has no cap.
- Abort counting conflicts (TG-6 vs FR-29).
- Infrastructure errors count as bot failures.
- A job finishes during a pause.
- Two targets split, one passing and one failing.
- The parity cases come from the sealed rehearsal set (they would have to leave the vault).
- Parity hangs on a CPU-only Mac.
- Skipping the website forces a gate re-run for the local target (a backward step).
- A failed bot has no defined end path.
- A factory-caused failure blocks a no-change restart.
- Exam shopping through trivial restarts.
- Unrelated apps in the workspace trip the audit.
- Non-Modal providers lack the vault primitives.

**Front door and Build**
- MX timeout handling conflicts with FR-10.
- Hand-off key delivery; an expired transcript ID.
- A mailto link that's too long.
- Refund dedupe never re-offers.
- A refund request in bots without a refund flow.
- Records unavailable mid-chat.
- The dev store resets while the demo is live.
- Zero or multiple orders, or no delivery date, in the tiles.
- The tested link 404s.
- Chips leak, or fewer than 2 qualify.
- A source with no https URL.
- robots.txt errors and crawl-delay maths; no minimum for "empty".
- Unreadable or locked files loop forever.
- `data_class` fail-closed conflicts with FR-20's redact rule.
- A false-positive secret during the zero-prompt build.
- No cap on kept flagged passages.
- The gap-cap unit (capability vs question).
- Fewer than 3 builder question clusters.
- A declined fresh session, or an edited sealed question.

**Lifecycle and UI**
- A kit upgrade between pause and resume.
- Git is missing or has no identity.
- A history rewrite after the facts file is frozen.
- Rollback can't confirm and blocks sign-out.
- The Vercel name is taken, or there are too few wakes to measure p99.
- Retinted palettes break the contrast of other elements.
- A very long business name.
- Long or non-English input; context growth.
- Screen-reader announcements for state changes.
- The source-type tag map.
- Gemini errors and the kappa shortfall.
- A model hash mismatch after download.

## Structure: 3 groups

- **PRD (23 rows, about 1,500 fewer words possible):**
  - the report-card facts are stated twice
  - the Modal and $30 explanation is repeated 5 or more times
  - requirement numbers are out of order (FR-13, FR-14, FR-67 to FR-72)
  - the maintainer-only sections are mixed in with builder features
  - three glossary entries for "demo"
  - FR-30, FR-49 and FR-55 are overlong
  - **the §5 line "No support for local Docker bundles that builders run themselves" contradicts FR-37**
  - the pipeline order differs between §4 and FR-61
- **Architecture (15 rows):**
  - the gating rule is stated 3 times, and the copies already differ ("GPU" vs "CUDA")
  - **the Ship flowchart declares node L twice and is missing an exit**
  - Deferred rows are stale now that the stage spines exist
  - the parent spine doesn't point down to the stage spines
  - the "Release bar" belongs in OP-10
- **UX (11 rows):**
  - the contrast rule is stated 4 times
  - the UI strings are duplicated across tables
  - responsive rules are split across both files
  - the anti-patterns mostly repeat rules owned elsewhere

## Prose: 3 groups

- **PRD (21 rows):**
  - dangling modifiers
  - undefined "model work"
  - "parity" means two things
  - "SLM", "CLI" and "CI" are never spelled out
  - missing serial commas
  - "the user decides" should be "the maintainer"
- **Architecture (33 rows plus 7 minor):**
  - garbled sentences in OP-8, OP-5, BD-6, BD-7 and BD-10
  - the testgen paradigm contradicts TG-3 on what the holdout releases
  - one thing with two names: exam and frozen set, gate commitment and `gate_inputs`, "add data or accept" and "added to or left out", hand-off and handoff
  - mixed US and UK spelling
- **UX (18 rows plus 6 minor):**
  - a broken "DESIGN.md.Components" reference
  - "Daily cap" vs "monthly limit"
  - "Try again" vs "Retry"
  - text-faint vs text-muted for the source numbers
  - mixed US and UK spelling
  - "1 sources" needs a plural rule

## Status after fixes (2026-12-03)

| Finding | Status |
| --- | --- |
| 6: agent can reach the exam between audits | **Fixed.** The user chose a separate exam vault. AD-7, TG-3..TG-8, TG-11 and TG-12 were rewritten: a second Modal workspace that only the builder administers, a doorbell key that returns scores only, a no-network sandbox, counters kept in the vault, a contamination scan and a "too good to be true" alarm. |
| 7: PRD says "isolated" without the limit | **Fixed.** FR-30, FR-42, FR-66 and the glossary now state the isolation level and its limit. |
| 21 (chips part): chips could leak exam-side questions | **Fixed.** Chips come from probe-side questions only (EXPERIENCE, SH-1). The stream and tile contract part is still open. |
| Edge case: unrelated apps in the workspace trip the audit | **Fixed for full isolation:** the workspace audit now applies only to the reduced-isolation fallback. |
| 5: provider-agnostic claim vs Modal-only mechanisms | **Fixed.** The user chose to keep other providers. AD-15 now has a seven-item capability checklist. v1 ships Modal and Google Cloud adapters, and other providers need a passing adapter. AD-23 and AD-26, FR-4 and FR-68 were updated, including Google Cloud's one-time credit. |
| No plan B if the fine-tune can't beat the base | **Fixed.** FR-54 is now a one-time, pre-registered proof (sealed split plus at least 3 held-out businesses built end to end). If the fine-tune misses, the result is published and the user chooses between another round and launching on the base model. AD-28 publishes every evaluation and technique choice in the factory README. |
| 9: manual checklist vs CI on Mac/Windows | **Fixed.** CI runs parity on Modal; Mac and Windows run it in the manual release checklist (FR-1, FR-35). |
| 15: three formulas for the 30% cap | **Fixed.** One `contract/` formula, used by FR-17, FD-9 and TG-4. |
| 23: real vs fictional training businesses | **Fixed.** FR-53 and §6 allow real businesses with permission, matching AD-17. |
| 30: stale open questions | **Fixed.** §9 questions 1–6 marked answered with pointers; §11 assumptions updated. |
| 32: "Tue 2 Dec" | **Fixed.** Tue 8 Dec, taken from the seed fixture. |
| Structure: §5 Docker line, Ship node L, stale Deferred rows, parent not pointing to stage spines | **Fixed.** |
| Prose: OP-5, OP-8, BD-6, BD-10, testgen paradigm vs TG-3, SLM/CLI/CI, exam = frozen set, two parities, "model work", "build allowance", UX cross-reference, Retry vs Try again, plural sources, text-faint vs text-muted, Demo 1 fine print | **Fixed.** |
| Still open | Design decisions 1, 2 (partly), 8, 10–14, 16, 19–21 (stream and tile part), 25–29, 31; most edge cases; PRD repetition trims; US/UK spelling. |
| 27: shared behaviour set leaks through public repos | **Fixed.** The user chose fresh variants: only patterns are public, and each bot's vault writes new wording (TG-1, FR-30). |
| 1: opening the page wakes the GPU | **Fixed (agent-decided).** The page talks only to the front desk; the model wakes on typing or a chip tap, at most once per visitor every 10 minutes (SH-3, EXPERIENCE). |
| 2: reserve, daily cap and meter not reconciled; visitor key undefined | **Fixed (agent-decided).** Daily cap = what the reserve funds, at most 500; signed visitor token; values validated (AD-14, AD-26, FR-70). |
| 8: "exactly what ships" | **Fixed (agent-decided).** FR-35 reworded: same file, snapshot and runtime; Mac runs on its processor; 20-case parity stated as a mismatch check, not a guarantee (FR-35, TG-7). |
| 10, 11: PRD missing sub-steps and the rehearsal stop-and-ask | **Fixed.** FR-61 and FR-29. |
| 12: rehearsal vs re-run deadlock | **Fixed (user chose fresh mocks).** A fresh rehearsal set after every failed gate run (OP-7, TG-10, TG-11, FR-29). |
| 14: suggestions after interview close | **Fixed (agent-decided).** Always probe side, never exam (FD-3). |
| 16: hand-off target can't open the transcript | **Fixed (agent-decided).** The hand-off carries its own redacted summary, plus Copy summary and viewer keys (FR-47, EXPERIENCE). |
| 19, 20: verification limits and missing states; email and code reach the model | **Fixed (agent-decided).** FR-49, AD-12, new EXPERIENCE states. |
| 21: stream and tile contract | **Fixed (agent-decided).** `StreamEvent` and `OrderTile` in AD-10. |
| 25: statistics behind ±2 points and the 90% bar | **Fixed (agent-decided).** The exam is held constant by hash, confidence intervals are published, and the bar is at least 9 of 10 held-out businesses (FR-60, SM-5, TG-9). |
| 26: cost basis and latency | **Fixed (agent-decided).** Hardware share shown at 8 and 24 hours a day, the claim must hold on the cloud row, latency rows added, and SM-2 marked as a target (FR-55). |
| 28: cleanup and broad GitHub scope | **Fixed (agent-decided).** Provider scratch cleanup in SH-9; GitHub only at stage 11, with the broad login signed out right after the key works (AD-16, SH-7). |
| 29: unverified Modal behaviors | **Fixed.** Spikes with pass criteria and fallbacks are in the initiative spine's Open Questions. |
| 31: real customers typing personal data into demo knowledge bots | **Fixed (agent-decided).** Notice on knowledge bots and redaction before storage (FR-71, EXPERIENCE). |
| Edge cases | **Triaged.** See `edge-cases-to-stories.md`: about 30 settled in the documents, the rest become story acceptance criteria. |
| Spelling; "demo" glossary; §4 order vs FR-61 | **Fixed.** US English throughout; one glossary entry for demo; FR-61 explains the order. |
| PRD repetition trims and FR renumbering | **Not done, on purpose.** FR numbers are referenced across six documents, so they stay stable. Trimming the repeated Modal and $30 text is left for a final edit pass. |
| 13: small sites can't supply about 450 cases | **Fixed.** An early content check at stage 3 (FR-16, FD-9). The builder chooses add content, small-site mode or pause. Small-site mode shrinks only the practice sets (FR-24, TG-3, OP-7); the exam keeps its FR-32 minimums. Shown on the report card and README. |
