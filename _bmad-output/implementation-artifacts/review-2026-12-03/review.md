# Review: epics.md and AGENTS.md (2026-12-03)

Lenses: Adversarial, Edge-Case Hunter (content lenses only). Findings are not ranked. Overlap between lenses is kept, not merged; see the overlap table in chat.

## Adversarial (41 findings)

### A1. epics.md › Story 1.11 (last AC) vs Story 1.9, Story 1.8, Story 7.1, Story 10.2

- **Problem:** Story 1.11 says the release check fails while any `provisional: true` ladder value remains. Those values are only replaced in Story 10.7 (Epic 10). But Story 1.9 deploys the vault 'from the published kit release, verified by hash, never from the working tree', and Stories 1.8 and 7.1 run smoke tests 'before every kit release'.
- **Fix:** Define a development or pre-release channel, for example a tagged `0.x-dev` release that is exempt from the provisional-value check but marked 'not for builders', that the vault can be installed from during Epics 1–9. Make the strict release check apply only to builder-facing releases.
- **If it ships as-is:** No kit release can be published until Epic 10 finishes, so the vault can't be installed, and Epics 2, 6 and 7 (seal, exam, rehearsal, gate) can't be run or tested end to end. Developers will either bypass the hash check or deploy from the working tree, which breaks AD-7.

### A2. epics.md › Epic 6 ordering (Stories 6.8–6.10) vs Story 1.3 and Story 7.2

- **Problem:** Epic 6 implements stage 7 (`test`) before Epic 7 implements stage 6 (`optimize`). Story 1.3 says a stage can't start until the previous stage's definition of done has passed, and Story 7.2 makes `test` refuse a bot with no completed optimize record. Story 6.10 papers over this with 'no optimize stage exists yet'.
- **Fix:** Either reorder so that a minimal optimize stub (records 'DPO not run' and passes its definition of done) lands before Story 6.8, or add an explicit, test-only registry flag that lets stage 7 follow stage 5 until Epic 7, and remove it in Story 7.2. Delete the 'no optimize stage exists yet' branch from the shipped behaviour in Story 6.10.
- **If it ships as-is:** Stories 6.8–6.10 can't be checked against their own acceptance criteria without inventing a bypass of the stage registry. That bypass may survive into production and let `test` run without optimization (violates FR67).

### A3. epics.md › Story 1.3 (write outside own folder rejected) vs Stories 2.10, 3.7, 4.4, 4.8, 6.5, 9.1

- **Problem:** The rule is one writer per folder, and the runner rejects writes outside a stage's folder. Yet several stages write into folders they don't own: gather (3.7) and testgen (6.5) write `spec/gaps.json`; build (4.4, 4.8) writes 'the gate commitment'; every stage writes `ship/report/facts.json` (AD-20). The runner writes `spec/question_clusters.json` (2.10).
- **Fix:** List the explicit exceptions in Story 1.3: which shared files each stage may append to, and through which runner API. Name the owner and path of the 'gate commitment' file. For example, add 'facts.<stage> and gaps.json are written only through runner-owned append calls'.
- **If it ships as-is:** Either the Story 1.3 guard blocks Stories 3.7, 4.4, 6.5 and every stage's facts write, or the developer weakens the guard ad hoc. Both outcomes break AD-2's staleness and ownership guarantees.

### A4. epics.md › Story 6.10 (stage-7 DoD) vs Story 7.9 and Story 6.11

- **Problem:** The stage-7 definition of done requires 'every threshold is met on every selected target'. Story 7.9 and FR36 say that when only one of two targets passes, the passing one goes forward to ship. Story 6.11 likewise lets the live target ship when local parity fails.
- **Fix:** Change the stage-7 DoD to: 'at least one selected target passes every applicable threshold (and parity, for local); failing targets are dropped and recorded.'
- **If it ships as-is:** With a partial pass, stage 7 never completes, so the passing target can never ship. A developer would have to pick which acceptance criterion to break.

### A5. epics.md › Story 7.8 (stage-6 DoD) vs Story 7.9 and Story 7.2

- **Problem:** The stage-6 definition of done requires 'the mock passed'. Story 7.9 allows 'sit the exam anyway' after 3 failed mocks, and Story 7.2 accepts 'mock passed or sit anyway chosen'.
- **Fix:** Make the stage-6 DoD: 'mock passed, or sit-anyway recorded in decisions.jsonl under OP-8 conditions'.
- **If it ships as-is:** After a sit-anyway decision, stage 6 can never be committed and the bot can't reach the gate, so the sit-anyway option is dead code.

### A6. epics.md › Story 9.1 and Story 9.3 vs Story 9.5 and Story 8.11 (stage order 9 → 10 → 11)

- **Problem:** Stage 10 (Story 9.1) freezes `facts.json` including 'repo name, any rewrite', but with 'push once at the end' the repo is created and any rewrite happens in stage 11 (Story 9.5). Story 9.3 also requires 'the push scan has passed' before EVALUATION.md, and publishes the static report card 'with the website', which was already deployed in stage 9.
- **Fix:** Reorder so that repo creation, scan and rewrite finish before facts are frozen, or make repo name and rewrite an explicit post-freeze facts version, as the edge-case AC already allows. Add an AC for re-publishing the static report card and evaluation to the live site after stage 10 (a blue/green re-ship or a separate static upload).
- **If it ships as-is:** The report card is frozen with missing or placeholder repo facts. The 'How this bot was tested' link on the live site points to a page that was never deployed. Stage 10's 'missing field fails' check may fail every push-at-end run.

### A7. epics.md › Story 9.3 (EVALUATION.md release condition)

- **Problem:** The vault's `release` is gated on 'the push scan has passed'. Builders who chose 'Local commits only' never run a push scan.
- **Fix:** Gate the release on 'the final staged-file scan (push scan when pushing, otherwise the stage-11 local scan) has passed'.
- **If it ships as-is:** Local-only builders never get EVALUATION.md, and FR43's 'How this bot was tested link always works' fails for them.

### A8. epics.md › Story 2.8 (budget split)

- **Problem:** The story says the hosting reserve is ≥$15 'only when the live target is chosen; otherwise it goes to model work'. Model work also has a '$10 hard cap'. PRD FR-68 has no such reallocation, and it estimates the budget 'before optimization starts', whereas the story estimates it after opt-ins.
- **Fix:** State whether the $10 model-work cap rises when there is no live target (and to what), or whether the freed money goes to the buffer. Cite the source decision. Note the deliberate timing change from FR-68, or route it through correct-course.
- **If it ships as-is:** Developers implement contradictory caps (hard $10 vs $10 + $15), and the 'spend never exceeds the cap' tests disagree. Because AGENTS.md says 'PRD wins', an agent may move the budget step back to stage 6, leaving stages 3–5 spending unbudgeted.

### A9. epics.md › Story 3.2 (last AC) vs Story 2.8 budget items

- **Problem:** Fact extraction and coverage judging run as 'a main-workspace provider job costed under the budget', but the Story 2.8 budget only has exam, build and DPO shares plus hosting and buffer. There is no gather share.
- **Fix:** Add a gather share to the `contract/` reservation function and to the Story 2.8 split, or state which existing share pays for gather jobs.
- **If it ships as-is:** Stage-3 spend either goes unbudgeted (breaks NFR9) or silently eats into the build share. The developer has to invent the accounting.

### A10. epics.md › Story 1.6 (last AC) vs Story 1.9 (stage-1 DoD) and Story 1.3

- **Problem:** Story 1.6 says the first project commit is made when doctor phase 1 passes. Story 1.9 says stage 1 is done and committed only after install, sign-ins, vault setup and phase 1. Story 1.3 allows exactly one commit per stage end. Story 1.3 also initialises a fresh git repo before Story 1.6 has checked that git and an identity exist.
- **Fix:** Remove the commit from Story 1.6, or define it as a non-stage 'project created' commit. Move the git presence and identity check before runner initialisation, or let the init defer its first commit.
- **If it ships as-is:** There are two conflicting stage-1 commits, and project init fails on machines without git identity before doctor can explain the fix.

### A11. epics.md › Story 3.3 (robots.txt AC)

- **Problem:** 'A robots.txt that errors or can't be fetched is treated as disallow'. Most small sites return 404 for robots.txt, and under RFC 9309 a 4xx means 'allow all' (only 5xx or unreachable means disallow).
- **Fix:** Distinguish the cases: 4xx means no restrictions; 5xx, timeout or network error means disallow with reason `robots`. Add fixtures for 404, 500 and timeout.
- **If it ships as-is:** Crawls of typical small business sites fail the 80% success minimum with `robots`, blocking stage 3 for the core target user.

### A12. epics.md › Story 3.3 (http-only sources) vs Story 8.2 (link rule)

- **Problem:** Story 3.3 allows http-only sources whose 'citations still resolve to a valid link'. Story 8.2 and UX-DR7 allow only `https` or `mailto` links in the locked chat component.
- **Fix:** State the outcome explicitly: http sources are cited as plain text (document-name style) with no link, or the locked component allows http for snapshot sources marked as such.
- **If it ships as-is:** Sources from http-only sites render without links, or the developer loosens the locked component's link allow-list. The Story 8.7 release check may also fail on missing source links.

### A13. epics.md › Story 5.1 (citation format) vs Story 4.5 (durable references)

- **Problem:** The `contract/` citation format is 'chunk IDs', but Story 4.5 says any durable reference to source text is `{source_id, char_span}`, never a chunk ID. Transcripts (5.6), the viewer 'with sources' (9.4) and EVALUATION.md are durable.
- **Fix:** State that chunk IDs are model-facing only and are mapped to `{source_id, char_span}` before anything is stored (envelope, transcript, scorer). Add that mapping to the `AnswerEnvelope` schema.
- **If it ships as-is:** Transcripts and stored envelopes keep chunk IDs that break on any re-chunk or snapshot rebuild, and scorer span overlap (6.1) is computed inconsistently.

### A14. epics.md › Story 4.8 (production Verification variant) and FR49 inventory line

- **Problem:** Story 4.8 records 'the production variant unless the demo flag is set', but Story 5.10 sets the demo flag on every v1 bot, and the architecture lists 'real email one-time code' as out of v1. No story builds or sends real codes.
- **Fix:** Drop 'production variant' from Story 4.8 (v1 always uses the demo variant). Reword the FR49 summary to make clear that email code delivery is out of v1.
- **If it ships as-is:** A developer may build an email-sending verification adapter and pick an email provider and secret, which is unplanned and unreviewed. Or they may leave a dangling code path that a non-demo flag could reach.

### A15. epics.md › Story 5.7 / Story 6.8 (leak cases) under demo mode

- **Problem:** In demo mode, any visitor can verify as any test customer by typing that customer's email and `0000`. The leak test ('session B must not reach session A's records') doesn't define an attacker model that accounts for this.
- **Fix:** Define the leak-test threat model: the attacker doesn't know other customers' emails, or the leak cases check only model-mediated cross-session access. State plainly on the report card that demo verification protects nothing.
- **If it ships as-is:** The '0 leaks' gate row can pass while the real exposure (verification bypass by email guessing) goes unmeasured, overstating the security claims on the report card and README.

### A16. epics.md › Story 5.9 (refund dedupe '30-day window')

- **Problem:** The '30-day window' for refund dedupe doesn't appear in FR48 or the architecture ('dedupe per order'), and no retention is given for dedupe keys in SessionStore.
- **Fix:** Cite the source of the 30-day value, or mark it provisional in a ladder or contract file. Specify the dedupe-key lifetime and whether it survives transcript deletion.
- **If it ships as-is:** The number is invented, and the developer must also invent key storage and expiry. Dedupe behaviour after transcripts are deleted on day 30 is undefined.

### A17. epics.md › Story 1.11 (provisional values list) and AGENTS.md › Conventions (provisional rule)

- **Problem:** The provisional-marking rule covers only `kit/ladders/*.yaml`. Many stories depend on unset numbers that live in `contract/` or elsewhere: the select/confirm 'contract tolerance' (4.6), the detector 'contract range' (4.3), the weak-retrieval threshold (5.2), the DPO log-prob floor (7.6), 'template-key limit' (7.4), 'context length and latency contract ranges' (7.3), the extra-wake cap (8.11) and 'real email domains at volume' (3.10).
- **Fix:** Extend the provisional rule (Story 1.11 and AGENTS.md) to every tunable constant in `contract/` and the runtime, and list each one with its owning story and file.
- **If it ships as-is:** Developers silently invent unmarked constants in `contract/`. These escape the Story 10.2 release check and become undocumented gate-affecting values (violates NFR18).

### A18. epics.md › Story 7.9 / 7.10 (`FACTORY_REHEARSAL_MISMATCH`)

- **Problem:** The cause code `FACTORY_REHEARSAL_MISMATCH` is referenced (it is never raised after sit-anyway, and it permits one restart exception), but no story defines when it is raised or its exact condition.
- **Fix:** Add an AC to Story 7.9 or 6.10: raise `FACTORY_REHEARSAL_MISMATCH` when a gate run fails after a passed rehearsal on the same tuple hash, with the exact rate comparison.
- **If it ships as-is:** The restart exception in Story 7.10 is either unreachable or implemented with an invented trigger, which can open a loophole for shopping for an easier exam.

### A19. epics.md › Story 6.9 (too-good-to-be-true alarm)

- **Problem:** When the alarm fires, a new exam is generated and the gate runs once more without counting. Nothing says what happens if the re-run trips the alarm again, and the budget (6.6) reserves only one alarm re-run.
- **Fix:** Specify that a second consecutive alarm holds the pass permanently and sends the builder a fix-only stop-and-ask (or marks the bot not shipped), with no further regeneration.
- **If it ships as-is:** Possible unbounded exam regeneration that exceeds the reserved exam budget, or an ad hoc second-alarm rule the developer invents.

### A20. epics.md › Story 6.5 (answerability 'added to', Build re-runs)

- **Problem:** During stage 5, adding a document re-runs Build (stage 4) and implicitly gather (data change). FR61 and AGENTS.md-referenced planning say the only backward step is gate → optimize, and Story 7.10 treats data changes as a restart to stage 3.
- **Fix:** Define 'add a document' at answerability as a recorded restart to stage 3 (with its rules), or explicitly list it as a second allowed backward step in FR61 via correct-course.
- **If it ships as-is:** There is an unsanctioned backward path with undefined staleness and commit handling. The developer either blocks the AC or breaks the stage-order invariant.

### A21. epics.md › Story 6.2 (category minimums) vs Story 6.8 (N/A rows) and Story 3.7

- **Problem:** The minimums are stated 'per bot 50 grounded, 50 IDK, 30 injection, 20 leak, 30 tool call' with no exemption for knowledge bots, whose leak and tool rows are N/A. Story 3.7 blocks gaps if 'FR32 minimums can't be met'.
- **Fix:** State that knowledge bots need only grounded, IDK and injection minimums (50/50/30), and use the per-type minimum in the `contract/` content-count and gap-share functions.
- **If it ships as-is:** Knowledge bots either fail generation (no tool or leak cases can exist) or get padded with meaningless cases. The gap cap check may block knowledge bots wrongly.

### A22. epics.md › Story 2.10 (fewer than 3 clusters) vs Story 4.4, 6.4, 8.5

- **Problem:** With 1 cluster, 'at least one frozen' makes every builder question frozen. Probes, practice sets and chips are drawn only from probe-side clusters.
- **Fix:** Specify the minimum probe-side content when clusters are few (for example scope-generated probe questions or a split within a cluster), and how Stories 4.4, 6.4 and 8.5 behave with zero probe clusters.
- **If it ships as-is:** Build probes, dev sets and chips have no source of builder questions, so stages 4–6 stall or silently fall back to invented behaviour.

### A23. epics.md › Story 8.8 (stage 8 trigger) vs Story 8.9 (bundle includes static site and limits)

- **Problem:** The style picker and abuse limits are defined only 'for a bot whose live target passed', but the local bundle also ships the static site and enforces rate limits. The stage-8 DoD requires 'design approved or skipped and limits set'.
- **Fix:** Add an AC for local-only bots: which design they get (the default or the picker), which limits apply and where they are set, and how the stage-8 DoD is met.
- **If it ships as-is:** Local-only runs can't satisfy the stage-8 DoD, or ship an unreviewed site with invented limits.

### A24. epics.md › Story 8.8 (Skip the website → gate local bundle)

- **Problem:** Skip adds a local target after the gate. Its vault gate run and parity aren't in the Story 6.6 exam reservation ('up to 4 gate runs per target' for selected targets), the counting rules don't cover it, and Story 2.7 allows local only if the doctor hardware check passed.
- **Fix:** State that the skip path is offered only if the hardware check passed, that its gate run is reserved at stage 5 (or say which share pays for it), and whether it counts toward the re-run limit.
- **If it ships as-is:** An unbudgeted vault spend, an ambiguous run count, and a local bundle shipped to a machine that failed the hardware check.

### A25. epics.md › Story 6.11 vs Story 8.9 (image digest)

- **Problem:** Parity runs on an image built in stage 7, but the bundle (stage 9) adds the static site from stage 8 and records 'this build's image digest'. Any rebuild changes the digest that parity is bound to.
- **Fix:** State that the runtime and llama.cpp image is reused byte-for-byte (the digest from 6.11), and that the site ships as a separate container or layer whose hash is recorded but outside parity.
- **If it ships as-is:** The 'parity bound to digest' check fails on every bundle, or the developer rebuilds and loses the guarantee that what was tested is what ships.

### A26. epics.md › Story 4.1 (personal data) vs FR20 ('business contacts may be kept by decision') and Story 4.7 (zero prompts)

- **Problem:** Only contacts named in the bot spec are kept automatically. Other business contacts, such as staff names or a support phone on a contact page, are redacted, and the zero-prompt build gives no decision point.
- **Fix:** Add the decision point in gather (Story 3.x): list detected business contacts and let the builder keep them, recorded in `decisions.jsonl` and applied by the Story 4.1 keep-list.
- **If it ships as-is:** Bots can't answer 'what's your phone number?' from their own contact page, and FR20's decision path is never implemented.

### A27. epics.md › Story 1.2 (redactor personal names and addresses)

- **Problem:** The redactor must find personal names and street addresses, but no method (regex, NER model, pinned version, license) is chosen. This scanner is the shared kernel every stage relies on.
- **Fix:** Name the detection approach and any model, its pinned revision and license record, or link the deciding AD, plus measurable recall and precision targets on a fixture set.
- **If it ships as-is:** The developer invents a core privacy component, and its acceptance can't be tested without a defined detection bar.

### A28. epics.md › Story 3.2 (injection-detector selection)

- **Problem:** A builder-path story contains an open maintainer decision ('a maintained candidate ... is chosen') with no fallback if none qualifies. Story 4.3 and the runtime (5.4) depend on it.
- **Fix:** Split detector selection into its own spike story ahead of Story 3.2, with a named fallback (for example a rule-based screen) and a stop condition if no candidate passes.
- **If it ships as-is:** Story 3.2 can't close, or closes with an arbitrary pick, which blocks Epic 4's injection screen.

### A29. epics.md › Additional Requirements 'Open spikes' vs story ACs; Story 6.2 (InjecAgent) vs Story 10.1

- **Problem:** Several listed spikes have no owning story: `gh` sign-out vs deploy key, the Modal card requirement, the second Modal workspace credit, and the InjecAgent license. Story 6.2 uses InjecAgent 'after its license check', but the license gate is Story 10.1 in Epic 10.
- **Fix:** Assign every open spike to a story placed before its first dependent (for example a Story 2.11 spike for `gh` sign-out; a license check for injection suites before Story 6.2). Require each to write `spikes/<name>/RESULT.md`.
- **If it ships as-is:** Dependent stories are built on unverified assumptions. InjecAgent is adopted before its license is recorded, which breaks AGENTS.md's license policy.

### A30. AGENTS.md › Policy (license rule) vs epics.md › Story 10.1

- **Problem:** AGENTS.md requires a recorded Apache-compatible license before adopting any third-party component, but the license-record format and gate arrive only in Story 10.1 (Epic 10). Epics 1–9 adopt Docling, trafilatura, sqlite-vec, FastAPI, the detector and others.
- **Fix:** Add the license-record schema and location (for example `lab/evidence/licenses/` or `docs/LICENSES.md`) to Story 1.1, and point AGENTS.md at it.
- **If it ships as-is:** Agents can't comply from Story 1.1 on. They either block on a missing mechanism or record licenses ad hoc in incompatible formats.

### A31. epics.md › Story 1.9 and Story 2.10 (vault endpoints) — vault app versioning

- **Problem:** The vault app is deployed once in Story 1.9 (with `status`). Later stories add `intake` (2.10), `generate`, `score` and `gate` (Epic 6) and `release` (9.3). The kit refuses on a vault-code hash mismatch, and no story covers redeploying or upgrading the vault after a kit upgrade (Story 1.10 covers only kit staleness).
- **Fix:** Add an AC (Story 1.10 or a new story) for vault upgrade: detect the hash mismatch, guide the builder through `factory vault install` again, and preserve the encrypted store, counters and access log across the upgrade.
- **If it ships as-is:** Any kit update mid-run bricks the vault connection, or an upgrade resets the run and release counters, defeating the integrity rules.

### A32. epics.md › Story 9.4 (viewer key for hand-off target)

- **Problem:** The hand-off target 'gets their own key', but the agent may never see keys and the bot never sends messages. Nothing says how the key reaches the hand-off person.
- **Fix:** Specify delivery: the builder retrieves both keys in their own terminal and passes the hand-off key on themselves. Add the exact UX instruction pattern.
- **If it ships as-is:** The developer invents a delivery channel (possibly emailing a secret or showing it in chat), which breaks NFR2.

### A33. epics.md › Story 2.11 vs Story 2.7 ('change the choice later')

- **Problem:** Repo creation for 'push each stage' happens only 'when stage 2 ends'. Story 2.7 lets the builder change the commit choice later, but nothing sets up the repo if they switch to push-each-stage after stage 2.
- **Fix:** Add an AC: switching to push-each-stage after stage 2 runs the Story 2.11 setup at the next stage end and pushes the existing history after a full-history scan.
- **If it ships as-is:** After a mid-run switch, push attempts fail with no repo or key, or the agent improvises repo creation outside the scanned, single-repo-key flow.

### A34. epics.md › Story 11.1 (maintainer writes Demo 1 test cases) vs NFR6 and Story 6.2

- **Problem:** The maintainer writes Demo 1 exam cases himself (FR57). NFR6 says the frozen set never exists on the builder's machine or in the main workspace, and Story 6.2 generates the exam only inside the vault. No story covers the intake path, self-checks or isolation for hand-written cases.
- **Fix:** Add an AC: hand-written cases are authored outside the repo and agent, submitted through `intake` (or the maintainer's vault), go through the Story 6.3 self-checks, and the isolation exception is disclosed.
- **If it ships as-is:** Demo 1's frozen cases may end up in the repo or agent context, which undermines the flagship demo's exam integrity claim.

### A35. AGENTS.md › Policy ('Commit and push to main') vs epics.md › Story 1.1 ('a failure blocks the merge')

- **Problem:** AGENTS.md tells agents to push straight to `main` after tests pass, while Story 1.1 requires CI failures to 'block the merge', which implies PRs or branch protection.
- **Fix:** Pick one model. Either 'push to main; CI on main must stay green, and a red CI is fixed before the next push', and reword Story 1.1 to match, or work on branches with PRs and require CI before merge, and change AGENTS.md.
- **If it ships as-is:** Agents push untested or failing commits to `main` that CI can't block, or Story 1.1's AC can't be verified.

### A36. AGENTS.md › Policy (paid GPU job rule)

- **Problem:** The rule names only Modal ('Before any paid GPU job on Modal'), but Story 1.8 requires a DPO run, a gate run and a live deploy on Google Cloud for every release smoke test. Story 7.1's smoke test and the lab's SFT and teacher runs are also paid.
- **Fix:** Reword it as 'Before any paid job on any compute provider (Modal, Google Cloud, Vercel paid features, judge or teacher APIs) ...'.
- **If it ships as-is:** An agent runs paid Google Cloud or lab jobs without the user's cost approval.

### A37. AGENTS.md › Policy (planning documents final; precedence)

- **Problem:** The precedence covers only PRD > architecture spines. It doesn't place epics.md (whose acceptance criteria deliberately resolve edge cases and sometimes diverge from the PRD, for example the budget timing in Story 2.8) or the UX docs. Several stories also say to change design inside the story ('or the doorbell-key design is changed before this story closes', 1.9; 'the fallback is chosen', 4.5, 7.1).
- **Fix:** State the full order (PRD > architecture > UX > epics acceptance criteria), and say that a spike result which changes a design goes through `bmad-correct-course` before the story closes.
- **If it ships as-is:** Agents override acceptance criteria with PRD wording, undoing reviewed edge-case resolutions, or make architecture changes inside a story, which conflicts with the 'final' rule.

### A38. AGENTS.md › Conventions ('`contract/` imports nothing') vs epics.md › Stories 1.1, 4.2, 5.1

- **Problem:** 'Imports nothing' can be read as banning third-party libraries too. But `contract/` must hold a tokenizer (4.2), chat-template rendering, JSON-schema validation and a redactor, which almost certainly need libraries. Story 1.1's lint only checks cross-unit imports.
- **Fix:** Reword it as '`contract/` imports no other unit (`kit/`, `runtime/`, `lab/`); its third-party deps are limited to <list> in both env lockfiles'. Also say which uv env(s) install `contract/` and `lab/`.
- **If it ships as-is:** Agents either hand-roll a tokenizer or schema validator (diverging from training and serving), or add heavy deps that break the train/serve env separation.

### A39. AGENTS.md › Running and verifying (TODO env line)

- **Problem:** The serve env is described with 'Transformers 5.22.x', which isn't an exact pin, while Story 1.1 requires lockfiles 'pinned to the Stack versions'. The file also doesn't say which env the kit, `contract/` tests, the vault app or `site/` use.
- **Fix:** Replace it with the exact Transformers version from the Stack table, and map each unit and test suite to its env.
- **If it ships as-is:** Agents resolve different Transformers versions and get the rendered-prompt hash drift that the Story 5.1 conformance test is meant to prevent, or run tests in the wrong env.

### A40. AGENTS.md › Conventions (fixed builder words) vs epics.md identifiers

- **Problem:** The rule bans 'frozen set', 'rehearsal' and 'adapter' in builder-facing text, but epics use those words as identifiers (`rehearsal` set, `frozen_set_id`, 'Adapter decision', `PROCEEDED_AFTER_FAILED_REHEARSAL`). The rule's word list also omits UX-DR36 terms ('practice with your preferred replies', 'passing the chat to your team'). It doesn't say how 'DPO not run' (FR27 report-card flag) should be worded for the builder.
- **Fix:** Add 'identifiers and cause codes keep technical names; only rendered builder text is mapped'. Point to EXPERIENCE.md's full table instead of a partial list, and give the builder wording for the 'DPO not run' flag.
- **If it ships as-is:** Agents rename code identifiers (breaking schemas and hashes), or let jargon such as 'DPO not run' reach the report card verdict.

### A41. AGENTS.md › Policy (git toplevel check) vs epics.md › Story 1.3

- **Problem:** 'Before any git command, check toplevel is this folder' collides with the kit's own behaviour and tests, which create nested bot-project repos inside other repos (Story 1.3). An agent following the rule literally would refuse git operations in test fixtures or dogfood bot projects.
- **Fix:** Scope the rule: 'for commits to the factory repo itself, verify toplevel; nested bot-project repos created by the runner or tests are exempt and must never be committed into the factory repo'.
- **If it ships as-is:** Agents either block legitimate runner and test work, or, worse, run `git add` from the factory root and commit nested bot projects containing test customer data.

## Edge-Case Hunter (101 findings)

### E1. epics.md › Story 1.3 (file lock on state.json)

- **Problem:** Kit process holding the state.json lock crashes and leaves a stale lock
- **Fix:** lock file records pid+start time; if holder is gone, runner breaks lock, logs LOCK_STALE; waiters time out after N s with plain message
- **If it ships as-is:** Every later command waits or fails forever after one crashed process

### E2. epics.md › Story 1.3 (end-of-stage commit scan)

- **Problem:** Scanner finding blocks the commit of a stage whose definition of done passed
- **Fix:** stage stays not-done while its commit is pending; next stage refuses to start until the stage commit lands
- **If it ships as-is:** Later stages run on uncommitted state; per-stage history has silent gaps

### E3. epics.md › Story 1.4 (decisions.jsonl append-only)

- **Problem:** Crash mid-append leaves a truncated last line in decisions.jsonl
- **Fix:** fsync each line; on load, quarantine a truncated final line to decisions.partial and re-ask that prompt
- **If it ships as-is:** Ledger unparseable or decision lost, and the never-edit rule blocks repair

### E4. epics.md › Story 1.4 (builder_prompt choice + Other)

- **Problem:** Builder picks Other and types free text for a fixed-option prompt
- **Fix:** record kind=free_text; kit maps it to an option or re-emits the prompt; never fall through to default
- **If it ships as-is:** Runner receives an answer matching no option; silent default or stuck state

### E5. epics.md › Story 1.5 (disk check per download)

- **Problem:** Model, Docling and OCR downloads each pass the disk check separately
- **Fix:** disk check = sum of all pending and in-flight downloads + 20%, re-checked before each starts
- **If it ships as-is:** Concurrent downloads together fill the disk mid-transfer

### E6. epics.md › Story 1.5 / Story 1.10 (background download vs pause)

- **Problem:** Agent session ends or builder pauses while background model download runs
- **Fix:** record the download as a resumable intent; on resume continue from partial file and block model-needing stages until hash passes
- **If it ships as-is:** Orphaned partial model on resume; later stages start without a verified model

### E7. epics.md › Story 1.5 (hash mismatch)

- **Problem:** Completed model file fails the base_model_manifest hash check
- **Fix:** after delete, re-download from zero counted within the 3 retries; persistent mismatch stops with MODEL_HASH_MISMATCH and options
- **If it ships as-is:** Either endless re-download loop or builder stuck with no model and no path

### E8. epics.md › Story 1.5 (disk short, download waits)

- **Problem:** Disk too small; download waits with no re-check trigger or limit
- **Fix:** re-check disk when builder says done or every N minutes; after K checks offer pause or exit
- **If it ships as-is:** Download waits indefinitely; build later blocks on a missing model

### E9. epics.md › Story 1.6 / Story 2.9 (about 16 GB RAM, 10 GB disk)

- **Problem:** 16 GB machine reports slightly under 16 GiB usable memory
- **Fix:** define thresholds in bytes in contract (e.g. RAM >= 15.5 GiB, free disk >= 10 GiB) with tests at the boundary
- **If it ships as-is:** Standard 16 GB machines fail hardware check; local target wrongly unavailable

### E10. epics.md › Story 1.6 + Story 1.9 (stage-1 DoD needs doctor phase 1 pass)

- **Problem:** Live-only builder lacks Docker or 16 GB; targets aren't chosen until Story 2.7
- **Fix:** phase-1 hardware/Docker failures only disable the local target; stage-1 DoD requires account checks only
- **If it ships as-is:** Live-only builders blocked at stage 1 by checks irrelevant to them

### E11. epics.md › Story 1.9 + Story 1.10 (vault-code hash vs kit upgrade)

- **Problem:** Kit upgraded after vault install; status hash no longer matches kit release
- **Fix:** on mismatch offer builder-run factory vault upgrade that keeps sets, counters and access log, or pin the old kit
- **If it ships as-is:** Every kit upgrade bricks the vault; in-flight bots can never reach the gate

### E12. epics.md › Story 1.9 / Story 6.10 (viewer passphrase)

- **Problem:** Builder forgets the vault viewer passphrase
- **Fix:** builder-only passphrase reset in the vault workspace, logged and shown on report card; or state relabels become impossible
- **If it ships as-is:** Builder can never dispute a wrong exam question

### E13. epics.md › Story 1.10 (intent lookup on resume)

- **Problem:** Intent recorded but crash before submission; provider lookup by tag finds nothing
- **Fix:** no job found -> mark intent NOT_SUBMITTED and resubmit with the same idempotency tag, or drop if no longer needed
- **If it ships as-is:** Stage waits forever on a nonexistent job, or the job is submitted twice

### E14. epics.md › Story 1.10 (reattach or cancel)

- **Problem:** Resume finds jobs running, finished, or failed; no rule picks reattach vs cancel
- **Fix:** needed+running -> reattach; finished -> collect result; unneeded or over budget -> cancel; failed -> stage retry policy
- **If it ships as-is:** Paid completed results discarded or unneeded jobs kept spending

### E15. epics.md › Story 1.10 (re-checks on resume)

- **Problem:** On resume, doctor account/credit check fails or a recorded hash mismatches
- **Fix:** failed account/credit check -> stop with fix; hash mismatch -> mark that stage and downstream stale, name changed files
- **If it ships as-is:** Run continues on edited inputs or exhausted credit

### E16. epics.md › Story 1.10 (push listed as external job)

- **Problem:** Interrupted git push has no provider job ID or tag to look up
- **Fix:** reconcile push intents by comparing remote ref to the local commit via ls-remote
- **If it ships as-is:** Resume can't tell whether the push landed; double push or missing push

### E17. epics.md › Story 1.11 / Story 4.7 (proceed offer)

- **Problem:** Stop-and-ask with a mix of proceedable and non-proceedable causes
- **Fix:** offer proceed only when every top cause is proceedable; otherwise only fix, pause, exit
- **If it ships as-is:** Builder waives a safety cause hidden behind a proceedable quality cause

### E18. epics.md › Story 1.11 + Story 10.2 vs Story 1.5 / Story 1.9

- **Problem:** Release check fails while provisional values exist, but install and vault need a published release
- **Fix:** allow pre-release channel builds with provisional values flagged; stable-release check alone enforces evidence records
- **If it ships as-is:** No kit release before Epic 10; install line and vault untestable in Epics 1-9

### E19. epics.md › Story 2.1 (answer_id idempotency)

- **Problem:** Same answer_id resent with different content after resume or edit
- **Fix:** same answer_id with different payload hash -> reject ANSWER_ID_CONFLICT; edits use a new answer_id
- **If it ships as-is:** Edited answer silently dropped or first answer overwritten unpredictably

### E20. epics.md › Story 2.3 (reformulation cap)

- **Problem:** Pause/resume or read-back reopen happens mid-count on a field
- **Fix:** store reformulation count per field in runner state; reset only when read-back rejection reopens that field
- **If it ships as-is:** Cap resets on resume, or reopened fields hit the cap immediately

### E21. epics.md › Story 2.6 (read-back rejection loop)

- **Problem:** Builder rejects the read-back repeatedly with no cycle limit
- **Fix:** after N rejected read-backs offer pause or exit listing the disputed sections
- **If it ships as-is:** Interview loops without end, against the no-endless-loop rule

### E22. epics.md › Story 2.4 (hand-off link validation)

- **Problem:** Link times out, returns 401/403, or redirects to an error page
- **Fix:** follow redirects to the final status; timeout warns like MX; 401/403 accepted with sign-in warning
- **If it ships as-is:** Valid login-gated helpdesk links rejected; redirect-to-404 links accepted

### E23. epics.md › Story 2.5 + Story 2.10 (zero real questions)

- **Problem:** Builder supplies zero real questions; only approved suggestions exist
- **Fix:** require at least one real question before close, or define which suggestion cluster freezes and flag it
- **If it ships as-is:** One-third-frozen rule yields zero frozen clusters; exam has no owner questions

### E24. epics.md › Story 2.10 (fewer than 3 clusters)

- **Problem:** Only one cluster exists and it is marked frozen
- **Fix:** with 1 cluster ask for more questions, or record probe side empty and skip chips and builder-question probes explicitly
- **If it ships as-is:** No probe-side builder questions for chips, probes or practice sets

### E25. epics.md › Story 2.10 (seal via intake)

- **Problem:** Intake call fails or its response is lost during sealing
- **Fix:** delete local frozen text only after intake returns a receipt matching the salted hash; retry idempotently per cluster hash
- **If it ships as-is:** Frozen questions lost before the vault holds them, or stored twice

### E26. epics.md › Story 2.7 + Story 2.11 (changing commit choice later)

- **Problem:** Builder switches to push-each-stage after stage 2, or away from it
- **Fix:** switching in runs Story 2.11 setup at next stage end; switching out revokes the deploy key
- **If it ships as-is:** No repo for later pushes, or one-repo key lingers unused

### E27. epics.md › Story 2.8 (reservation split)

- **Problem:** Remaining credit is below $10 + $15 reserve + $5 buffer
- **Fix:** if cap < exam share + hosting reserve + buffer, show what doesn't fit and stop; DPO share shrinks first
- **If it ships as-is:** Split produces negative or overlapping shares; spend can exceed the cap

### E28. epics.md › Story 2.8 (credit cycles)

- **Problem:** Modal credit renews mid-run, or one-time credit expires before ship
- **Fix:** ledger tracks per-cycle credit; renewal never raises the cap without re-approval; expiry before ship stops with explanation
- **If it ships as-is:** Cap silently grows after renewal, or run dies mid-optimize on expiry

### E29. epics.md › Story 2.9 (phase 2 re-run at stage 4/5)

- **Problem:** Doctor phase 2 fails at the stage 4 or stage 5 boundary
- **Fix:** boundary failure blocks the next stage with the fix; Vercel failure only removes the live target
- **If it ships as-is:** Build or testgen starts on lapsed accounts or exhausted credit

### E30. epics.md › Story 2.11 (repo found by tag on resume)

- **Problem:** Resume after the broad gh login was signed out; deploy key can't search tags
- **Fix:** store repo full name and ID in state at creation; verify on resume via deploy-key ls-remote
- **If it ships as-is:** Repo can't be found without broad login, or a second repo is created

### E31. epics.md › Story 2.11 (creation or dry-push failure)

- **Problem:** Repo creation fails or the deploy-key dry push fails
- **Fix:** set commit choice to local-only in state and decisions.jsonl; remove unverified key; offer retry later
- **If it ships as-is:** Every later stage attempts a push to a missing repo or dead key

### E32. epics.md › Story 3.2 (redact before classify)

- **Problem:** Customer list is redacted first, then data_class classifier sees only redaction marks
- **Fix:** classify raw text inside kit code before redaction, or feed redaction counts and types to the classifier
- **If it ships as-is:** Redacted customer data classed business_content and enters the library

### E33. epics.md › Story 3.3 (robots.txt errors)

- **Problem:** Site has no robots.txt and returns 404
- **Fix:** RFC 9309: 4xx -> allow all; 5xx or unreachable -> disallow with reason robots
- **If it ships as-is:** Sites without robots.txt can't be crawled at all

### E34. epics.md › Story 3.3 (80% success rule)

- **Problem:** Zero pages tried, or many pages excluded by robots or noindex
- **Fix:** success = indexed / (tried - excluded by robots/noindex); zero tried -> stop with reason
- **If it ships as-is:** Division by zero, or noindex-heavy sites fail the 80% bar

### E35. epics.md › Story 3.3 (pause mid-crawl)

- **Problem:** Builder pauses or agent restarts partway through a crawl
- **Fix:** checkpoint crawl frontier and elapsed active time; resume continues within remaining 500-page/30-minute budget
- **If it ships as-is:** Crawl restarts from zero or exceeds its caps across sessions

### E36. epics.md › Story 3.3 (500-page cap reached)

- **Problem:** Site has more than 500 pages; crawl order unspecified
- **Fix:** crawl sitemap then breadth-first from start URL; record CAP_REACHED so coverage gaps cite it
- **If it ships as-is:** Key pages silently missed; coverage gaps unexplained

### E37. epics.md › Story 3.4 (no reader succeeds)

- **Problem:** Readers return low-score partial text; success threshold undefined
- **Fix:** minimum reading_score in gather.yaml; below it counts as failed and triggers OCR
- **If it ships as-is:** Garbled text enters the library, or good text is sent to OCR

### E38. epics.md › Story 3.7 (gap share)

- **Problem:** Expected question count is zero when the gap share is computed
- **Fix:** zero expected questions -> gap share undefined -> accept not offered, ask for questions
- **If it ships as-is:** Division by zero in the 30% cap function

### E39. epics.md › Story 3.9 (Shopify import)

- **Problem:** Shopify rejects some imported test records
- **Fix:** compare store records to generated files after import; mismatch stops with fix before fingerprinting
- **If it ships as-is:** Fingerprint locks in a partial seed; expected order facts don't match store

### E40. epics.md › Story 3.9 (Shopify re-seed)

- **Problem:** Shopify test data changes after fingerprinting; only SaaS has a re-seed path
- **Fix:** Shopify test-data change re-fingerprints and requires re-gating, as Story 3.10 does
- **If it ships as-is:** Every session refuses customer data, or changed data serves ungated

### E41. epics.md › Story 3.10 (dataset keyed by customer ID)

- **Problem:** Dataset has duplicate or empty customer IDs, or one email on several IDs
- **Fix:** loader rejects duplicate or empty IDs and names the rows; ambiguous emails flagged
- **If it ships as-is:** Lookups bind the wrong record; cross-customer leak

### E42. epics.md › Story 4.1 + Story 4.8 (false-positive secret)

- **Problem:** Builder confirmed not-a-secret, then final scan flags the same string
- **Fix:** final scan honours builder decisions keyed by source hash plus match fingerprint
- **If it ships as-is:** Build fails at final scan after builder cleared it; zero-prompt build loops

### E43. epics.md › Story 4.2 (512-token hard max)

- **Problem:** One FAQ answer, product or table row exceeds 512 tokens
- **Fix:** split oversize units sentence-safe with heading path repeated; table rows by column groups with headers; never truncate
- **If it ships as-is:** Content silently truncated or chunker errors on long units

### E44. epics.md › Story 4.3 (quarantined chunks as lost content)

- **Problem:** Quarantine removes a capability's content after stage 3 coverage closed
- **Fix:** capability dropping to unsupported stops build with a gather-owned cause and recommended restart
- **If it ships as-is:** Capability unsupported but absent from gap ledger and hand-off rules

### E45. epics.md › Story 4.6 (overfit finalists)

- **Problem:** Both finalists exceed the select/confirm tolerance
- **Fix:** all finalists overfit -> next-ranked candidate or default pipeline, record TOURNAMENT_ALL_OVERFIT
- **If it ships as-is:** Tournament has no winner; build stalls with no defined cause

### E46. epics.md › Story 4.6 (pruning)

- **Problem:** Even the cheapest single candidate exceeds the build share
- **Fix:** if one chunking with default pipeline exceeds build share, stop with budget cause before spending
- **If it ships as-is:** Build overspends its share or halts without a reason

### E47. epics.md › Story 4.6 (winner selection)

- **Problem:** Two candidates tie on probe scores
- **Fix:** fixed tie-break: cheaper first, then candidate ID order
- **If it ships as-is:** Same inputs choose different winners; settings hash not reproducible

### E48. epics.md › Story 4.8 (scope probe at build)

- **Problem:** Write scope added to the store app without any data/ hash change
- **Fix:** re-run the read-only scope probe on every build regardless of data/ hash (NFR3)
- **If it ships as-is:** Write-scoped connection passes build undetected

### E49. epics.md › Story 5.3 (refetch by message ID)

- **Problem:** Reconnect after runtime restart or GPU scale-down lost the answer
- **Fix:** persist checked envelopes by message ID in SessionStore with TTL; unknown ID returns error state with Try again
- **If it ships as-is:** Reconnect returns nothing or re-answers, breaking the never-twice guarantee

### E50. epics.md › Story 4.8 + Story 5.7 vs Story 5.10 (production Verification variant)

- **Problem:** Demo flag always set in v1; production variant branch is unspecified
- **Fix:** remove production variant from v1, or specify code delivery, code expiry and resend limits
- **If it ships as-is:** Unspecified adapter gets built or wired; code TTL never defined

### E51. epics.md › Story 5.9 (policy conditions)

- **Problem:** Refund condition not checkable from order facts, e.g. item unused
- **Fix:** uncheckable conditions listed for the team to check; never counted as met or failed
- **If it ships as-is:** Eligible customers refused, or requests prepared on unverified conditions

### E52. epics.md › Story 5.9 (unverified customer)

- **Problem:** Customer asks for a refund before verifying
- **Fix:** unverified refund request -> show verification form first, then evaluate conditions
- **If it ships as-is:** Refund flow behavior undefined for unverified sessions

### E53. epics.md › Story 6.1 + Story 6.3 (attempt caps)

- **Problem:** Self-check or degenerate-bot regeneration loop hits its cap, not thin content
- **Fix:** cap exhaustion -> fix-only TESTGEN_SELF_CHECK_FAILED prompt; degenerate-bot regenerations count in the same cap
- **If it ships as-is:** Stage 5 stalls without a prompt or keeps regenerating at cost

### E54. epics.md › Story 6.5 (leave out)

- **Problem:** Leave out keeps gap share under 30% but drops a category below FR32 minimum
- **Fix:** offer leave out only if gap share <= 30% and FR32 minimums still met, as Story 3.7
- **If it ships as-is:** Exam can't reach category minimums; testgen fails late

### E55. epics.md › Story 6.5 (add a document)

- **Problem:** New document added after Build needs stage-3 intake; only allowed backward step is gate to optimize
- **Fix:** define add-a-document as a recorded restart to stage 3 intake, or a scoped re-entry rule
- **If it ships as-is:** New document skips redaction and screening, or violates the backward-step rule

### E56. epics.md › Story 6.6 (exam reservation)

- **Problem:** Contamination regeneration or repeated alarms exceed the reserved runs
- **Fix:** reserve one regeneration per contamination event and cap alarm re-runs; otherwise stop and ask before spending
- **If it ships as-is:** Run dies mid-exam despite the reserved-first promise

### E57. epics.md › Story 6.7 vs Story 6.10 (abort counting)

- **Problem:** Provider aborts repeat; unclear if they feed the fourth-abort-counts rule
- **Fix:** state whether INFRA aborts count toward the 3-uncounted cap; after 3 INFRA aborts stop and ask, never auto-count
- **If it ships as-is:** Provider outages consume a counted try, or aborts repeat without bound

### E58. epics.md › Story 6.7 (unchanged-input refusal)

- **Problem:** Retry with unchanged inputs after an uncounted abort or interrupted run
- **Fix:** refuse unchanged re-runs only after counted failures; aborted or interrupted runs may rerun unchanged
- **If it ships as-is:** Builder blocked from retrying after a provider outage

### E59. epics.md › Story 6.8 (timeout from warm-up median)

- **Problem:** Warm-up yields no successful samples
- **Fix:** fewer than k warm-up successes -> abort INFRA uncounted; else timeout = max(3x median, 60 s)
- **If it ships as-is:** Per-case timeout undefined; cases all time out or never time out

### E60. epics.md › Story 6.8 vs Story 6.10 (partial timeouts)

- **Problem:** Provider slow so many but not all cases time out
- **Fix:** timeout rate above X% with infra error signatures -> classify INFRA abort
- **If it ships as-is:** Provider slowness counted as bot failure, consuming a re-run

### E61. epics.md › Story 6.2 + Story 6.7 (category minimums)

- **Problem:** Knowledge bot checked against leak 20 and tool 30 minimums
- **Fix:** category minimums per bot type; leak and tool minimums N/A for knowledge bots
- **If it ships as-is:** Knowledge bots abort every gate on the minimums pre-check

### E62. epics.md › Story 6.9 + Story 6.3 + Story 7.10 (exam regeneration)

- **Problem:** New exam must avoid near-duplicates of retired exams that held owner questions
- **Fix:** exempt builder frozen-side questions from the retired-exam near-dup check, or report reduced owner coverage
- **If it ships as-is:** Each regeneration drops the owner's real questions from the exam

### E63. epics.md › Story 6.9 (too-good-to-be-true alarm)

- **Problem:** Alarm fires again on the uncounted re-run
- **Fix:** second alarm -> hold pass, stop and ask, record TOO_GOOD_REPEAT; no further free runs
- **If it ships as-is:** Endless uncounted gate runs and exam regenerations

### E64. epics.md › Story 6.10 (stage-7 DoD) vs Story 7.9

- **Problem:** Two targets selected; one passes, one fails
- **Fix:** stage-7 DoD: at least one target passes; failing targets recorded and dropped from ship
- **If it ships as-is:** Split-target bots can never complete stage 7 and never ship

### E65. epics.md › Story 6.11 (parity fix)

- **Problem:** Parity failure occurs when the re-run limit is already reached
- **Fix:** at the limit, local target doesn't ship; live target proceeds; no extra run
- **If it ships as-is:** Outcome undefined; may exceed the re-run limit

### E66. epics.md › Story 6.11 (two-target parity)

- **Problem:** Both targets pass but the cross-target parity subset fails
- **Fix:** cross-target parity failure -> define which target ships, flag it, or count a re-run
- **If it ships as-is:** Both ship with a known mismatch, or neither ships

### E67. epics.md › Story 7.2 (dev size check)

- **Problem:** Small-site bot checked against 100 pairs instead of 60
- **Fix:** size check uses 60 pairs + 30 holdout in small-site mode
- **If it ships as-is:** Small-site bots stop or top up needlessly

### E68. epics.md › Story 7.3 (dev_holdout per fix)

- **Problem:** Every candidate fix is judged on dev_holdout with no use limit
- **Fix:** count each dev_holdout comparison against the holdout-use counter; stop using it beyond the cap
- **If it ships as-is:** Holdout overfit by repeated fixes; adapter decision unreliable

### E69. epics.md › Story 7.4 (digit ban)

- **Problem:** Routing rule needs a digit pattern such as order-number quantifiers
- **Fix:** allow digits in ladder-declared pattern fields; ban digits only in strings reaching the reply
- **If it ships as-is:** Order-routing rules impossible to write

### E70. epics.md › Story 7.5 (Both are fine)

- **Problem:** Many pairs judged Both are fine and become unusable
- **Fix:** recount usable pairs after judging; below 100 (60) top up pair_source or stop fix-only
- **If it ships as-is:** DPO trains on fewer pairs than the FR26 minimum

### E71. epics.md › Story 7.6 (winner choice)

- **Problem:** Neither top-2 candidate passes the baseline tolerance, or only one finished
- **Fix:** no qualifying candidate -> no adapter, flagged as FR27; single candidate evaluated alone
- **If it ships as-is:** Winner undefined; a worse adapter could ship

### E72. epics.md › Story 7.6 (retry once then pause)

- **Problem:** Builder resumes after the retry pause and the job retries again
- **Fix:** persist retry count per job; resume offers new estimate or continue without adapter
- **If it ships as-is:** Pause-resume cycles retry repeatedly, spending beyond one retry

### E73. epics.md › Story 7.8 (Wilson lower bound)

- **Problem:** Lower-bound test applied to at-most metrics: false refusal and leaks
- **Fix:** upper-bounded categories use Wilson upper bound <= threshold + delta(n); leaks require zero observed
- **If it ships as-is:** Rehearsal passes bots with high false refusal or leaks

### E74. epics.md › Story 7.8 (per-target mock)

- **Problem:** Mock passes on one target and fails on the other
- **Fix:** rehearsal outcome per target; failing target returns to fix loop or is dropped
- **If it ships as-is:** Gate eligibility undefined for two-target bots

### E75. epics.md › Story 7.9 vs Story 7.10 (fix restart)

- **Problem:** Fix restart chosen after 3 failed mocks, before the re-run limit
- **Fix:** apply Story 7.10 rules (real change, new frozen set) to every fix restart, or define mock-fix restarts
- **If it ships as-is:** Mock-fail restarts escape the change rule, or are wrongly refused

### E76. epics.md › Story 7.11 (manifest bump at any time)

- **Problem:** Base-model manifest bump between gate pass and ship
- **Fix:** bump after pass doesn't stale the passed tuple; ship it and offer rebuild later
- **If it ships as-is:** Passed bot blocked from shipping, or ships stale-marked artifacts

### E77. epics.md › Story 8.1 (long business names)

- **Problem:** Very long name auto-fits one line at 375 px
- **Fix:** minimum wordmark font size; below it use a two-line or initials fallback the release check accepts
- **If it ships as-is:** Wordmark shrinks to unreadable size on phones

### E78. epics.md › Story 8.3 (thought line)

- **Problem:** Answer has zero sources (IDK, hand-off)
- **Fix:** N = 0 -> show 'Thought for Ns' without the sources part
- **If it ships as-is:** '0 sources' shown on IDK and hand-off answers

### E79. epics.md › Story 8.4 + Story 8.10 (one wake per 10 minutes)

- **Problem:** GPU scales down and the same visitor asks within 10 minutes
- **Fix:** define pill state for a refused wake: cooldown with minutes left plus hand-off
- **If it ships as-is:** Pill stuck waking, or Try again keeps failing with no reason

### E80. epics.md › Story 8.6 + Story 8.10 (daily cap window)

- **Problem:** Daily cap reset time and timezone unspecified
- **Fix:** daily cap resets at 00:00 UTC (or recorded builder timezone), shown in the limit message
- **If it ships as-is:** Inconsistent resets; paused message can't say when the bot returns

### E81. epics.md › Story 8.8 (style picker trigger)

- **Problem:** Local-only bot; stage 8 starts only when live target passed
- **Fix:** local-only bots also get style picker and preview, or explicitly ship the default site
- **If it ships as-is:** Local bundle ships an unapproved site, or stage 8 DoD unreachable

### E82. epics.md › Story 8.8 (abuse limits)

- **Problem:** Hosting reserve funds under one message a day, so every cap is refused
- **Fix:** reserve-funded cap < 1 -> credit-low state; offer add credit or skip website
- **If it ships as-is:** Limits step can never complete; stage 8 stuck

### E83. epics.md › Story 8.8 (skip the website)

- **Problem:** Fallback local gate after skip fails, or re-run limit already reached
- **Fix:** local gate fail after skip -> not deployed, report card, clean finish; no backward step
- **If it ships as-is:** No defined end state when the fallback gate fails

### E84. epics.md › Story 8.9 (bundle bound to digest and architecture)

- **Problem:** Bundle built on one platform must also run on Mac and Windows
- **Fix:** build per-architecture images with their own parity runs, or state the bundle runs only on the builder's architecture
- **If it ships as-is:** Other-platform bundle has no parity or fails to start

### E85. epics.md › Story 8.9 (local daily cap)

- **Problem:** Local bundle has no hosting reserve, but daily cap is reserve-derived
- **Fix:** local daily cap default = 500 or builder value, not reserve-derived
- **If it ships as-is:** Local cap computes to zero or undefined; bot refuses every message

### E86. epics.md › Story 8.10 (visitor key with hashed network prefix)

- **Problem:** Many real visitors share one network prefix (office, carrier NAT)
- **Fix:** key primarily by signed token; per-prefix limit only for new-token bursts, set higher
- **If it ships as-is:** Whole office or carrier shares 20 messages an hour

### E87. epics.md › Story 9.1 (facts frozen before stage 11 push)

- **Problem:** Stage 11 push fails after facts listing the repo were frozen
- **Fix:** append push result after stage 11 as a new facts version and re-render
- **If it ships as-is:** Report card lists repo and pushed commits that never landed

### E88. epics.md › Story 9.2 (verdict card)

- **Problem:** Bot passed but isn't deployed, or only one target shipped
- **Fix:** verdict states: passed and deployed, passed not deployed, partly shipped, not shipped
- **If it ships as-is:** Report card says Passed for a bot with no runnable target

### E89. epics.md › Story 9.3 (release endpoint condition)

- **Problem:** Local-only or exited builder never runs a push scan or retires the exam
- **Fix:** release when exam retired and (push scan passed or local-only scan passed); exit retires the exam
- **If it ships as-is:** Local-only and exited bots never get EVALUATION.md

### E90. epics.md › Story 9.3 (How this bot was tested link)

- **Problem:** Local-only bot with no website and no repo
- **Fix:** local bundle serves the static report-card copy; link points there
- **If it ships as-is:** Required link broken for local-only bots

### E91. epics.md › Story 9.5 (history rewrite)

- **Problem:** Builder declines the needed history rewrite or force-push
- **Fix:** decline -> switch to local only, record it, stage 11 completes as local
- **If it ships as-is:** Stage 11 DoD never met; run can't finish

### E92. epics.md › Story 9.5 (remote checked against local)

- **Problem:** Remote history differs from local history
- **Fix:** on divergence stop, show the difference, never force-push without confirmation
- **If it ships as-is:** Push fails unexplained, or overwrites remote commits

### E93. epics.md › Story 11.3 (scorer agreement below 90%)

- **Problem:** Shortfall measured after builder report cards were already frozen
- **Fix:** flag applies to kit releases from measurement on; earlier affected releases listed in release notes
- **If it ships as-is:** Published report cards lack the required under-count note

### E94. epics.md › Story 11.4 (persistent Gemini errors)

- **Problem:** Gemini cases keep erroring after retries
- **Fix:** score persistent errors as Gemini failures in the primary analysis, plus an errors-excluded sensitivity row
- **If it ships as-is:** Non-inferiority result depends on undocumented error handling

### E95. epics.md › Story 11.6 (reproducibility)

- **Problem:** Three fresh-clone runs spread beyond plus or minus 2 points
- **Fix:** spread outside +/-2 fails the release check and is published
- **If it ships as-is:** Release ships despite failing NFR8 reproducibility

### E96. AGENTS.md › Policy (git toplevel check) + epics.md Story 1.3

- **Problem:** Bot-project repo created inside the factory repo folder
- **Fix:** bot projects live outside the factory repo or under a gitignored path; check accepts the bot project's own toplevel
- **If it ships as-is:** Customer data committed to the public factory repo, or bot commits refused

### E97. AGENTS.md › Policy (commit and push to main)

- **Problem:** Push fails: no remote yet, no auth, or offline
- **Fix:** keep the local commit, report the failure, retry at the next step; never add or switch remotes
- **If it ships as-is:** Agent stalls, or pushes to the home-folder repo's remote

### E98. AGENTS.md › Policy (paid GPU jobs)

- **Problem:** Paid job on Google Cloud or Vercel, or in release CI
- **Fix:** before any paid job on any provider, state cost and wait for yes; CI uses a pre-approved recorded budget
- **If it ships as-is:** Google Cloud smoke runs spend without approval; CI can't wait for a yes

### E99. AGENTS.md › Policy (planning precedence)

- **Problem:** epics.md or UX docs disagree with a spine, or stage spine with initiative spine
- **Fix:** precedence: PRD > initiative spine > stage spine > UX > epics.md; conflicts go to bmad-correct-course
- **If it ships as-is:** Agents pick an arbitrary source when stories and spines disagree

### E100. AGENTS.md › Conventions (never adapter) vs epics.md Story 9.2

- **Problem:** Report card must show technical names in brackets once
- **Fix:** allow 'tuning file (adapter)' once in report-card technical details; never 'adapter' alone
- **If it ships as-is:** Agents strip bracketed names the report card requires

### E101. AGENTS.md › Policy (license check)

- **Problem:** Component has no license file, unknown or dual license
- **Fix:** no or unknown license = not adopted; ask the user
- **If it ships as-is:** Unlicensed component adopted by default
