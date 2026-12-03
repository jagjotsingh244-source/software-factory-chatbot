# Edge cases: what was settled, and what goes to stories

From the review's 64 edge cases (`review-report.md`). On 2026-12-03 the user asked the agent to settle clear-cut items itself. Items settled in the planning documents are listed first. The rest are story-level: each becomes an acceptance criterion when epics and stories are written (`bmad-create-epics-and-stories`), not a planning decision.

## Settled in the planning documents

| Edge case | Where |
| --- | --- |
| 3 wrong codes vs FR-49; strangers locking out a customer | FR-49, AD-12, EXPERIENCE "Too many wrong codes" |
| No-match, ambiguous and guest emails | FR-49, EXPERIENCE states |
| Expired session still shows the name | EXPERIENCE "Verified session expired" |
| The email and code reach the model | FR-49, AD-12 (form straight to verification) |
| Streamed text failing citation or abstain checks; stream drops; reload in flight | AD-10 `StreamEvent` (checked before reveal, refetch by message ID) |
| Queued question lost or sent twice; countdown hits 0 | EXPERIENCE status pill (message ID, "Almost ready…") |
| Blocked or error states without a hand-off route | EXPERIENCE hand-off button triggers |
| Answer stating facts with no citations | AD-10 envelope checks before reveal |
| Daily cap and reserve-spent wording | EXPERIENCE limit states |
| Spoofable visitor key; unvalidated limit values | AD-14, FR-70 |
| Meter crashing before a charge is committed | SH-3 (charge written before the wake) |
| Kit ledger vs provider balance | AD-15 (runner ledger is the hard stop; vault and provider report spend) |
| No "build allowance" line in AD-26 | AD-26 stage shares |
| Infrastructure errors counted as bot failures | FR-29, TG-10 |
| Parity cases from the sealed rehearsal set | AD-7, TG-7 (released only after the gate passes) |
| A failed bot has no end path | FR-29, TG-10 ("not shipped" report, clean finish) |
| A factory-caused failure blocking a no-change restart | FR-69, TG-10 |
| Unrelated apps tripping the audit; non-Modal vault primitives | AD-7, AD-15 |
| Hand-off key delivery; mailto too long | FR-47, EXPERIENCE hand-off |
| Zero or several orders, or no date, in tiles | AD-10 `OrderTile`, EXPERIENCE tiles |
| The tested link 404s | SH-6 (hosted copy for private repos) |
| Chips leaking, or fewer than 2 qualifying | EXPERIENCE chips, SH-1 |
| Gap-cap unit | One `contract/` formula (FR-17, FD-9, TG-4) |
| Records unavailable mid-chat; the dev store resetting while live | EXPERIENCE "Test data changed or store unreachable" |
| Retinted palettes breaking contrast | SH-1 release check against the builder's own colors |

## Story-level acceptance criteria (not planning decisions)

- **Optimize and gate:** no DPO recipe survives (fall back to no adapter, flagged as in FR-27); cap the pair redo loop; a job that finishes during a pause is recorded but not shown to the agent; two targets split (ship only the passing one, FR-36); parity on a CPU-only Mac needs a time estimate and a pause option; skipping the website after the gate must not force a backward step; trivial restarts can't be used to "shop" for an easier exam (coverage check, FR-69).
- **Front door and Build:** MX-lookup timeouts vs FR-10; refund dedupe and re-offer; refund requests in bots without a refund flow; sources with no https URL; robots.txt errors and crawl-delay maths, and the minimum for `empty` (PRD Open Question 8); unreadable or locked files must not loop; `data_class` fail-closed vs FR-20's redact rule; a false-positive secret during the zero-prompt build; a cap on kept flagged passages; fewer than 3 question clusters; a declined fresh session or an edited sealed question.
- **Lifecycle and UI:** a kit upgrade between pause and resume; Git missing or without an identity; a history rewrite after `facts.json` is frozen; a Vercel name already taken, or too few wakes to measure p99; very long business names; long or non-English input and context growth; screen-reader announcements for state changes; the source-type tag map; Gemini errors and a kappa shortfall; a model hash mismatch after download.
