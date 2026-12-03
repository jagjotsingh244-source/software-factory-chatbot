---
title: 'Story 1.2: Shared secret and PII scanner and redactor'
type: 'feature'
created: '2026-12-03'
status: 'done'
baseline_commit: '67b4ed423ce756c6d6eeea2653b945f863e6dc40'
review_loop_iteration: 0
followup_review_recommended: true
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-1-context.md'
warnings: ['oversized']
deferred: []
---

<intent-contract>

## Intent

**Problem:** Nothing yet stops secrets or customer data reaching logs, state, commits or bundles; Story 1.3's commits and every log write need one shared scanner and redactor.

**Approach:** Add a secret scanner, a redactor (patterns plus Presidio with a pinned spaCy model) and a redacting log-line writer to `contract/`, each with a version and hash, plus CI-measured recall and false-alarm rates.

## Boundaries & Constraints

**Always:**
- Everything lives in `contract/`; it imports no other unit and only libraries in `contract/dependencies.yaml` (Presidio, spaCy are already listed there).
- The scanner never returns, logs or puts in an exception any matched secret value: only pattern ID, line, column, length.
- Structured items (email, phone, card number with Luhn check, secrets) by patterns; names and street addresses by Presidio with spaCy `en_core_web_sm` 3.8.0, CPU only. Marks are typed: `[email removed]`, `[phone removed]`, `[card removed]`, `[secret removed]`, `[name removed]`, `[address removed]`. A keep-list of exact strings (case-insensitive) is left intact.
- The redactor fails closed: if the model or Presidio is unavailable it raises a typed error, never skips names silently.
- Scanner and redactor each expose `*_VERSION` and a `*_hash()` over their full definition (patterns, entity mapping, library and model versions), using `contract.hashing`.
- Recall and false-alarm targets live in `contract/constants.yaml` as `provisional: true` with reason "until Story 10.7"; no inline numbers.
- Planted-secret fixtures are assembled at test time from fragments so no real-looking secret sits in the repo (GitHub push protection).
- Pin the new libraries in the repo-root `pyproject.toml`; re-lock both envs; add a `docs/licenses/` record for every newly locked package (including the model, MIT) in the same commit; fill the spine Stack row "pinned at Story 1.2" with the exact versions.

**Never:**
- No runner, kit or runtime code; no change to Story 1.1 behaviour. No planning-document edit other than the spine Stack row. No paid job, no GPU, no network at test time beyond the locked install.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Secret scan | text with API key, token, private-key block, `password=` string | one finding per match: pattern ID, line, column, length | Finding repr and errors never contain the value |
| Clean text | prose with no secret | empty list | N/A |
| Redact PII | emails, phones, valid card number, a person name, a street address | each replaced by its typed mark | N/A |
| Keep-list | hand-off email in `keep` | left intact; other emails redacted | N/A |
| Luhn fail | 16 digits failing checksum | not marked as a card | N/A |
| Model missing | spaCy model not installed | typed `RedactorUnavailableError` | no partial output |
| Log line | mapping with PII in a nested string | JSON line with every string redacted, LF-terminated | non-JSON-able value raises the Story 1.1 canonical error |

</intent-contract>

## Code Map

- `contract/hashing.py` -- `content_hash`, `normalise`; reuse for scanner/redactor hashes.
- `contract/artifacts.py` -- YAML/JSON read with schema; constants loading pattern (`constants.v1.schema.json`).
- `contract/constants.yaml` -- currently `constants: {}`; add the two targets.
- `contract/dependencies.yaml` -- already lists presidio-analyzer and spacy (added_by_story 1.2).
- `pyproject.toml` (root) -- contract's pinned deps; add presidio-analyzer, spacy, `en-core-web-sm` via pinned release URL. Both envs consume it editable.
- `tools/check_licenses.py`, `tests/test_check_licenses.py` -- confirm a URL-sourced package (the model) matches its record; adjust only if it does not.
- `docs/licenses/python-packages.yaml` (+ `other.yaml`) -- records to add.
- Spine `ARCHITECTURE-SPINE.md` Stack table (~line 475) -- fill pinned versions.

## Tasks & Acceptance

**Execution:**
- `pyproject.toml`, `envs/*/uv.lock`, `docs/licenses/` -- add and lock Presidio, spaCy, the model; license records for each new locked package.
- `contract/scanner.py` -- pattern table (private key block, AWS/GitHub/Slack/Stripe/Google/OpenAI/Anthropic-style keys, JWT, bearer tokens, `password|secret|token|api_key = value`), `scan_text`, `scan_file`, version, hash.
- `contract/redactor.py` -- structured patterns, Luhn, Presidio engine (PERSON plus a custom street-address pattern recogniser), keep-list, overlap resolution, typed marks, version, hash, fail-closed error.
- `contract/logline.py` -- `redacted_json_line(record)` and `write_log_line(stream, record)`: redact every string leaf, then canonical compact JSON plus LF.
- `contract/constants.yaml` -- `redactor_min_recall`, `redactor_max_false_alarm_rate`, provisional.
- `tests/fixtures/pii_fixture.yaml`, `tests/test_scanner.py`, `tests/test_redactor.py`, `tests/test_logline.py` -- cover every matrix row; planted-secret fixture test fails if any fixture is missed; recall and false-alarm rates measured over the fixture and asserted against the constants.
- Spine Stack row -- exact Presidio, spaCy and model versions.

**Acceptance Criteria:**
- Given planted secrets, when the scanner runs, then every one is reported with location and pattern ID and no output contains the value.
- Given text with emails, phones, cards, names and street addresses and a keep-list, when redacted, then each is replaced by its typed mark and keep-listed strings survive.
- Given the fixture set, when CI runs, then recall and false-alarm rates are measured and meet the provisional targets; a missed secret fixture fails the build.
- Given any log record, when written through `write_log_line`, then the redactor ran first.
- Given a fresh clone, when both envs are synced `--locked`, then both pass tests, dependency lint, schema validation and license check.

## Spec Change Log

## Review Triage Log

### 2026-12-03 — Review pass
- verdicts: 56 findings — high 0, medium 3, low 14, false 7, maybe-false 0 (rest of the 56 are duplicates of these themes, one row per theme below)
- findings:
  - `[medium]` `[patch]` keep-list exempts secrets (blind, edge) — secrets are now never exempted; bare-string `keep` wrapped; tests added
  - `[medium]` `[patch]` partially overlapping lower-priority span leaves its remainder in clear (blind, edge) — overlapping spans merged into their union; test added
  - `[medium]` `[patch]` tunable numbers inline in redactor.py against the repo convention (blind) — moved to `contract/constants.yaml`, provisional, loaded at import
  - `[low]` `[patch]` unterminated private-key block flags only the BEGIN line (edge) — pattern now also covers the trailing base64 run; test added
  - `[low]` `[reject]` dict keys colliding after redaction, tuples, non-ASCII emails, lowercase/PO-box addresses, 10-digit IDs read as phones, quoted passwords with spaces, `\b` before embedded keys, overlapping secrets, >1M-char text, thread-safety and failed-load caching, performance of loading the engine for empty text — contrived or known heuristic limits; fixes add branches; the heuristic limits are recorded as residual risks
  - `[low]` `[reject]` dead `missed` count for secrets in the recall test — the in-loop assertion is stricter, so no defect
  - `[false]` `[reject]` license records, lockfiles and stale spec status "missing" (blind) — records exist and `check_licenses` passes; the diff excluded them; the status is set by this step
  - `[false]` `[reject]` verification gaps, GPU use by spaCy, tuples unhandled by log writer, `redactor_hash` omitting street words (blind, edge, verification-gap) — spaCy runs on CPU unless `require_gpu` is called; `normalise` turns tuples into lists; the street words sit inside the hashed regex
  - `[low]` `[reject]` intent audit: log-write enforcement and sink wiring (commits, state, bundles) are not in this diff (intent-alignment) — wiring belongs to Stories 1.3 and later; this story provides the single redacting writer
  - `[low]` `[reject]` unexplained numpy/setuptools constraints, removed `added_by_story` filter in a test (blind, edge) — needed for the "identical in both envs" test; entries are now declared

## Design Notes

Presidio ships no street-address recogniser, so a `PatternRecognizer` (number, street words, suffix such as St/Ave/Road) is registered next to the built-in PERSON recogniser; the structured items stay outside Presidio so they work without the model. Hash covers pattern text, so any change to a pattern changes the hash that later manifests record (BD-8).

## Verification

**Commands:**
- `uv lock --check --project envs/serve && uv lock --check --project envs/train` -- expected: current.
- `uv run --locked --project envs/serve pytest` and `uv run --locked --project envs/train pytest` -- expected: pass.
- `uv run --locked --project envs/serve python tools/lint_deps.py` (and `validate_schemas.py`, `check_licenses.py`) -- expected: exit 0.

## Auto Run Result

Status: done

**Summary:** `contract/` now holds a secret scanner (11 patterns, findings carry pattern ID, line, column, length only), a redactor (patterns plus Luhn for structured items; Presidio with pinned `en_core_web_sm` 3.8.0 for names and a custom address recogniser; keep-list; fail-closed), and a redacting log-line writer. Scanner and redactor have versions and hashes. Recall and false-alarm targets are provisional constants measured in CI.

**Files changed:** `contract/{scanner,redactor,logline}.py`; `contract/constants.yaml` (targets and redactor tunables); root `pyproject.toml`, `envs/*/pyproject.toml` (numpy and setuptools constraints so both envs resolve alike) and both lockfiles; `docs/licenses/python-packages.yaml` (21 records); spine Stack row; `tests/` (scanner, redactor, logline, PII fixture, repository test).

**Review:** patches applied 4 (3 medium, 1 low); deferred 0; rejected findings and reasons are in the triage log.

**Follow-up review recommended:** true. Three medium patches landed; the new span-merge path and the fixture-scale rates (about 25 items, 7 clean lines) are lightly exercised.

**Verification:** both lockfiles current; `pytest` 207 passed in each env; `lint_deps`, `validate_schemas`, `check_licenses` exit 0. No fresh-clone sync and no CI run yet (not pushed).

**Residual risks:** phone pattern flags bare 10-digit numbers; address pattern needs a capitalised street name and suffix; `assigned-secret` flags placeholders; rates are coarse until Story 10.7.
