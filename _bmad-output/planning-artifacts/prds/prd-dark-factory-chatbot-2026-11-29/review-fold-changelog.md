# Review Fold Changelog: `review-bmad-review.md` → `prd.md`, `addendum.md`

Date: 2026-11-29. The user approved folding in every finding, with one override: Modal stays the recommended compute provider, and the PRD keeps its $30-of-free-credits mention in FR-4, the §4.1 description, and the Glossary "Compute provider" entry. Elsewhere, requirements that apply to any provider say "compute provider".

**New FRs:** FR-67 Optimization is compulsory (§4.5), FR-68 One compute-credit budget (§4.5), FR-69 Restart after the re-run limit (§4.5), FR-70 Abuse protection on live builds (§4.7), FR-71 Transcript access and retention (§4.8), FR-72 Apache 2.0 license (§4.11). No existing FR was renumbered. FR-13 moved to §4.10 and keeps its ID.

**Section changes:** §6.2 merged into §5 (with a new §5.1 "Changed from the forge brief"); old §6.3 and §6.4 are now §6.2 and §6.3, and their references are updated.

**New `[ASSUMPTION]` items:** 18 (21 in §11 in total, including the 3 that were already open).

## Adversarial (24): 24 applied, 0 skipped

| # | Finding | Where | Status |
|---|---|---|---|
| 1 | Frozen-set authorship | FR-30: separate agent process, no shared context, memory, or files; isolation record on the report card | Applied |
| 2 | 3 runs vs pinned seed | FR-31: 3 different pinned seeds at a stated non-zero temperature | Applied (temperature 0.3 tagged) |
| 3 | Threshold vs margin of error | FR-31: point estimate, plus a pass-count column at minimum sizes | Applied |
| 4 | Per-bot rules as an escape hatch | FR-25 sandbox consequence; FR-62 reference; addendum note | Applied |
| 5 | Relabel rules | FR-30: builder (or maintainer for demo bots) approves with a reason; FR-29: relabel between runs counts as a re-run | Applied |
| 6 | Restart path after 3 re-runs | New FR-69 | Applied |
| 7 | Accepted-gap cap | FR-17 cap; FR-32: gap questions don't count toward the "I don't know" minimum | Applied (30% tagged) |
| 8 | Shopify data must be a fingerprinted seed | FR-50 | Applied |
| 9 | Demo-mode verification is just knowing the email | FR-49, FR-32, FR-66 | Applied |
| 10 | Refund delivery mechanism | FR-48: pre-filled email the customer sends; needs an email hand-off target; deduplicated | Applied |
| 11 | GitHub history rewrite and scope | FR-43: builder confirms rewrites and force-pushes; mandatory rotation; one-time creation permission, then repo-only access; FR-14 exception | Applied |
| 12 | Credit budget | New FR-68; FR-27 reworded to the credit cap; FR-3 aligned | Applied (hosting share tagged) |
| 13 | Cost comparison basis | FR-55: live-build hosting row, local cost method, fallback basis if the bundle is cut; §6.2 cut 3 | Applied (2 tagged) |
| 14 | SM-2 vs FR-55 | SM-2 rewritten: confidence-interval test, six measures, one-fifth target | Applied |
| 15 | Fine-tune retrain loop with no stop | FR-54: sealed final split used once, cycle count on the scorecard, cap with a decision point | Applied (cap and decision tagged, pending the user) |
| 16 | Adapter keep rule and dev-set size | FR-28 margin and no FR-31 measure worse; FR-24 dev-set and holdout minimums | Applied (2 tagged) |
| 17 | Abuse protection default vs §8 | New FR-70 (on by default, demo bots included); §8 demo hosting fixed | Applied (defaults tagged) |
| 18 | Local bundle credentials | FR-37 first-run prompt; addendum note | Applied |
| 19 | Transcript access | New FR-71; FR-47 trimmed to a pointer | Applied |
| 20 | Partial live deploy | FR-38: roll back, with no billable leftover | Applied |
| 21 | Download before target selection | FR-2: disk check before download; pause for live-only or failed `doctor` | Applied |
| 22 | FR-61 stage list | FR-61 table matching §4 one to one, with definitions of done and the gate → optimization loop | Applied |
| 23 | "Same quality" overclaim | §1: claim limited to the demo bots | Applied |
| 24 | Personal-data scan action | FR-20: redact and list; builder can keep business contacts | Applied |

## Edge-Case Hunter (49): 47 applied, 2 applied in part

| # | Finding (`prd.md` lines in the review) | Where | Status |
|---|---|---|---|
| 1 | Download keeps failing or is unfinished | FR-2 retry cap; build waits for the download | Applied (3 retries tagged) |
| 2 | Disk check before download | FR-2 | Applied |
| 3 | `doctor` credit check vs DPO-not-run | FR-3 | Applied |
| 4 | No selectable target | FR-6: explain, then pause or exit | Applied |
| 5 | Alternative provider paths | FR-4; "compute provider" in FR-3, FR-6, FR-38, FR-42, §8, §10 | Applied (CI coverage tagged) |
| 6 | Disclosure before the Modal sign-in | FR-5: before the first live-build sign-in | Applied |
| 7 | Interview loops on "I don't know" | FR-8 reformulation cap | Applied (3 tries tagged) |
| 8 | Invalid hand-off target | FR-10 | Applied |
| 9 | Pause during external jobs | FR-13 | Applied |
| 10 | Resume after expired sessions | FR-13: rerun `doctor` and the hash checks | Applied |
| 11 | Conflict fixable only by a spec change | FR-16: revise-spec path for conflicts | Applied (to conflicts only; FR-17 keeps the two logged gap options) |
| 12 | Too many accepted gaps | FR-17 | Applied |
| 13 | Partial crawl | FR-19: per-page codes, caps, success ratio | Applied (tagged) |
| 14 | Instruction-like crawl text | FR-19: left out by default; builder can keep it; recorded | Applied |
| 15 | Personal-data hits in sources and pairs | FR-20, FR-26: test records allowed | Applied |
| 16 | Retrieval tuning vs snapshot hash | FR-20: content hash separate from settings hash | Applied |
| 17 | Secret-pattern false positive in sources | FR-22 | Applied |
| 18 | Dev set too small | FR-24 | Applied (tagged) |
| 19 | Pair-sample review | FR-26: min(10, agent pairs); disagreement rule | Applied (20% tagged) |
| 20 | Paid credits vs "never beyond free" | FR-27, FR-68: builder-approved credit cap | Applied |
| 21 | DPO job fails or overruns | FR-27: spend capped at the estimate; one retry; then pause | **In part.** The proposed "fall back to rules-only with a DPO-failed flag" was skipped because it would add a second no-DPO path, which conflicts with the memlog (DPO is compulsory except on a credit shortfall). Out-of-credit failures use the shortfall path. |
| 22 | DPO eats gate and hosting credits | FR-68: reserved before DPO | Applied |
| 23 | Adapter hurts another metric | FR-28 | Applied |
| 24 | Frozen-set contamination | FR-30 | Applied (cumulative count kept, not reset, to match adversarial 6) |
| 25 | Restart after 3 re-runs | FR-69 | Applied |
| 26 | Aborted gate runs | FR-29 | Applied |
| 27 | Mislabel after the final run or the limit | FR-30, FR-62 | **In part.** "Outside the run count" was replaced by the adversarial rule (a relabel between runs counts as a re-run), as the caller directed. The diff-check exemption for frozen-set files is applied in FR-62. |
| 28 | Sealed confirmation set fails | FR-30 | Applied (launch rule tagged) |
| 29 | Both targets selected | FR-35, FR-36, FR-6 | Applied |
| 30 | Per-case timeouts | FR-31 | Applied (tagged) |
| 31 | Kappa per category | FR-33: 0.7 needed in every category | Applied |
| 32 | Parity pass criterion | FR-35 | Applied (tagged) |
| 33 | Modal deploy fails | FR-38 | Applied |
| 34 | Builder declines abuse protection | FR-70: off only after explicit confirmation and a warning | Applied |
| 35 | Zero targets at ship | FR-36, FR-40 | Applied |
| 36 | Skip website after a gate on the compute provider only | FR-40: gate the local target first | Applied |
| 37 | History rewrite orphans the gate baseline | FR-43; addendum note | Applied |
| 38 | Repo name taken or creation fails | FR-43 | Applied |
| 39 | Refund with a link hand-off | FR-48: needs an email hand-off target | Applied |
| 40 | Duplicate refunds | FR-48 | Applied |
| 41 | Email matches several customers | FR-49: no binding, hand off | Applied |
| 42 | New verification fails partway | FR-49: identity dropped at the start | Applied |
| 43 | Session idle and shared device | FR-49 TTL and idle timeout | Applied (tagged) |
| 44 | SaaS dataset updated | FR-50: re-seed, re-fingerprint, re-gate | Applied |
| 45 | Fine-tune never reaches the lift | FR-54 | Applied (tagged) |
| 46 | Bundle cut removes the cost basis | FR-55, §6.2 | Applied (tagged) |
| 47 | Stage list lacks gate, ship, push, and the loop | FR-61 | Applied |
| 48 | Pipeline-owned outputs vs the diff check | FR-62 | Applied |
| 49 | Sign-out on every end state | FR-63, FR-14 | Applied |

## Editorial Structure (23 rows): 20 applied, 1 skipped, 2 preserved

| # | Recommendation | Status |
|---|---|---|
| 1 | §4 pipeline overview (~60 words) mapping groups to stages | Applied (flow line under §4) |
| 2 | Condense §4.x descriptions to 1–2 sentences | Applied |
| 3 | Modal / $30 stated 7 times | Applied with the user override: kept in FR-4, the §4.1 description, and the Glossary; "compute provider" elsewhere; "Modal" kept where Modal itself is meant (release CI in FR-1 and FR-35, Modal-specific assumptions, OQ 7) |
| 4 | Merge §6.2 into §5 | Applied; §6 subsections renumbered 6.1–6.3 and references fixed |
| 5 | Abuse protection out of FR-39 | Applied as FR-70 |
| 6 | FR-29 isolation consequences into FR-30 | Applied |
| 7 | FR-24 consequences | Applied: compulsory rule is FR-67; the no-shared-cases rule merged into FR-30 |
| 8 | Target choice in FR-14; FR-6 as the blocking check | Applied |
| 9 | FR-13 to §4.10 | Applied (ID kept) |
| 10 | FR-42 as a field table | Applied (includes the new fields) |
| 11 | FR-55 cost target into the statement | Applied; SM-2 references it |
| 12 | License paragraph to its own FR; cut the competitor line | Applied as FR-72 |
| 13 | Glossary definitions only | Applied; "Compute provider" keeps the Modal and $30 mention per the override; the three demo terms kept |
| 14 | §5 production-ready and real-code bullets | Condensed into one |
| 15 | §8 restatement bullets | Condensed to pointers; the four content bullets kept |
| 16 | OQ 7 and §11 duplication | Applied (OQ 7 points to §11) |
| 17 | Hugging Face assumption into FR-1 | Applied |
| 18 | QUESTION: split §4 into builder pipeline vs maintainer obligations | Applied as a one-sentence note under §4 |
| 19 | QUESTION: group the forge-change non-goals | Applied as §5.1 |
| 20 | QUESTION: move FR-53 and FR-33 method detail to the addendum | **Skipped** at the user's direction; kept as requirements |
| 21 | SM-3 gap note in §7 | Applied |
| 22 | PRESERVE §10 Risks | Kept as is (pointers updated) |
| 23 | PRESERVE §0, §1 paragraph 3, and §11 | Kept (§11 rebuilt) |
| Minor | FR-31's run-time estimate | Applied: moved to FR-35. The second unexpanded minor fix was skipped because it wasn't specified. |

## Editorial Prose (29 + 6 minor): 35 applied

All 29 rows were applied: "compute provider" wording; "a shareable link, a local Docker bundle, or both" and the §5 bundle wording; DPO spelled out in the Glossary and PII in FR-26; the 4B base model defined in FR-54 (FR-27's assumption now says "the shared model"); the Qwen gloss in FR-33; "minimum of 10 real questions"; "the fixed code `0000`"; Windows GPU wording; "the provider runs" in FR-4; FR-4 parallelism; "set that fixes"; "correct-and-grounded score"; the § prefix on section references; a new "Gate file" Glossary entry and "client pipeline" changed to "pipeline"; FR-58 word order; "fails the check"; the FR-9 sentence; the Glossary bot-type and hand-off entries; the §1 garden path and "before that"; the §6.1 Shopify sentence; "Fallback:" labels in §6.2; "No written permission sought"; "capped at 10%"; "each selected target" in FR-6; "detect a 5-point difference" and the "paired" gloss; US spelling "license"; and serial commas throughout.

The 6 minor fixes were also applied: numerals used for run counts ("3 runs"); §2.2 now lists businesses and teams only; FR-16 "a case where"; FR-48 "the order facts that show each policy condition is met"; FR-30 defines external injection cases; and FR-29's "below" pointer was replaced by "up to 3 more times (the re-run limit)".

## Addendum changes
- New "Notes for architecture" section, holding the mechanism detail for the new consequences.
- Stale references fixed: GitHub auth is Open Question 6; deferred items are Open Questions 1, 2, 3, and 5; credits point to §11 via Open Question 7.
- The license item is closed (Apache 2.0, FR-72).
- Modal-specific wording generalized where any provider applies.
- Training businesses described as built by hand by the maintainer (matches FR-53 and the memlog).
- US spelling ("license", "behavior") and serial commas applied.

## Memlog conflicts
- Edge 21: the DPO-failed rules-only fallback was not added (DPO is compulsory except on a credit shortfall).
- Edge 11: the gap decision keeps the two logged options. The spec-revision path was added for conflicts only.
- No other finding conflicted. Abuse protection on by default keeps D9: the builder is still asked at website design and can change the limits or, after confirming, turn them off. Bots now send nothing themselves (the customer sends the refund email), which is consistent with read-only access.
