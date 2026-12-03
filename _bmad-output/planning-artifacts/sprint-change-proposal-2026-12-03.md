---
title: Sprint Change Proposal — review fixes (19 cross-lens findings)
date: 2026-12-03
trigger: bmad-review of epics.md and AGENTS.md, 2026-12-03
review: _bmad-output/implementation-artifacts/review-2026-12-03/review.md (findings.json)
mode: batch
scope: moderate
status: applied (approved by the user 2026-12-03)
---

# Sprint Change Proposal — review fixes, 2026-12-03

## 1. Issue summary

A two-lens review (Adversarial, Edge-Case Hunter) of `epics.md` and `AGENTS.md` on 2026-12-03 raised 142 findings. This proposal fixes the **19 found by both lenses**, plus two narrowed ones:

- **A1/E18**, narrowed. The user decided on 2026-12-03 that the factory is used only once all 11 epics are built, so no builder release is needed before Epic 10. The maintainer's own tests still need a vault in Epics 1–9.
- **A2**, narrowed. Epic 6's tests use a stand-in optimize record. No production code gets a bypass.
- **E93** is moot, because no builder report cards exist before Epic 11.

Issue type: misunderstanding of the original requirements. These are contradictions and gaps between stories, and in two places inside the PRD itself, found before any code exists. Nothing has been built (all 103 stories are in backlog), so nothing needs rolling back.

Evidence: each change below cites its findings (A = Adversarial, E = Edge-Case Hunter). The full findings are in the review report.

## 2. Impact analysis

**Epic impact.** No epic is added, removed or reordered. Acceptance criteria change in Epic 1 (1.1, 1.9, 1.10), Epic 2 (2.7, 2.10), Epic 3 (3.3), Epic 4 (4.8), Epic 6 (6.2, 6.5, 6.6, 6.9, 6.10), Epic 8 (8.8) and Epic 9 (9.1, 9.3), plus two inventory lines. No story is added or removed, so `sprint-status.yaml` doesn't change.

**PRD.** There are two contradictions inside the PRD itself:

- The FR-61 stage-7 definition of done ("every threshold met on every selected target") contradicts FR-36 ("ships only to the targets that pass").
- FR-61's "only backward step" rule contradicts FR-16 and FR-17, which offer "add data" after the build.

The MVP scope is unchanged.

**Architecture.** Five passages change:

- Initiative spine: AD-1 (backward steps) and AD-7 (alarm).
- Test-generation and gate spine: TG-4 (answerability) and TG-11 (reservation).
- Ship spine: SH-5 (facts order) and SH-6 (when and where the evaluation is published).

No component, technology or schema changes. One vault command is added, `factory vault upgrade`.

**UX.** No change. The bracketed-technical-name rule already exists (EXPERIENCE.md line 313).

**Other.** `AGENTS.md` Policy and Conventions: six lines change, and one path description is corrected.

## 3. Recommended approach

**Direct adjustment** (Option 1). All fixes are edits to the wording of existing acceptance criteria, requirements and rules.

- Rollback (Option 2) doesn't apply, because nothing is built.
- An MVP review (Option 3) isn't needed, because scope is unchanged.
- Effort: low (text edits only). Risk: low.
- Timeline: none. It's done before Story 1.1 starts.

**Decisions made in this proposal (open to override):**

1. **Local-only bots get the website step too.** They get the style picker and preview, because the local bundle ships the same static site (FR-39 applies). They get local limit defaults (20 per visitor per hour, 500 per day), not tied to the hosting reserve. "Skip the website" appears only when a live target exists.
2. **The alarm fires a second time.** If the "too good to be true" alarm fires again on its free re-run, that run counts as failed (an integrity failure), and no further free run is given.
3. **"Add a document" at the answerability check is a recorded restart to stage 3.** This follows the existing AD-1 rule: if a stage's cause belongs to an earlier stage, the run restarts there. No exam exists yet, so it needs no new frozen set and isn't counted as an FR-69 restart.
4. **`EVALUATION.md` is released once the exam is retired, not after the push scan.** The push happens after it in stage 11, so the old condition was circular. The existing scans still guard every commit and push.
5. **License records live in `docs/licenses/`, from Story 1.1.** CI fails when a locked dependency has no record.

## 4. Detailed change proposals

### 4.1 PRD (`prds/prd-dark-factory-chatbot-2026-11-29/prd.md`)

**P1 — FR-61 table, stage 7** (A4, E64)

OLD:
```
| 7. Release gate | §4.6 | Every threshold met on every selected target, or the bot returns to stage 6 within the re-run limit (FR-29, FR-31, FR-35) |
```
NEW:
```
| 7. Release gate | §4.6 | At least one selected target meets every applicable threshold (and parity, for the local target), with failing targets dropped and recorded (FR-36); or the bot returns to stage 6 within the re-run limit; or, at the limit, it is marked "not shipped" and goes on to the report card (FR-29, FR-31, FR-35) |
```
Rationale: FR-36 ships the passing target of a split pair. The old row made that impossible.

**P2 — FR-61 consequences, backward step** (A20, E55)

OLD:
```
- The only backward step inside a run is release gate → optimization (FR-29). A restart after the re-run limit goes back to stage 3, or to stage 2 for a scope change (FR-69).
```
NEW:
```
- The only backward step inside a run is release gate → optimization (FR-29). A restart after the re-run limit goes back to stage 3, or to stage 2 for a scope change (FR-69). A document added at the after-build question check (FR-16, FR-17), before any exam exists, is a recorded restart to stage 3: the new document goes through data gathering, and stages 3–5 run again. It needs no new frozen set and isn't counted as an FR-69 restart.
```
Rationale: FR-17 offers "add data" after the build, but no allowed path existed for it.

### 4.2 Architecture

**S1 — Initiative spine AD-1, backward steps** (A20, E55). Add this sentence after "...back to gather for a data change, or to interview for a scope change.":
```
A document added at the answerability check (TG-4) is such a restart to gather; no exam exists yet, so it needs no new frozen set and isn't counted as an FR-69 restart.
```

**S2 — Initiative spine AD-7, alarm** (A19, E63). Add this sentence after "...The event is shown on the report card.":
```
If the alarm fires again on that free run, the run counts as failed (an integrity failure) and no further free run is given.
```

**S3 — Test-generation and gate spine TG-4** (A20, E55)

OLD: `Each one can be **added to** (a new document, then Build re-runs) or **left out**.`
NEW: `Each one can be **added to** (a recorded restart to gather with the new document, AD-1; Build and this check then run again) or **left out**.`

**S4 — Test-generation and gate spine TG-11, reservation** (A24, E83)

OLD: `..., up to 4 gate runs per target, one alarm re-run, and parity, before stage 5 starts.`
NEW: `..., up to 4 gate runs per target, one alarm re-run, and parity, plus, for a live-only bot whose machine passed the hardware check, one local gate run with parity for the skip-the-website path (FR-40), before stage 5 starts.`

**S5 — Ship spine SH-5, order** (A6, E87)

OLD: `- **Order:** deploy → scan → append the final facts (deploy records, repo name, any rewrite) → freeze `facts.json` → render the report card and README once.`
NEW: `- **Order:** deploy → scan → append the final facts (deploy records) → freeze `facts.json` → render the report card and README → publish the static copy (SH-6). With a push choice, stage 11 then appends the repo facts (repo name, any rewrite) as a new facts version and re-renders both before the push; footers are re-matched.`

**S6 — Ship spine SH-6, "When"** (A7, E89)

OLD: `- **When:** cases are published only after the push scan, and only for an exam that has been retired.`
NEW: `- **When:** cases are released only for an exam that has been retired: after the final gate run, or when the bot ends "not shipped" or the builder exits. `EVALUATION.md` is committed only after the staged-file scan and pushed only after the push scan (FR-43).`

The rest of the sentence ("The cases and their results come from ...") stays.

**S7 — Ship spine SH-6, "Where the evaluation lives"** (A7, E90)

OLD: `For a private repo, the ship stage publishes a static copy of the report card and evaluation with the website, so "How this bot was tested" always works.`
NEW: `For a private repo or no repo, stage 10 publishes a static copy of the report card and evaluation: uploaded to the live site as static files (no runtime redeploy), and written to the local bundle's `report/` folder, which the bundle's site serves from outside the parity-bound image. "How this bot was tested" then works on every shipped target.`

### 4.3 Stories (`epics.md`)

**E1 — Story 1.1, new AC after the env AC** (A30, E101)
```
**Given** any third-party model, dataset or library
**When** it is adopted
**Then** a license record in `docs/licenses/` gives its name, version, license, terms and whether it is Apache-2.0-compatible; a missing, unknown or incompatible license means it isn't adopted until the maintainer decides
**And** CI fails if a dependency in either lockfile has no record; Story 10.1 uses the same records
```

**E2 — Story 1.9, new AC after the `factory vault install` AC** (A1, E18, narrowed)
```
**Given** the factory's own test suite during development
**When** it needs a vault
**Then** it deploys the vault from the working tree into a throwaway test workspace marked `test`; a kit installed from a release never accepts a `test` vault, so builders always get the published, hash-verified one
```

**E3 — Story 1.10, kit-upgrade AC: add an And** (A31, E11)
```
**And** if the vault-code hash no longer matches the new kit release, the builder runs `factory vault upgrade` in their own terminal, which redeploys the new vault code and keeps the encrypted sets, counters and access log; the run doesn't continue until `status` matches
```

**E4 — Story 2.7, third AC: add an And** (A33, E26)
```
**And** switching to "push each stage" after stage 2 runs the Story 2.11 repo setup at the next stage end and pushes the existing history after a full-history scan; switching to "Local commits only" revokes the deploy key at once
```

**E5 — Story 2.10, few-clusters line** (A22, E24)

OLD: `**And** with fewer than 3 clusters, the runner still marks at least one frozen and records a "few clusters" note for the report card (edge case)`
NEW: `**And** with fewer than 3 clusters, the runner still marks at least one frozen and records a "few clusters" note for the report card (edge case); if no probe-side builder cluster is left, build probes, practice sets and chips (Stories 4.4, 6.4, 8.5) draw from scope-generated questions and the per-page-type templates instead, and the note says so`

**E6 — Story 3.3, robots.txt line** (A11, E33)

OLD: `**And** a robots.txt that errors or can't be fetched is treated as "disallow" with reason `robots`, and a crawl-delay is honoured within the 30-minute active-time cap`
NEW: `**And** a robots.txt answering 4xx (such as 404) means the site sets no rules and the crawl proceeds; a 5xx, a timeout or a network error is treated as "disallow" with reason `robots` (RFC 9309), with test fixtures for 404, 500 and a timeout; a crawl-delay is honoured within the 30-minute active-time cap`

**E7 — Story 4.8, customer-data safety AC** (A14, E50)

OLD: `(the production variant unless the demo flag is set; the runtime implements them in Epic 5)`
NEW: `(the demo variant, the only one in v1, since real email one-time codes are out of v1; the runtime implements them in Epic 5)`

**E7b — Requirements inventory, FR49 line.** Append:
```
 In v1 the code is fixed and shown (demo variant only, FR50).
```

**E8 — Story 6.2, minimums AC** (A21, E61)

OLD: `(per bot 50 grounded, 50 IDK, 30 injection, 20 leak, 30 tool call)`
NEW: `(per bot 50 grounded, 50 IDK and 30 injection, plus 20 leak and 30 tool call for customer-data bots only)`

Add after that AC's Then:
```
**And** the one `contract/` minimum check, also used by Stories 3.7, 6.5 and 6.7, takes the bot type, so a knowledge bot is never held to the leak or tool-call minimums
```

**E9 — Story 6.5, probe-side AC** (A20, E55)

OLD: `**Then** they are listed in full; each can be **added to** (new document, Build re-runs) or **left out**`
NEW: `**Then** they are listed in full; each can be **added to** (a recorded restart to stage 3 with the new document, AD-1: it goes through intake, and stages 3–5 run again; no exam exists yet, so no new frozen set is needed and it isn't counted as an FR69 restart) or **left out**`

**E10 — Story 6.6, reservation AC** (A24, E83)

OLD: `up to 4 gate runs per target, one alarm re-run and parity (TG-11)`
NEW: `up to 4 gate runs per target, one alarm re-run and parity, plus, for a live-only bot whose machine passed the hardware check, one local gate run with parity for the skip-the-website path (TG-11, FR40)`

**E11 — Story 6.9, alarm AC: add an And** (A19, E63)
```
**And** if the alarm fires again on that uncounted run, the run counts as failed (an integrity failure), no further free run is given, and both alarms are recorded for the report card
```

**E12 — Story 6.10, fail AC** (A2, narrowed)

OLD: `**When** no optimize stage exists yet or the re-run limit is reached`
NEW: `**When** the re-run limit is reached`

Add a new AC:
```
**Given** stage-7 tests written before Epic 7 exists
**When** they need a finished stage 6
**Then** they use a stand-in completed optimize record kept in the test suite; the stage registry has no bypass, and once Story 7.2 lands, `test` refuses any bot without a real record
```

**E13 — Story 6.10, stage-7 definition of done** (A4, E64)

OLD:
```
**When** every threshold is met on every selected target
**Then** stage 7 is committed
```
NEW:
```
**When** at least one selected target meets every applicable threshold (and parity, for the local target), with failing targets dropped and recorded (FR36), or the bot is marked "not shipped" at the re-run limit
**Then** stage 7 is committed; a "not shipped" bot gets no website (stage 8 records it as skipped) and no deploy (Story 8.11), then its report card
```

**E14 — Story 8.8, opening AC and limits** (A23, E81)

OLD: `**Given** stage 8 starts for a bot whose live target passed`
NEW: `**Given** stage 8 starts for a bot with at least one passing target (live, local or both; the local bundle ships the same static site)`

Add to the limits AC:
```
**And** for a local-only bot the defaults are 20 messages per visitor per hour and a daily cap of 500, not tied to the hosting reserve, which it doesn't use; zero or negative values are refused
```

Add to the preview AC:
```
**And** **Skip the website** is shown only when a live target exists
```

**E15 — Story 8.8, skip AC** (A24, E83)

OLD: `if the local bundle wasn't a target it is gated in the vault with a parity check before shipping, without any backward step;`
NEW: `if the local bundle wasn't a target and the `doctor` hardware check passed, it is gated in the vault with a parity check before shipping, without any backward step; this is the local target's first gate run, paid from the Story 6.6 reservation and not a re-run; if it fails, the local target doesn't ship, the bot is marked "not deployed" and the run goes on to the report card and clean finish;`

**E16 — Story 9.1, order** (A6, E87)

OLD: `**Then** it only aggregates, in order: deploy → scan → append final facts (deploy records, repo name, any rewrite) → freeze `facts.json` (SH-5, AD-20)`
NEW: `**Then** it only aggregates, in order: deploy → scan → append final facts (deploy records) → freeze `facts.json` → render (SH-5, AD-20)`

Add a new AC:
```
**Given** stage 11 with a push choice
**When** the repo is created
**Then** the repo name (and any later rewrite) is appended as a new facts version, the report card, README and static copies are re-rendered before the push, and footers are re-matched; a local-only bot keeps the stage-10 version
```

**E17 — Story 9.3, release AC** (A7, E89)

OLD: `**Given** the exam is retired after the final gate run and the push scan has passed`
NEW: `**Given** the exam is retired (after the final gate run, or when the bot ends "not shipped" or the builder exits)`

Add after that AC's Then:
```
**And** `EVALUATION.md` is committed only after the staged-file scan, and pushed only after the push scan (FR43)
```

**E18 — Story 9.3, static-copy AC** (A7, E90)

OLD:
```
**Given** a private repo
**When** ship publishes
**Then** a static copy of the report card and evaluation is published with the website, so "How this bot was tested" always works; a public repo serves it directly
```
NEW:
```
**Given** a private repo or no repo
**When** stage 10 renders the report
**Then** a static copy of the report card and evaluation is uploaded to the live site as static files (no runtime redeploy) and written to the local bundle's `report/` folder, which the bundle's site serves from outside the parity-bound image, so "How this bot was tested" works on every shipped target; a public repo serves it directly
```

**E19 — Requirements inventory, FR61 line.** Append:
```
 A document added at the after-build question check is a recorded restart to stage 3.
```

### 4.4 Project context (`AGENTS.md`, inside the `bmad:context` block)

These are settled ledger entries, so the next `bmad-project-context` refresh keeps them.

**G1 — Policy, git line** (A41, E96). Append:
```
 The check covers commits to this repo. Bot projects the runner makes (in tests or trial runs) are separate repos that live outside this folder, tests in a temp folder; never commit one here.
```

**G2 — Policy, paid jobs** (A36, E98)

OLD: `- Before any paid GPU job on Modal (spikes, DPO, gate runs), state the estimated cost and wait for the user's yes.`
NEW: `- Before any paid job on any provider (Modal or Google Cloud GPU jobs, Vercel paid features, judge or teacher API calls), state the estimated cost and wait for the user's yes. A CI job that spends money runs only under a budget the user approved and recorded in advance.`

**G3 — Policy, precedence** (A37, E99)

OLD: `where they disagree, the PRD wins, then the architecture spines.`
NEW: `where they disagree, the PRD wins, then the initiative spine, then the stage spines, then the UX documents, then `epics.md`. A spike result that changes a design goes through `bmad-correct-course` before its story closes.`

**G4 — Policy, licenses** (A30, E101)

OLD: `- Adopt a third-party model, dataset or library only after its license is recorded as Apache-2.0-compatible; restricted ones are optional add-ons the user installs.`
NEW: `- Adopt a third-party model, dataset or library only after its license is recorded in `docs/licenses/` as Apache-2.0-compatible (Story 1.1); no license, an unknown one, or a dual license with no compatible option means not adopted until the user decides. Restricted ones are optional add-ons the user installs.`

**G5 — Conventions, builder words** (A40, E100). Append:
```
 This covers rendered text only: code identifiers, schema fields and cause codes keep their technical names, and the report card may show a technical name once in brackets, such as "mock exam (rehearsal)" (EXPERIENCE.md).
```

**G6 — Where things are, stage spines** (path correction, found while preparing this proposal)

OLD: `Read its stage spine in the same folder:`
NEW: `Read its stage spine, a sibling folder under `architecture/`:`

## 5. Implementation handoff

- **Scope: Moderate.** Planning text changes across the PRD, two spines, `epics.md` and `AGENTS.md`. No backlog reorganization: there are no new or removed stories, and `sprint-status.yaml` is unchanged.
- **Who:** the Developer agent applies every edit above exactly as written, after the user approves.
- **Success criteria:**
  - Every OLD string is found once and replaced.
  - Each spine and the PRD records the change in its change log, if it has one.
  - A final grep finds none of these old phrases: "every threshold is met on every selected target", "push scan has passed", "production variant", "no optimize stage exists yet".
  - The other 123 review findings stay listed in the review report for a later pass.
