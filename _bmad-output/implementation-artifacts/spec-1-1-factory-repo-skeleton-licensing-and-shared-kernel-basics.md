---
title: 'Story 1.1: Factory repo skeleton, licensing and shared kernel basics'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: 'NO_VCS'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The factory has planning documents but no repository, code, environments, license records or CI. Every later story needs these.

**Approach:** Make this folder its own Apache 2.0 repo with the spine's unit layout, two locked uv environments, the `contract/` artifact-writing and hashing kernel, license records, and CI that enforces the dependency, schema and license rules.

## Boundaries & Constraints

**Decisions (user, 2026-12-03):**
- FastAPI in the serve env is 0.136.3 (vLLM 0.34.0 requires below 0.137.0); the Stack change is recorded through `bmad-correct-course`.
- Licenses: unmodified MPL and LGPL libraries installed from PyPI are adopted; NVIDIA proprietary libraries only inside the GPU optional add-on; packages unlabelled on PyPI are judged from their own license files, and any still unclear goes back to the user.
- Repo: the agent creates public `jagjotsingh244-source/software-factory-chatbot`, adds it as `origin` and pushes `main`. This repo's local git config uses that account's name and GitHub no-reply email.
- No commit shows Claude: no co-author trailer, author, committer or message mention. `AGENTS.md` records this rule.
- The spec stays whole despite its size.

**Always:**
- Check `git rev-parse --show-toplevel` is this folder before every git command after `git init -b main`; the home-folder repo is never touched.
- `LICENSE` (Apache 2.0) is in the first commit; the README states the license.
- Pins: Python 3.12, uv 0.12.17, Typer 0.29.3, FastAPI 0.136.3, vLLM 0.34.0, Transformers 5.22.2 (serve) and 5.24.1 (train), TRL 1.19.0, PEFT 0.22.0, sentence-transformers 6.3.0, sqlite-vec 0.1.9, Modal 1.6.4, flash-linear-attention 0.6.0, causal-conv1d 1.7.0.
- GPU and other heavy libraries are optional extras; a default sync and CI never install them. Every locked package, extras included, has a license record.
- Never committed: `.claude/`, `_bmad/`, `.bmad-loop/` (local tooling), `.DS_Store`, virtualenvs, `.env*`. The home-folder path in `spikes/multi-lora-qwen35/run.log` is replaced with `~` before the first commit.
- Look over everything staged for secrets before the first commit and push.

**Never:**
- No scanner or redactor (1.2), runner, CLI verbs, stages, providers or site code (later stories); empty folders carry only a short README.
- No paid job, no GPU run, no build of sdist-only GPU packages.
- No planning-document edit except the Stack table's serve-env Transformers patch, which that row asks this story to fill in; the FastAPI change and any other design change go through `bmad-correct-course`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Write artifact | Mapping with `schema_version`, known schema | Validated, written atomically as UTF-8 LF with sorted keys, content hash returned | N/A |
| Bad artifact | Missing `schema_version`, schema violation, unknown schema, NaN | Nothing written, existing file untouched | Typed error naming the field |
| Hash stability | Same data with other key order, CRLF, or loaded from YAML | Identical hash | N/A |
| Forbidden import | `contract`→another unit or unlisted library; `runtime`→`kit`/`lab`; `kit`→`lab`; either env's code→the other env's | Lint exits non-zero, naming file and line | Includes `from` and literal `importlib` forms |
| License gap | Locked package with no record, wrong version, or an unadopted decision | Check exits non-zero, listing each | Offline; unreadable lockfile also fails |

</frozen-after-approval>

## Code Map

- Folder is untracked inside the home-folder repo; no code exists. Only `_bmad-output/`, `spikes/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore` plus local tooling.
- `_bmad-output/planning-artifacts/architecture/architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md` -- Source tree (~line 515), Stack table (~line 457), Consistency Conventions (~line 443), AD-18.
- `AGENTS.md` "Running and verifying" -- holds the Story 1.1 TODO to replace.
- `.gitignore` -- already ignores `.bmad-loop/` runtime files and `_bmad/render/`; widen.
- Trial resolution (2026-12-03): vLLM 0.34.0 resolves Transformers 5.22.2; Linux wheels need `manylinux_2_28` or later; train set resolves with torch 2.15.0; `causal-conv1d` is sdist-only (needs `torch`, `packaging`, `ninja`) -- declare static `dependency-metadata` so locking never builds it.

## Tasks & Acceptance

**Execution:**
- [x] `.gitignore`, `LICENSE`, `README.md`, `kit/`, `runtime/`, `site/`, `agents/`, `lab/{evaluation,training,evidence}/` -- repo init and skeleton -- spine source tree.
- [x] `envs/serve/`, `envs/train/` (`pyproject.toml` + `uv.lock`) -- serve: contract, kit, runtime, vault app, lab evaluation; train: contract, lab training -- AD-18. Modules stay at spine paths and import as `contract.*`, `kit.*`.
- [x] `contract/hashing.py` -- one canonicalise-and-SHA-256 core; separate `content_hash` and `settings_hash`.
- [x] `contract/artifacts.py`, `contract/timefmt.py`, `contract/schemas/`, `contract/constants.yaml` -- validated JSON/YAML read and write; ISO 8601 UTC helper.
- [x] `contract/dependencies.yaml` -- recorded allow-list: `jsonschema`, `tokenizers`, `jinja2`, `PyYAML`; Presidio and spaCy listed, added by 1.2.
- [x] `docs/licenses/` -- schema-validated records for every locked package plus llama.cpp and `Qwen/Qwen3.5-4B`: name, version, license, terms link, compatibility, decision.
- [x] `tools/{lint_deps,check_licenses,validate_schemas}.py`, `tests/` -- the CI checks and unit tests covering every matrix row.
- [x] `.github/workflows/ci.yml` -- on push to `main`: lockfiles current, both envs sync, tests, lint, schema validation, license check.
- [x] `AGENTS.md`, spine Stack table -- exact `uv run` invocations, Transformers 5.22.2, the no-Claude-in-commits rule.
- [x] `_bmad-output/planning-artifacts/sprint-change-proposal-2026-12-03-c.md` (via `bmad-correct-course`) -- FastAPI 0.136.3 in the spine Stack table and the two `epics.md` mentions; historical review files stay as they are.

**Acceptance Criteria:**
- Given the pushed first commit, when its tree is read, then it holds `LICENSE`, the spine's unit folders, and none of the never-committed paths.
- Given a clean clone, when each env is synced with `--locked`, then both succeed, `contract` imports in both, and neither pulls GPU libraries by default.
- Given the push to `main`, when CI runs, then all checks pass.

## Implementation Notes

- Implementation pass is local only: `git init -b main` and repo-local git config are fine; make no commit, create no GitHub repo and push nothing. The orchestrating session commits and publishes after review, then runs the post-push checks. The sprint-change proposal records an approval the user already gave (FastAPI 0.136.3, 2026-12-03).
- `cuda-toolkit` (13.0.3.0 serve, 13.2.2 train) has no license label or file. User decision 2026-12-03: record it as NVIDIA proprietary, GPU add-on only.
- User decision 2026-12-03: neither file in the UX `imports/` folder is published (the screenshot is a full desktop capture; the video's origin is not the user's to confirm). The folder is gitignored and stays on the user's machine; documents that name these files point at files readers cannot see.
- `contract/` is packaged by a repo-root `pyproject.toml` (`managed = false`, built-in `uv_build`): both envs install it editable, which puts the repo root on the import path. Its four dependencies are pinned there.
- Both lockfiles are limited to macOS, Windows and Linux (x86_64 and aarch64). All heavy libraries, `sentence-transformers` included, sit in one `gpu` extra per env.
- Wheels that bundle NVIDIA binaries (`torchvision`, `torchcodec`, `triton`, `pynvvideocodec`) are recorded as GPU add-on only.
- Review pass 1 (2026-12-03): 19 small fixes applied; full verification then passed locally (174 tests in each env; dependency lint, schema and license checks clean).

## Spec Change Log

## Review Triage Log

Pass 1 (2026-12-03). B = blind hunter, E = edge-case hunter, V = verification gap.

| Finding | Verdict | Evidence | Route |
|---|---|---|---|
| B1 YAML alias expansion unbounded | low | Real, but needs a deliberately crafted artifact in one's own project; fix adds a size guard. | reject |
| B2 deep nesting and 4300-digit integer escape typed errors | low | Reproduced RecursionError at depth 3000; no factory artifact approaches this; fix adds guards. | reject |
| B3 write can raise after the file changed (folder fsync) | low | Needs a failing directory fsync; fix adds error handling. | reject |
| B4 new files ignore umask; symlinks replaced | low | Artifacts are non-secret regular project files; fix adds branches. | reject |
| B5 error messages echo file values | low | Real, but artifacts may not hold secrets (AD-13) and Story 1.2 redacts every log write; rewording all messages adds complexity. | reject |
| B6 YAML 1.1 literals; 1e-3 loads as text | medium | Reproduced: hand-written 1e-3 loads as a string, so tunables are refused or hash unlike JSON. Other 1.1 forms are low and left. | patch P1 |
| B7 bad constant name not named as field | low | Reproduced: field is `constants`. | patch P3 |
| B8 schema check docstring overclaims; --root half honoured | low | Docstring claims every artifact but only governed folders are scanned (patch). --root only serves tests (reject). | patch P4 |
| B9 checkers disagree on record file types | low | A .json record fails the schema check loudly; no such file exists. | reject |
| B10 license record not tied to package source; orphan records | low | No lockfile has a git or URL source; adding one is deliberate; fix adds a guard. | reject |
| B11 non-Python records unenforced; terms are PyPI pages | low | The criterion requires enforcement for lockfile dependencies only; terms links resolve. | reject |
| B12 repo license test filters out 'not adopted' | low | Filter is unneeded now cuda-toolkit is decided. | patch P5 |
| B13 lint misses find_spec, runpy, f-strings, .pyi | low | The matrix asks for import and literal importlib forms; more forms add complexity. | reject |
| B14 CPU retrieval cannot install without GPU stack | medium | serve gpu extra holds sentence-transformers and PyPI Linux torch pulls CUDA; nothing needs retrieval yet. | defer D1 |
| B15 llama.cpp not installed; gpu extras never synced; causal-conv1d build | maybe-false | llama.cpp install is a later story; a GPU-box sync would settle the sdist build (medium if true, unverified). | defer D2 |
| B16 CI/README gaps: train tests skipped after serve failure; README omits two checks | low | Confirmed in ci.yml and README. | patch P7, P8 |
| B16b Ubuntu-only CI; read_text without encoding | low | Tests pass on macOS and Linux defaults to UTF-8; a platform matrix adds complexity. | reject |
| B17 AGENTS.md stale git sentence; PyYAML missing from its list | low | Confirmed; fix edits an agent-context file. | defer D3 |
| B18 no file-hash entry point; 1 and 1.0 differ | low | No criterion asks for file hashing yet; JSON number forms are distinct by design. | reject |
| B19 .gitignore does not block weights or key files | low | Confirmed; direct additions. | patch P9 |
| E1 explicit YAML tags raise IndexError/KeyError/AttributeError | low | Reproduced all three; widening one except tuple. | patch P2 |
| E2 deep nesting RecursionError in validate | low | Same as B2. | reject |
| E3 alias bomb | low | Same as B1. | reject |
| E4 huge schema_version raises OSError | low | Contrived input; fix adds a range guard. | reject |
| E5 4300-digit integer raises ValueError | low | Same as B2. | reject |
| E6 nested merge override wrongly refused | low | Contrived YAML; fails loudly; fix reworks the loader. | reject |
| E7 two merge keys accepted | low | Contrived YAML; fix adds a branch. | reject |
| E8 propertyNames field | low | Same as B7. | patch P3 |
| E9 symlink target | low | Same as B4. | reject |
| E10 umask | low | Same as B4. | reject |
| E11 fsync after replace | low | Same as B3. | reject |
| E12 evidence path never checked to exist | low | No constants exist; evidence checking belongs to the later release check; adds a feature. | reject |
| E13 unsound schema JSON ends the checker in a traceback | low | It still fails loudly and non-zero. | reject |
| E14 dangling $ref passes the soundness check | low | Fails loudly when used; no schema has one. | reject |
| E15 uppercase suffix in schemas folder skipped | low | Such a file is never loaded as a schema; harmless. | reject |
| E16 --root does not change schemas | low | Only tests use --root. | reject |
| E17 data files outside governed folders | low | Same as B8. | patch P4 |
| E18 non-Python records unmatched | low | Same as B11. | reject |
| E19 git/path source matches by name | low | Same as B10. | reject |
| E20 __import__ with level resolved as absolute | low | Contrived form nobody writes; fix adds a branch. | reject |
| E21 package=__spec__.parent skipped | low | Contrived form; fix adds a branch. | reject |
| E22 new top-level package absent from REPO_PACKAGES | low | All current folders are listed. | reject |
| E23 stdlib `site` flagged as the repo's site folder | low | Reproduced in runtime/ and lab/training; site/ holds no Python. | patch P6 |
| E24 train tests step lacks !cancelled | low | Same as B16. | patch P7 |
| E25 no pull_request trigger | false | Intent and Story 1.1 send work straight to main with no pull requests. | reject |
| V1 dev-group default install untested | medium | Pre-verified by mutation. | patch P10 |
| V2 compatible add-on record untested | medium | Pre-verified by mutation. | patch P10 |
| V3 check_schemas failures untested | medium | Pre-verified by mutation. | patch P10 |
| V4 missing required artifact untested | low | Pre-verified by mutation. | patch P10 |
| V5 write round-trip guard untested | low | Pre-verified by mutation. | patch P10 |
| V6 settings_hash value unpinned | low | Pre-verified by mutation. | patch P10 |
| V7 file permissions untested | low | Pre-verified by mutation. | patch P10 |
| V8 number subclass normalising untested | low | Pre-verified by mutation. | patch P10 |
| V9 BOM and merge keys untested | low | Pre-verified by mutation. | patch P10 |
| V10 terms/constant schema rules untested | low | Pre-verified by mutation. | patch P10 |
| V-other U+0085 refused in YAML without field | low | Refused safely; contrived character. | reject |
| V-other license test filter | low | Same as B12. | patch P5 |
| V-other --root | low | Same as E16. | reject |

## Design Notes

PyYAML is added to the `contract/` list because it must read `constants.yaml` and YAML artifacts; Presidio depends on it anyway. YAML artifacts are parsed, then hashed with the same canonical JSON form as JSON ones.

## Verification

**Commands:**
- `uv lock --check --project envs/serve && uv lock --check --project envs/train` -- expected: both current.
- `uv run --locked --project envs/serve pytest` -- expected: pass.
- `uv run --locked --project envs/serve python tools/lint_deps.py` and `.../check_licenses.py`, `.../validate_schemas.py` -- expected: exit 0.
- `gh run watch` after push -- expected: green.
