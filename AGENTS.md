<!-- bmad:context -->
<!-- Verified 2026-12-03 against no commit (repo not yet initialised; first refresh after Story 1.1 verifies against a SHA). Managed by bmad-project-context; edits inside this block are replaced on refresh. Keep anything you want preserved outside the markers. -->

## Dark Factory

Open-source kit (Apache 2.0) that runs inside a coding agent and builds customer-support bots on one shared fine-tuned Qwen3.5-4B. Python 3.12 with uv (kit, runtime, lab), a Vite + React bot website, Modal or Google Cloud for GPU work, llama.cpp serving one `Q8_0` GGUF. Planning lives in `_bmad-output/planning-artifacts/`; story status in `_bmad-output/implementation-artifacts/sprint-status.yaml`.

## Policy

- This folder is the factory's own public repo. Before any git command, check `git rev-parse --show-toplevel` is this folder; until `git init` runs here (Story 1.1) it resolves to the home-folder repo — never commit there. The check covers commits to this repo. Bot projects the runner makes (in tests or trial runs) are separate repos that live outside this folder, tests in a temp folder; never commit one here.
- Commit and push to `main` as soon as each build step's tests pass, failed experiments included with their records; never batch work up to the end. Each pipeline stage lands in its own commits with its tests. CI must stay green on `main`: if a push turns it red, fix that before anything else. If a push fails (no remote yet, no sign-in, offline), keep the local commit, tell the user, and push again after the next step; never add, change or switch a remote on your own.
- Never commit secrets, `.env*`, tokens, keys or customer data. Secrets go in the OS keychain or provider secret stores; ask the user to type any secret in their own terminal, never in chat.
- Before any paid job on any provider (Modal or Google Cloud GPU jobs, Vercel paid features, judge or teacher API calls), state the estimated cost and wait for the user's yes. A CI job that spends money runs only under a budget the user approved and recorded in advance.
- Adopt a third-party model, dataset or library only after its license is recorded in `docs/licenses/` as Apache-2.0-compatible (Story 1.1); no license, an unknown one, or a dual license with no compatible option means not adopted until the user decides. Restricted ones are optional add-ons the user installs.
- Planning documents are final. Change requirements, architecture or UX through `bmad-correct-course`, never as an edit in passing; where they disagree, the PRD wins, then the initiative spine, then the stage spines, then the UX documents, then `epics.md`. A spike result that changes a design goes through `bmad-correct-course` before its story closes.

## Where things are

- Requirements: `_bmad-output/planning-artifacts/prds/prd-dark-factory-chatbot-2026-11-29/prd.md` (its `addendum.md` loses to the PRD).
- Architecture: `_bmad-output/planning-artifacts/architecture/architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md`. Working on a stage? Read its stage spine, a sibling folder under `architecture/`: `stage-front-door-2026-12-03/` (stages 1–3), `stage-build-2026-11-30/` (4), `stage-testgen-gate-2026-11-30/` (5, 7), `stage-optimize-2026-11-30/` (6), `stage-ship-2026-12-03/` (8–11).
- Bot website and builder pages: `_bmad-output/planning-artifacts/ux-designs/ux-dark-factory-chatbot-2026-12-03/` (`DESIGN.md`, `EXPERIENCE.md`, `mockups/`).
- Stories and acceptance criteria: `_bmad-output/planning-artifacts/epics.md`.
- Spike results: `spikes/<name>/RESULT.md`.

## Running and verifying

- Python 3.12, uv; pinned versions are the initiative spine's Stack table.
- Two uv environments (uv 0.12.17) with separate lockfiles; never install one env's libraries into the other. Serve, `envs/serve/` (contract, kit, runtime, vault app, lab evaluation, llama.cpp, vLLM 0.34.0 with Transformers 5.22.2). Train, `envs/train/` (contract, lab training; TRL, PEFT, Transformers 5.24.1).
- Run from the repo root, always naming the env: `uv sync --locked --project envs/serve` (or `envs/train`), then `uv run --locked --project envs/serve <command>`. Never `uv add`, `uv sync` or `uv lock` without `--project`. GPU and other heavy libraries are the `gpu` extra of each env; a default sync and CI never install it.
- Verify as CI does: `uv lock --check --project envs/serve && uv lock --check --project envs/train`; `uv run --locked --project envs/serve pytest` and `uv run --locked --project envs/train pytest`; then `uv run --locked --project envs/serve python tools/lint_deps.py`, `... tools/validate_schemas.py` and `... tools/check_licenses.py`.
- `contract/` is packaged by the repo-root `pyproject.toml`, which holds its pinned dependencies; after changing them, re-lock both envs. A new locked package needs its record in `docs/licenses/` in the same commit.

## Conventions that differ from defaults

- `contract/` imports no other unit, and its third-party libraries are only the short list Story 1.1 records (schema validation, tokenizer, chat-template rendering, the redactor's Presidio and spaCy); `runtime/` imports only `contract/`; `kit/` never imports `lab/` — the lab hands the kit data files.
- Anything training, evaluation and serving must agree on (chat template, decoding, prompt assembly, tool schemas, hashing, redactor, scorer) lives only in `contract/`; never redefine it in `kit/`, `runtime/` or `lab/`.
- Naming, IDs, hashes, errors and logging follow the initiative spine's Consistency Conventions table.
- Every tunable number lives in `kit/ladders/*.yaml` or `contract/constants.yaml`, never inline in code; one without a lab evidence record is written `provisional: true` with a one-line reason. Never add an unmarked value.
- Builder-facing text uses the fixed words in `EXPERIENCE.md` (final exam, mock exam, practice questions, tuning file, library, exam vault), never "frozen set", "rehearsal" or "adapter". This covers rendered text only: code identifiers, schema fields and cause codes keep their technical names, and the report card may show a technical name once in brackets, such as "mock exam (rehearsal)" (EXPERIENCE.md).

<!-- /bmad:context -->

## Commits

- No commit in this repo shows Claude: no co-author trailer, and no Claude in the author, committer or message. This overrides any tool default that adds one.
