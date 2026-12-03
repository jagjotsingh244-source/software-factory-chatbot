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

### 2026-12-03 — Review pass (follow-up)
- verdicts: 66 findings — high 2, medium 15, low 43, false 6, maybe-false 0
- findings:
  - `[medium]` `[patch]` log writer writes a secret held under a secret-named key (blind) — reproduced; secret-named keys now hide a string value whole; test added
  - `[low]` `[reject]` non-string values are not redacted (blind) — real, but personal data stored as an integer is unlikely and needs a new branch
  - `[low]` `[reject]` carried: redacted dict keys collide (blind) — logged before as contrived
  - `[low]` `[reject]` truncated private key with PEM headers or literal \n keeps its body (blind) — needs a key both encrypted or escaped and cut off; not everyday input
  - `[low]` `[reject]` carried: quoted or delimiter-bearing passwords are missed or half redacted (blind) — logged before as a heuristic limit
  - `[low]` `[reject]` whsec, glpat and URL-credential shapes missing; embedded-key word boundaries (blind) — new patterns beyond the specified list; the boundary half is carried
  - `[medium]` `[patch]` phone pattern eats "date time" strings (blind) — reproduced; lookahead skips a leading ISO date; test and clean fixture line added. IP and bare 10-digit cases carried as heuristic limits
  - `[medium]` `[patch]` dot-separated cards and similar formats pass (blind) — dot cards fixed with the card search; non-ASCII email, lowercase and PO box carried
  - `[low]` `[reject]` scan_file reads UTF-16 as clean (blind) — real; UTF-16 sources are unlikely and BOM handling adds a branch
  - `[low]` `[reject]` keep-list is exact and a None entry raises (blind) — exact match is what the spec asks; None fails loudly
  - `[medium]` `[patch]` recall test counts a partly redacted value as caught (blind) — exact expected output asserted for every PII item
  - `[low]` `[reject]` rates only shown on failure; clean set small (blind) — targets are asserted in CI as specified; coarse rates are a recorded residual risk
  - `[low]` `[reject]` hashes do not cover code behaviour (blind) — version constants carry code changes; both bumped to 2 in this pass
  - `[false]` `[reject]` no logging path when the redactor is unavailable (blind) — a typed error with nothing written is the required fail-closed behaviour
  - `[low]` `[reject]` model URL dependency not in dependencies.yaml (blind) — license record exists and checks pass; publishing contract is not planned in this story
  - `[high]` `[patch]` card followed by more digits is not redacted (edge) — reproduced with an expiry; every stretch of whole digit groups is now Luhn tried; tests added
  - `[medium]` `[patch]` dot-grouped card passes (edge) — dot added as a card separator; test added
  - `[low]` `[reject]` two phone numbers separated only by a space both pass (edge) — unusual writing; splitting oversize runs adds logic that misreads other numbers
  - `[low]` `[reject]` phone next to a letter or after a period passes (edge) — rare form; loosening the boundaries raises false alarms
  - `[low]` `[reject]` phones with slashes or spaced dashes pass (edge) — rare form; wider separators raise false alarms
  - `[low]` `[reject]` carried: non-ASCII emails (edge) — logged before
  - `[low]` `[reject]` carried: lowercase or long street addresses (edge) — logged before
  - `[low]` `[reject]` carried: quoted secret with spaces (edge) — logged before
  - `[low]` `[reject]` unquoted secret with comma or semicolon (edge) — uncommon; widening the value class eats surrounding punctuation
  - `[medium]` `[patch]` SECRET_KEY= style names are not detected (edge) — reproduced; secret, secret_key and secret_access_key forms matched; test added
  - `[low]` `[reject]` unterminated private key with headers (edge) — same reason as the blind row
  - `[low]` `[reject]` carried: overlapping secret matches drop the longer tail (edge) — logged before
  - `[low]` `[reject]` UTF-16 file scans clean (edge) — same reason as the blind row
  - `[medium]` `[patch]` secret under a secret-named key is logged (edge) — fixed as above
  - `[low]` `[reject]` carried: colliding redacted keys (edge) — logged before
  - `[low]` `[reject]` integer phone or card values pass (edge) — unlikely; needs a new branch
  - `[low]` `[patch]` a keep generator is used up after the first string (edge) — keep materialised once; test added
  - `[low]` `[reject]` carried: text over one million characters raises (edge) — logged before
  - `[medium]` `[patch]` redacting redacted text corrupts the mark and the scanner flags it (edge) — reproduced; assigned-secret skips an existing mark; test added
  - `[false]` `[reject]` log writer has no version or hash (edge) — the story's acceptance criterion asks them of scanner and redactor only
  - `[medium]` `[patch]` fixture tests accept partly leaked values (verification-gap) — exact expected strings per item
  - `[low]` `[patch]` three-span merge untested (verification-gap) — test added
  - `[low]` `[patch]` redactor hash only shown to cover the email regex (verification-gap) — hash test parametrised over its inputs
  - `[low]` `[patch]` wrong model version refusal untested (verification-gap) — test added
  - `[medium]` `[patch]` analysis failure after load untested (verification-gap) — test added, including empty stream
  - `[high]` `[patch]` card followed by expiry or CVV passes (verification-gap) — fixed by the card search
  - `[medium]` `[patch]` card after a phone leaks both in part (verification-gap) — cards are blanked before the phone pass; the whole stretch is now marked
  - `[medium]` `[patch]` password under a key is logged (verification-gap) — fixed as above
  - `[low]` `[reject]` integer values pass (verification-gap) — as above
  - `[low]` `[reject]` carried: colliding keys (verification-gap) — logged before
  - `[low]` `[reject]` carried: overlapping secrets leave a tail (verification-gap) — logged before
  - `[medium]` `[patch]` key context lost in log writer (intent-alignment) — fixed as above
  - `[low]` `[reject]` integer card value passes (intent-alignment) — as above
  - `[low]` `[reject]` carried: colliding keys (intent-alignment) — logged before
  - `[low]` `[reject]` canonical error can name a key holding personal data (intent-alignment) — needs a non-JSON value under a personal-data key
  - `[false]` `[reject]` log writer lacks version and hash (intent-alignment) — not asked by the acceptance criterion
  - `[low]` `[reject]` rates are not reported (intent-alignment) — asserted in CI as specified
  - `[low]` `[reject]` secrets pad the pooled recall figure (intent-alignment) — per-item exact outputs now fail on any miss
  - `[low]` `[patch]` losing all name detection still passes the rate test (intent-alignment) — per-item exact outputs catch it
  - `[medium]` `[patch]` partial leaks score as caught (intent-alignment) — per-item exact outputs
  - `[low]` `[reject]` lowercase street, lone first name and 7-digit phone pass (intent-alignment) — model and heuristic limits
  - `[medium]` `[patch]` timestamps and IPs read as phones (intent-alignment) — timestamps fixed; IPs carried as a heuristic limit
  - `[low]` `[reject]` assigned-secret flags prose and code (intent-alignment) — logged residual risk about placeholders
  - `[low]` `[reject]` carried: quoted password half redacted (intent-alignment) — logged before
  - `[low]` `[patch]` module docstring says patterns work without the model (intent-alignment) — docstring corrected
  - `[false]` `[reject]` keep-list never exempts secrets and matches whole spans (intent-alignment) — exact strings are specified; secret exemption was a deliberate earlier patch
  - `[low]` `[reject]` regex quantifiers are inline (intent-alignment) — pattern shape, covered by the hash; digit bounds are in constants
  - `[false]` `[reject]` unlisted dependency and constraint changes (intent-alignment) — license check passes; constraints carried from the earlier pass
  - `[false]` `[reject]` unjoined fixture fragments might trip push protection (intent-alignment) — both story commits are on origin with green CI
  - `[low]` `[reject]` hash tests change one pattern only (intent-alignment) — redactor hash test now parametrised
  - `[low]` `[reject]` model-missing case is simulated (intent-alignment) — the refusal branch itself is what runs

## Design Notes

Presidio ships no street-address recogniser, so a `PatternRecognizer` (number, street words, suffix such as St/Ave/Road) is registered next to the built-in PERSON recogniser; the structured items stay outside Presidio so they work without the model. Hash covers pattern text, so any change to a pattern changes the hash that later manifests record (BD-8).

## Verification

**Commands:**
- `uv lock --check --project envs/serve && uv lock --check --project envs/train` -- expected: current.
- `uv run --locked --project envs/serve pytest` and `uv run --locked --project envs/train pytest` -- expected: pass.
- `uv run --locked --project envs/serve python tools/lint_deps.py` (and `validate_schemas.py`, `check_licenses.py`) -- expected: exit 0.

## Auto Run Result

Status: done

**Summary:** Follow-up review of the finished Story 1.2. This dispatch named the story key of an already `done` spec, so it was reviewed rather than built again in a second spec. Fixed: a card number followed by more digits (such as an expiry) was written in clear; dot-grouped cards; secrets under secret-named log keys; `SECRET_KEY=` style names; re-redaction corrupting marks; date-and-time strings read as phones; a `keep` generator being used up.

**Files changed:**
- `contract/redactor.py` -- card search over whole digit groups, phone pass ignores found cards and ISO dates, docstring, version 2.
- `contract/scanner.py` -- wider secret names, existing marks skipped, `names_secret`, version 2.
- `contract/logline.py` -- secret-named keys hide their value; `keep` materialised once.
- `tests/` -- exact redacted output per fixture item, regression, fail-closed, merge and hash tests.

**Review:** patches applied by entry: 1 high (card leak), medium: key context, secret names, re-redaction, timestamps, weak fixture assertions and analysis-failure test; low: keep generator, merge, hash and model-version tests, docstring. Deferred: 0. Rejected findings and reasons are in the triage log.

**Follow-up review recommended:** true. The new card search is unreviewed: it tries many digit stretches, so long runs of separate numbers can pass Luhn by chance and be marked as cards, and a phone beside a card can merge into one card mark.

**Verification:** both lockfiles current; `pytest` 231 passed in each env; `lint_deps`, `validate_schemas`, `check_licenses` ok.

**Residual risks:** the earlier heuristic limits still stand (quoted passwords with spaces, overlapping secrets, lowercase addresses, non-ASCII emails, bare 10-digit numbers and IPs read as phones), plus UTF-16 files scanning clean, integer values in logs, and two phones separated only by a space. Fixture rates stay coarse until Story 10.7.
