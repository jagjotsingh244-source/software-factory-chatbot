# Review polish: addendum.md (2026-11-29)

Review: `bmad-review` lenses `structure`, then `prose`. Fixes applied directly to `addendum.md`. `prd.md` was read for cross-references only and not edited.

Read: the addendum exists to give the architecture step the technical how-to and open items that sit outside the PRD body. Structure model: Reference/Database (random access by topic), with open items front-loaded. Original: 662 words in 6 dated sections.

## Structure

| Change | What |
| --- | --- |
| MOVE / regroup | Replaced the dated, session-order sections with topic sections: Open items, GitHub push mechanism, Customer-data access, Retrieval, Training data, Model/serving/kit decisions, Licences and terms to verify, Demo hosting, Architecture directives from the reviewer gate. |
| CUT | Removed provenance labels from headings ("user input, 2026-11-29", "Restored from the forge brief…"); the intro now points to `.memlog.md` for history and states that the PRD wins on conflict. |
| MERGE | Split the "Restored from the forge brief" grab-bag: CLI surface joined model/kit decisions, training-data design got its own section, licences and demo warm windows got their own sections. |
| ADD (front-load) | New "Open items for architecture" list: the addendum's four open items, plus pointers to PRD Open Questions 2–4, 6, 7, 8 and the §11 assumptions deferred to architecture. No new decisions. |
| CONDENSE | The forge §5 pointer became a short list of the decisions it carries (student, teacher, serving, hosting, bundle). |

## Superseded or stale content corrected (per `prd.md` and `.memlog.md`)

- Forge "no per-business fine-tuning" (carried in by the §5 pointer) is flagged as superseded by the per-bot DPO adapter (FR-27, FR-53).
- Customer-ID lookup was described as "the user's proposal"; it is now stated as decided for SaaS too (decision D6), with the builder-provided, fingerprinted test dataset (FR-50).
- Removed the "not a password" aside: password-based verification was dropped, and email one-time code (FR-49) is the only method.
- Pre-push scan now matches FR-43: it scans the commit and full history, stops the push, cleans the history and flags secrets for rotation. Added the repo-scoped access and private default.
- "Consent at the start of the interview" aligned to FR-14 ("during the interview").
- Cost measurement aligned to FR-55: per 1,000 conversations of a fixed length.
- Checked: nothing in the addendum said sensitive data is pushed or that a Hugging Face account is required, so neither needed removing.

## Prose

- Turned the retrieval "how" sentence into a scannable list.
- Fixed "the only manual step" so it reads as the only manual step for the push, not for the whole pipeline.
- Added FR cross-references where the addendum restated PRD rules (FR-14, FR-18, FR-22, FR-43, FR-50, FR-53, FR-55, FR-59).

## Open items kept

GitHub auth method; optimization CLI verb; whether the teacher's runs include the optimization and coverage-gap stages; every retrieval design choice; every licence and terms check.
