---
title: Sprint Change Proposal B — fix before building starts (review triage Group 1)
date: 2026-12-03
trigger: review triage 2026-12-03, Group 1 (A3, A10, A17, A27, A29, A35, A38, A39, E10, E12, E17, E97)
triage: _bmad-output/implementation-artifacts/review-2026-12-03/triage.md
mode: batch
scope: moderate
status: applied (approved by the user 2026-12-03)
---

# Sprint Change Proposal B — fix before building starts, 2026-12-03

## 1. Issue summary

The review triage of 2026-12-03 found 12 open findings to fix before Story 1.1. They cover Epic 1 foundations and rules in `AGENTS.md` that every story follows. Leaving them until later means reworking the runner, the redactor or the repo setup.

Nothing is built yet, so these are text changes only.

User decisions this run:

- **Redactor method (A27): patterns plus a small NER model.** Chosen by the user on 2026-12-03.
- **Push model (A35): straight to `main`, with no pull requests.** Chosen by the user at project-context setup on 2026-12-03, and applied here.

## 2. Impact analysis

**Epics.**

- Stories 1.1, 1.2, 1.3, 1.6, 1.9 and 1.11 change. Stories 2.11, 4.7, 6.2 and 10.2 change in one line each.
- One requirements-inventory line changes.
- No story is added or removed, so `sprint-status.yaml` is unchanged.

**PRD.** No change. Every fix fits the existing FR-3, FR-6, FR-61 and FR-65.

**Architecture.** The initiative spine changes in six places:

- AD-2: runner-owned shared files.
- AD-4: the proceed rule.
- AD-5: where tunable numbers live.
- AD-13: the redactor method.
- The Stack table: the Transformers pin, plus a new Presidio and spaCy row.

The front-door spine changes in one place: what doctor phase 1 checks.

**UX.** No change.

**AGENTS.md.** Five lines change: the commit line, the `contract/` imports line, the provisional rule, the TODO for the two Python environments (the train env and the serve env), and a push-failure rule.

## 3. Recommended approach

**Direct adjustment.** All fixes are edits to the wording of existing rules and acceptance criteria.

- Effort: low. Risk: low.
- Timeline: none. It's done before Story 1.1.

**Decided in this proposal (open to override):**

1. **Runner-owned shared files (A3).** Files several stages write become runner-owned, and stages add to them only through runner calls. There are four: `spec/gaps.json`, `spec/question_clusters.json`, `gate_commitment.json` (newly placed at the project root) and the per-stage sections of `facts.json`.
2. **Doctor phase 1 doesn't fail on hardware (E10).** Hardware and Docker results are shown, but they only decide whether the local target can be picked, as the front-door spine and FR-6 already say. Phase 1 fails only on git, provider sign-in and vault setup.
3. **One stage-1 commit (A10).** Story 1.6 no longer makes a commit of its own. The runner creates the project repo only after doctor has checked git.
4. **Every tunable number lives in a ladder file or `contract/constants.yaml` (A17).** This covers numbers in `contract/`, the runtime and stage configs. Never inline in code, and the same provisional rule and release check apply.
5. **Spikes with no owner (A29) get one.** `gh` sign-out goes to Story 2.11, the second Modal workspace's credit to Story 1.9, and InjecAgent waits for its license record. Every spike writes `spikes/<name>/RESULT.md`.
6. **Forgotten viewer passphrase (E12).** The builder resets it in their own terminal. The reset is logged and shown on the report card.
7. **Transformers pin (A39).** Story 1.1 pins the exact 5.22 patch release that vLLM 0.34.0 resolves to, and records it in the Stack table and `AGENTS.md`.

## 4. Detailed change proposals

### 4.1 Architecture — initiative spine (`architecture/architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md`)

**S1 — AD-2, runner-owned shared files** (A3). Add this bullet after "If an upstream hash changes, every downstream stage is marked stale and must re-run.":
```
  - **Runner-owned shared files** are the one exception: the gap ledger `spec/gaps.json` (gather and testgen add entries), `spec/question_clusters.json` (written at interview close), `gate_commitment.json` at the project root (content and probe hashes), and the per-stage sections of `ship/report/facts.json`. A stage changes them only through runner calls that add its own entry or section; a reader records the hash of the entries or section it read, so an unrelated addition marks nothing stale.
```

**S2 — AD-4, proceed** (E17)

OLD: `- **Proceed:** only for quality causes the stage's ladder file marks proceedable, never for safety, integrity, conflict or minimum-size causes.`
NEW: `- **Proceed:** only when every top cause is a quality cause the stage's ladder file marks proceedable, never for safety, integrity, conflict or minimum-size causes; if any top cause isn't proceedable, proceed isn't offered.`

**S3 — AD-5, tunable numbers** (A17). Add this sentence after "...and they are frozen for each kit release.":
```
 Every other tunable number (a `contract/` tolerance or range, a runtime threshold or cap, a stage-config value such as those in `gather.yaml`, a redactor target) lives in a ladder file or in `contract/constants.yaml`, never inline in code. A value with no lab evidence record is marked `provisional: true` with a one-line reason.
```

**S4 — AD-13, redactor method** (A27). Add this sentence after "...runs before any write of transcripts or logs.":
```
 It finds structured items (emails, phone numbers, card numbers, secrets) with patterns and checksums, and personal names and street addresses with Microsoft Presidio and a pinned spaCy English model (both MIT), on CPU. Its catch rate is measured on a fixture set in CI (decided 2026-12-03).
```

**S5 — Stack table** (A39, A27)

OLD: `| Transformers (serve env, as vLLM 0.34 requires) | 5.22.x |`
NEW: `| Transformers (serve env, as vLLM 0.34 requires) | 5.22.x; Story 1.1 pins the exact patch release vLLM 0.34.0 resolves to and records it here |`

Add a row after `| sqlite-vec | 0.1.9 |`:
```
| Presidio analyzer and a spaCy English model (redactor, both envs) | pinned at Story 1.2 |
```

### 4.2 Architecture — front-door spine (`architecture/stage-front-door-2026-12-03/ARCHITECTURE-SPINE.md`)

**S6 — FD phase 1, machine facts** (E10)

OLD: `    - the machine facts`
NEW: `    - the machine facts, shown pass or fail but never failing phase 1: they only decide whether the local target can be picked (phase 2, FR-6)`

### 4.3 Stories (`epics.md`)

**E1 — Story 1.1, CI AC** (A35)

OLD: `**Then** unit tests, the dependency lint and schema validation run, and a failure blocks the merge (FR65)`
NEW: `**Then** unit tests, the dependency lint, schema validation and the license-record check run on every push to `main` (work goes straight to `main`, no pull requests), and a red run is fixed before the next push (FR65)`

**E2 — Story 1.1, env AC: add an And** (A38, A39)
```
**And** `contract/` is installed identically in both envs with a short dependency list (schema validation, the tokenizer, chat-template rendering and the redactor's Presidio and spaCy), never torch, vLLM, TRL or a provider SDK; the serve env holds `contract/`, the kit, the runtime, the vault app and lab evaluation, and the train env holds `contract/` and lab training; the exact serve-env Transformers patch release is recorded in the Stack table and `AGENTS.md`
```

**E3 — Story 1.2, new AC after the redactor AC** (A27)
```
**Given** the redactor's method
**When** it is built
**Then** structured items (emails, phone numbers, card numbers, secrets) are found by patterns, with checksums where they exist, and personal names and street addresses by Microsoft Presidio with a pinned spaCy English model (both MIT, license records in `docs/licenses/`), on CPU
**And** its catch rate (recall) and false-alarm rate are measured in CI on a fixture set of planted personal data, with targets in `contract/constants.yaml` marked `provisional: true` until Story 10.7
```

**E4 — Story 1.3, first AC** (A10)

OLD: `**Given** a new bot project\n**When** the runner initialises it`
NEW: `**Given** a new bot project, after `doctor` has confirmed git and an identity (Story 1.6)\n**When** the runner initialises it`

**E5 — Story 1.3, write-outside AC: add an And** (A3)
```
**And** the runner-owned shared files are the only exception: `spec/gaps.json`, `spec/question_clusters.json`, `gate_commitment.json` and the per-stage sections of `ship/report/facts.json` change only through runner calls that add the calling stage's own entry or section, and a reader records the hash of what it read, so an unrelated addition marks nothing stale (AD-2)
```

**E6 — Story 1.6, hardware AC** (E10)

OLD: `**Then** memory, disk and Docker are each shown pass or fail against about 16 GB RAM and 10 GB disk (FR3)`
NEW: `**Then** memory, disk and Docker are each shown pass or fail against about 16 GB RAM and 10 GB disk (FR3); a fail never fails phase 1, and only means the local target can't be picked (FR6)`

**E7 — Story 1.6, stage-1 commit AC** (A10)

OLD:
```
**Given** the stage-1 definition of done
**When** phase 1 passes
**Then** the first project commit is made (Story 1.3)
```
NEW:
```
**Given** phase 1
**When** git, the provider sign-in and the vault setup have passed
**Then** phase 1 passes and feeds the stage-1 definition of done (Story 1.9), which makes the one stage-1 commit; phase 1 makes no commit of its own
```

**E8 — Story 1.9, two new ACs before the stage-1 definition of done** (A29, E12)
```
**Given** a spike on the maintainer's account
**When** a second Modal workspace is created on a Starter plan
**Then** its usage page shows whether it gets its own monthly credit; the result goes in `spikes/modal-second-workspace/RESULT.md` and decides whether vault spend keeps counting against the model-work cap (Story 6.6)

**Given** a builder who forgets the viewer passphrase
**When** they ask to reset it
**Then** they run `factory vault passphrase-reset` in their own terminal while signed in to the vault workspace, then sign out again; the reset is written to the vault's access log and shown on the report card, and the agent never sees the old or new passphrase
```

**E9 — Story 1.11, stop-and-ask** (E17)

OLD: `offers **proceed** only for proceedable quality causes (once per stage per restart, flagged) or **fix** (a runner-recorded restart), plus pause or exit`
NEW: `offers **fix** (a runner-recorded restart), pause or exit, plus **proceed** only when every top cause is a proceedable quality cause (once per stage per restart, flagged)`

**E10 — Story 1.11, new AC after the provisional-values AC** (A17)
```
**Given** any other tunable number (a `contract/` tolerance or range, a runtime threshold or cap, a stage-config value such as those in `gather.yaml`, a redactor target)
**When** a story needs it
**Then** it lives in a ladder file or in `contract/constants.yaml`, never inline in code, under the same `provisional: true` rule and the same release check (AD-5)
```

**E11 — Story 2.11, new AC at the start** (A29)
```
**Given** a spike on a throwaway repo
**When** `gh` adds a deploy key and then signs out
**Then** the key still works for a dry push, or the sign-out step is changed through `bmad-correct-course` before this story closes; the result is in `spikes/gh-signout-deploy-key/RESULT.md`
```

**E12 — Story 4.7, proceed** (E17)

OLD: `with **proceed** only for proceedable quality causes (flagged`
NEW: `with **proceed** only when every top cause is a proceedable quality cause (flagged`

**E13 — Story 6.2, InjecAgent** (A29)

OLD: `MIT-licensed injection suites (AgentDojo; InjecAgent after its license check)`
NEW: `MIT-licensed injection suites (AgentDojo; InjecAgent only once its record in `docs/licenses/` shows a compatible license, otherwise AgentDojo alone)`

**E14 — Story 10.2, release check scope** (A17)

OLD: `**Given** a ladder entry or default in `kit/ladders/` with no linked evidence record`
NEW: `**Given** a ladder entry or default in `kit/ladders/` or `contract/constants.yaml` with no linked evidence record`

**E15 — Requirements inventory, open spikes line** (A29). Append after "InjecAgent license.":
```
 Each spike is an acceptance criterion of the first story that depends on it, and writes `spikes/<name>/RESULT.md`.
```

### 4.4 `AGENTS.md` (inside the `bmad:context` block)

**G1 — Commit line** (A35, E97). Append:
```
 CI must stay green on `main`: if a push turns it red, fix that before anything else. If a push fails (no remote yet, no sign-in, offline), keep the local commit, tell the user, and push again after the next step; never add, change or switch a remote on your own.
```

**G2 — `contract/` imports** (A38)

OLD: `- `contract/` imports nothing; `runtime/` imports only `contract/`; `kit/` never imports `lab/` — the lab hands the kit data files.`
NEW: `- `contract/` imports no other unit, and its third-party libraries are only the short list Story 1.1 records (schema validation, tokenizer, chat-template rendering, the redactor's Presidio and spaCy); `runtime/` imports only `contract/`; `kit/` never imports `lab/` — the lab hands the kit data files.`

**G3 — Provisional rule** (A17)

OLD: `- A number in `kit/ladders/*.yaml` without a lab evidence record is written `provisional: true` with a one-line reason; never add an unmarked value.`
NEW: `- Every tunable number lives in `kit/ladders/*.yaml` or `contract/constants.yaml`, never inline in code; one without a lab evidence record is written `provisional: true` with a one-line reason. Never add an unmarked value.`

**G4 — Env TODO** (A39)

OLD: `a serve env (runtime, llama.cpp, vLLM with Transformers 5.22.x). Record their exact `uv run` invocations here once they exist;`
NEW: `a serve env (contract, kit, runtime, vault app, lab evaluation, llama.cpp, vLLM with the exact Transformers 5.22 patch release Story 1.1 pins). Record that version and their exact `uv run` invocations here once they exist;`

## 5. Implementation handoff

- **Scope: Moderate.** Planning text changes across two spines, `epics.md` and `AGENTS.md`. No backlog change.
- **Who:** the Developer agent applies every edit above exactly as written, after the user approves.
- **Success criteria:**
  - Every OLD string is found once and replaced.
  - Every insertion lands at its anchor.
  - Each of these phrases is gone, unless kept inside the new wording: "a failure blocks the merge", "the first project commit is made", "`contract/` imports nothing", "only for proceedable quality causes".
  - The triage file marks the 12 findings as fixed.
