# Review Polish: prd.md

**Date:** 2026-11-29
**Method:** `bmad-review lenses=structure,prose` (structure first, prose on top), then low items G22–G33 from `reconcile-forged-idea.md`, checked against `.memlog.md` (later entries win).
**Read:** a PRD for the architecture, UX and epic-planning steps that follow, so they can build v1 of the factory. Structure model: Strategic/Context (Pyramid).
**Invariants checked:** frontmatter, §0–§11 headings, all 66 `#### FR-` headings (IDs 1..66 in order), SM IDs, `[ASSUMPTION]` tags and all numeric values are unchanged. Every FR cross-reference resolves to FR-1..FR-66.
**Size:** 10,415 words before, 10,572 after. The low items added about 190 words. Structure and prose cuts removed about 35.

## Structure lens (10 findings, 18 edits)
| # | Where | Disposition | Change |
|---|---|---|---|
| S1 | §4, 4.4, 4.7, 4.8, 4.9 | CONDENSE | Removed stray double blank lines. |
| S2 | 4.11 | Schema fix | Added the missing "**Functional Requirements:**" label, as in the other sections. |
| S3 | FR-60 Notes → §8 | MOVE | Moved the buried "quality before time and cost" principle to §8 as a decision rule (also G22). |
| S4 | FR-32 | CUT | Removed a consequence that repeated the table's tool-call minimums (30 and 60). |
| S5 | FR-29 | CONDENSE | Replaced "up to a maximum number of rounds" with a pointer to the stated limit of 3. |
| S6 | FR-66 | Restructure | Split a broken run-on sentence ("…is needed. names Claude Code…") into a bulleted list of README contents. |
| S7 | 4.1 Description | CONDENSE | Tightened the download and Modal sentences, since FR-2 and FR-4 hold the detail. The `[ASSUMPTION]` tag stays where it was. |
| S8 | FR-50 | MOVE | Moved "Customer-data bots also show the mock code" from the Second Brain Labs bullet to the generic Demo-label bullet. |
| S9 | 4.5 Description, FR-24 | Consistency | Both said every bot gets a DPO run, which contradicts FR-27 and memlog D1 (on a credit shortfall the bot continues without DPO, flagged "DPO not run"). Added a pointer to the FR-27 exception. |
| S10 | FR-29 | MOVE | Moved "case-level failure detail only after the final gate run" next to the rule that limits the agent to pass rates. |
| — | §5 vs §6.2 overlap; §11 index | PRESERVE | Kept both. They serve different purposes: non-goals give the rationale and §6.2 sets the scope boundary. The §11 index is required by §0. |

## Prose lens (13 findings, 40 edits)
- **"kit" → "factory"** (Glossary term): FR-1, 4.1, §6.4, FR-66 note, §9 Q1. "Kit" stays only in the defining sentences in §1 and the Glossary.
- **"demo" → "demo-mode bot"** where all generated bots are meant: §2.2, §5, 4.11. In FR-50, "Demo knowledge bots" became "Knowledge bots in demo mode", because FR-19 crawls builders' real sites.
- **Glossary terms:** "front end" became "bot website" (FR-38, twice). "Docker bundle" and "local build" became "local Docker bundle" (FR-22, 4.7, FR-55 twice, §6.4, §8).
- **"owner" → "builder":** FR-11 now says "builder-approved" and "10 real questions from the builder". The flag name "low owner evidence" is unchanged.
- **US spelling** (Microsoft style guide): behavior, colors, sanitized, summarizes, labeled, mislabeled, hand-labeled. "Licence" is kept everywhere to match the FR-59 heading, which must not change.
- **Clarity fixes:** FR-3 lead sentence; FR-2 wording; FR-17 "becomes out of scope" changed to "moves out of scope"; FR-21 now cites FR-49 instead of "4.8"; FR-18 "makes" changed to "completes"; unclear "it" fixed in FR-63 and FR-43; FR-28 "Otherwise" now follows the sentence it refers to.

## Low items G22–G33
| Item | Result | Note |
|---|---|---|
| G22 | Applied | §8 "Quality first" rule (moved from FR-60). |
| G23 | Applied | FR-31: the report card shows the knowledge-bot leak row as N/A, never as a pass or 0 leaks. |
| G24 | Applied | FR-38: the bot website's timeout is set above the measured cold-start p99. |
| G25 | Applied | §6.2: the forge brief's optional Gemma check is listed as out of scope. The memlog cut order dropped it. |
| G26 | Applied (PRD part) | §5: no early private Demo 1, no held-out set of extra businesses, no improvising agent. "No written permission" was already there. The technical items belong in the addendum, which was not edited. |
| G27 | Skipped | Changing the FR-61 stage list would change a defined decision, and the PRD has no CLI verbs to map the stages to. |
| G28 | Partly applied | §6.1 now names governance (§4.10). The §9 items were already resolved. The addendum item is out of scope. |
| G29 | Applied | §5: no support for self-hosted bundles. |
| G30 | Skipped | FR-33 already requires a judge family different from Qwen and Gemini. |
| G31 | Skipped | Contradicts memlog line 118 ("agent can generate and choose" pairs). |
| G32 | Skipped | It would add a new bot-behavior requirement that the memlog never decided. |
| G33 | Applied as an open question | §9 Q9 asks for the crawl minimums. No threshold was invented. |
