---
title: Sprint Change Proposal C — FastAPI 0.136.3 in the serve env
date: 2026-12-03
trigger: Story 1.1, trial resolution of the serve environment
mode: batch
scope: minor
status: applied (FastAPI 0.136.3 approved by the user 2026-12-03)
---

# Sprint Change Proposal C — FastAPI 0.136.3, 2026-12-03

## 1. Issue summary

The initiative spine's Stack table pins FastAPI 0.165.0 and vLLM 0.34.0. Both belong to the serve
env, and they can't be installed together: vLLM 0.34.0 requires `fastapi[standard]>=0.133.0,<0.137.0`.

- **Found:** while resolving the serve lockfile for Story 1.1.
- **Type:** technical limitation found during implementation.
- **Evidence:** vLLM 0.34.0's package metadata. The multi-LoRA spike's install log
  (`spikes/multi-lora-qwen35/run.log`) also shows pip choosing FastAPI 0.136.3 for it.

## 2. Impact analysis

- **Epics:** Epic 1 can be completed as planned. One requirements-inventory line and one Story 1.1
  acceptance criterion change their version number. No story is added, removed or reordered, so
  `sprint-status.yaml` is unchanged.
- **PRD:** no change. No requirement names a FastAPI version, and the MVP is unaffected.
- **Architecture:** the Stack table of the initiative spine changes in one row. No decision (AD)
  changes. The runtime server still uses FastAPI.
- **UX:** no change.
- **Other:** `envs/serve/pyproject.toml` and its lockfile pin 0.136.3. The compiled
  `epic-1-context.md` repeats the pin and is updated to match. Review files that mention 0.165.0 are
  history and stay as they are.

## 3. Recommended approach

**Direct adjustment:** pin FastAPI 0.136.3. Effort low, risk low, no timeline change.

Alternatives not taken:

- A newer vLLM that allows FastAPI 0.165.0 would give up the version the spike proved.
- Moving vLLM into a third environment would add a lockfile and break the two-environment rule (AD-18).
- Overriding vLLM's requirement would run it against a FastAPI its authors exclude.

Revisit the pin when vLLM is next upgraded.

## 4. Detailed change proposals

### 4.1 Architecture — initiative spine, Stack table

OLD: `| FastAPI | 0.165.0 |`
NEW: `| FastAPI | 0.136.3 |`

### 4.2 Epics — `epics.md`, requirements inventory (environments line)

OLD: `Typer 0.29.3, FastAPI 0.165.0, sentence-transformers 6.3.0`
NEW: `Typer 0.29.3, FastAPI 0.136.3, sentence-transformers 6.3.0`

### 4.3 Epics — Story 1.1, environments acceptance criterion

OLD: `(Python 3.12, Typer 0.29.3, FastAPI 0.165.0, TRL 1.19.0,`
NEW: `(Python 3.12, Typer 0.29.3, FastAPI 0.136.3, TRL 1.19.0,`

### Recorded alongside, not part of this change

The Stack table's serve-env Transformers row asks Story 1.1 to fill in the exact patch release. It is
**5.22.2**, and that row now says so.

## 5. Implementation handoff

- **Scope: Minor.** The Developer agent applies the edits within Story 1.1.
- **Success criteria:** `FastAPI 0.165.0` no longer appears in the spine or `epics.md`, and
  `uv lock --check --project envs/serve` passes with FastAPI 0.136.3 and vLLM 0.34.0.
