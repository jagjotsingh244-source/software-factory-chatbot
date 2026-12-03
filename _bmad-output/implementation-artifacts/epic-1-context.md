# Epic 1 Context: Install the factory and set up accounts

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

The builder installs the factory in one step from inside their coding agent, passes a health check, signs in to a compute provider and sets up a separate exam vault. Every stage saves a commit and the run can pause and resume. The epic also lays the repo, the `contract/` shared kernel, the runner and the builder-prompt foundation that every later epic builds on.

## Stories

- Story 1.1: Factory repo skeleton, licensing and shared kernel basics
- Story 1.2: Shared secret and PII scanner and redactor
- Story 1.3: Runner, stage registry and a commit at the end of every stage
- Story 1.4: Builder prompts, the decision ledger and the agent instruction packs
- Story 1.5: One-line install with background model download
- Story 1.6: `doctor` phase 1: machine, prerequisites and git
- Story 1.7: Compute-provider port and the Modal adapter
- Story 1.8: Google Cloud adapter
- Story 1.9: Exam-vault setup by the builder
- Story 1.10: Write-ahead intents, pause and resume
- Story 1.11: Allow-listed settings, ladder files and the engineer's loop

## Requirements & Constraints

- **Open source:** public repo, Apache 2.0 `LICENSE` in the first public commit, license stated in the README. Work goes straight to `main` (no pull requests), pushed as each build step passes its tests, failed experiments included with records. Each pipeline stage lands in its own commits with its tests. CI stays green.
- **Repo safety:** before any git command, confirm the git top level is the factory folder (until `git init` runs there, it resolves to the home-folder repo). Never add or change a remote unasked. A failed push keeps the local commit and is retried later.
- **Licensing:** every third-party model, dataset or library needs a `docs/licenses/` record (name, version, license, terms, Apache-2.0 compatibility) before adoption. Missing, unknown or incompatible means not adopted until the maintainer decides. Restricted readers are optional add-ons the builder installs.
- **Secrets and privacy:** the agent never types, sees or echoes passwords, tokens or keys. Secrets live only in the OS keychain, Docker secrets or provider secret stores. None reach git, prompts, logs, `state.json` or bundles.
- **Money:** show the cost estimate and get approval before any paid job. A CI job that spends money needs a pre-approved, recorded budget.
- **Install:** one pasted line; Claude Code recommended, other agents best-effort with their own instruction file and smoke test. Show size and purpose before any download over 100 MB.
- **Health check:** a failed account check stops the pipeline. Hardware and Docker failures never fail phase 1; they only rule out the local target (about 16 GB RAM, 10 GB disk).
- **Providers:** Modal is the default and Google Cloud the second; others only with a passing adapter. State credit terms before sign-in. The builder does every sign-up.
- **Pause and resume:** possible at any stage, with no orphaned paid jobs.
- **Governance:** eleven fixed stages, each with a definition of done. The agent edits only allow-listed paths. Adopted open-source components must pass stage tests and keep an in-house fallback.
- **Quality of life:** English only; plain language for a non-technical shop owner.

## Technical Decisions

**Layout and dependencies.** Greenfield monorepo, no starter template: `contract/`, `kit/` (`cli.py`, `runner/`, `stages/`, `ladders/`, `providers/`, `vault/`, `sandbox/`), `runtime/` (`core/`, `ports/`, `adapters/`, `server.py`), `site/` (Vite + React), `lab/` (including `evidence/`), `agents/`. `contract/` imports no other unit; `runtime/` imports only `contract/`; `kit/` never imports `lab/` (the lab hands it data files). A CI lint enforces this.

**Two uv environments, separate lockfiles,** exchanging only artifacts by hash:
- Serve: `contract/`, kit, runtime, vault app, lab evaluation, llama.cpp, vLLM (provider-side batch generation only).
- Train: `contract/` and lab training.
- `contract/` installs identically in both. Its only third-party deps are schema validation, tokenizer, chat-template rendering, Presidio and spaCy; never torch, vLLM, TRL or a provider SDK.

**Pins.** Python 3.12; uv pinned; Typer 0.29.3; FastAPI 0.136.3; vLLM 0.34.0; Transformers 5.22.2 serve (pinned at Story 1.1; the exact `uv run` invocations are in `AGENTS.md`) and 5.24.1 train; TRL 1.19.0; PEFT 0.22.0; flash-linear-attention and causal-conv1d (train); llama.cpp b12859; sentence-transformers 6.3.0; sqlite-vec 0.1.9 exact; Modal 1.6.4; Vite 8.4.0; React 19.3.1; Presidio and spaCy model pinned at Story 1.2; Google Cloud libraries at kit release; base model `Qwen/Qwen3.5-4B`.

**CI on every push to `main`:** unit tests, dependency lint, schema validation, license-record check (every dependency in either lockfile).

**Conventions.**
- JSON/YAML artifacts carry a top-level `schema_version` and are validated against `contract/schemas/` on write.
- One hashing function in `contract/`: SHA-256 hex over normalized content (UTF-8, LF, sorted keys); content and settings hashes use separate functions.
- Time is ISO 8601 UTC. Bot IDs are kebab-case slugs; attempt and intent IDs are ULIDs; cause codes are stage-namespaced `SNAKE_CASE`.
- Structured JSON-line logs, redacted before writing. Unknown config keys are rejected.
- Every tunable number lives in `kit/ladders/*.yaml` or `contract/constants.yaml`; without lab evidence it is `provisional: true` with a one-line reason.
- Anything training, evaluation and serving must agree on lives only in `contract/`.

**Redactor.** Structured items by patterns and checksums; names and street addresses by Presidio with a pinned spaCy English model, on CPU. Versioned and hashed; recall and false alarms measured in CI.

**Runner.** Only it writes `state.json`, the attempt log and budget ledger, under a file lock. Each bot-project folder (`spec/`, `data/`, `snapshot/`, `tests/`, `optimize/`, `gate/`, `ship/`) has one writer stage; shared files change only through runner calls. Input hashes are recorded and upstream changes mark downstream stale. Stages in order: setup, interview, gather, build, testgen, optimize, gate, website, deploy, report, push (verbs `doctor`, `interview`, `gather`, `build`, `testgen`, `optimize`, `test`, `ship` for the last four). The runner makes every stage commit after a secret/PII scan, including stops and failures. The project is its own fresh git repo.

**External jobs.** Record an intent with an idempotency tag before submitting and the provider job ID after. On resume, reattach or cancel by tag, then re-run account/credit checks and re-verify hashes.

**Engineer's loop.** Checks map to cause codes and frozen per-release technique ladders; capped attempts, best by dev score. Stages never jump back; they stop and ask. Proceed is offered only if every top cause is a proceedable quality cause.

**Provider port.** Provider code only in `kit/providers/`. Conformance checklist: GPU batch jobs, scale-to-zero GPU serving, single-writer CPU front desk with persistent store, separately administered vault with endpoint-only key, no-network run, secrets, spend reporting. The runner's ledger, not provider alerts, is the hard spend stop.

**Exam vault.** A second workspace/project only the builder administers, deployed from the hash-verified published release (a `test`-marked vault from the working tree is for factory development only). It holds encrypted sets, counters and access log. The kit holds only an endpoint-only "doorbell key" in the OS keychain, refuses vault calls while any vault sign-in is on the machine, and requires the vault-code hash from `status` to match. If a second space is impossible, the builder may choose recorded "reduced isolation".

**Agents.** The kit never addresses the builder: it emits structured `builder_prompt`s; answers append to `decisions.jsonl`, never edited. Each stage runs in a fresh minimal helper session from a runner-templated brief, with token use recorded. All agent packs generate from one source.

## UX & Interaction Patterns

- The builder side is conversation, not a dashboard. Calm engineer voice, one everyday example per new idea, never blaming; numbers carry units and meaning.
- Fixed words in rendered text: final exam, mock exam, practice questions, practice with your preferred replies, tuning file, library, exam vault, passing the chat to your team.
- Question window: one question under 100 characters, 2–4 options with "(Recommended)" first, effect and cost per option, "Other", a one-sentence why; numbered-choice fallback. Never two open questions.
- Stage banner ("Step N of 11 · Name", what, how long, your part; "Done:" line); milestone-only updates; money line before and after paid jobs; commit note after each commit (a blocked commit names the finding).
- Health check: ✓/✗ always with words; every ✗ has a fix.
- Secrets only in the builder's terminal (exact command shown); a secret pasted in chat is refused, with advice to rotate it.
- Browser steps: open only when needed, name the site by address, say what to click, wait for "done".
- Resume message says where they stopped, that accounts and files were checked, and names reattached or cancelled jobs with cost.

## Cross-Story Dependencies

- 1.1 underpins everything; 1.2's scanner is needed by 1.3 commits and all log writes.
- Runner project initialisation (1.3) happens only after 1.6 confirms git and identity. Phase 1 makes no commit; 1.9 completes the single stage-1 commit (install, sign-ins, vault or reduced isolation, phase 1).
- 1.10 builds on the runner (1.3) and provider adapters (1.7). A kit upgrade mid-run must never mix versions, and may need a builder-run vault upgrade.
- Spikes are acceptance criteria and write `spikes/<name>/RESULT.md`: doorbell-key limits and second-workspace credit (1.9), Modal lookup by tag (1.10); Modal card requirement (1.7) and Google trial L4 deploy (1.8) are open questions. A result that changes a design goes through correct-course before the story closes.
- Later epics: `doctor` phase 2 and budget split (Epic 2); vault exam work (Epics 2, 6); the lab's `base_model_manifest` and fine-tuned model (Epic 10; until then the manifest points at the public base model); license records reused by the Epic 10 license gate; provisional values replaced before a release.
- Open edge cases to settle inside stories 1.3, 1.4, 1.5, 1.6 and 1.10 are listed by story in `_bmad-output/implementation-artifacts/review-2026-12-03/triage.md` (read before building). Story 1.1 has no open findings.
