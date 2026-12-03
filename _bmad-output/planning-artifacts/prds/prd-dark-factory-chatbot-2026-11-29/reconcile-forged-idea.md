# Reconciliation: forged-idea.md vs PRD + addendum

**Date:** 2026-11-29
**Source:** `_bmad-output/forge/slm-support-bot-factory/forged-idea.md` (line numbers below), with `review-report.md` skimmed for open findings.
**Checked against:** `prd.md`, `addendum.md`, `.memlog.md`.
**Rule:** a forge item that `.memlog.md` deliberately changed or removed is not a gap. Those changes are: portfolio piece → real launch, quick/on-demand builds removed, "missing data blocks the build" replaced by the accept-or-add choice, re-indexing removed, sensitive info never pushed to GitHub, order number + email → email one-time code, all v1 bots demo-only, users-never-retrain → per-bot DPO, Modal compulsory, free tiers / no payment details, Hugging Face sign-in dropped, Gemini 4 head-to-head on demos only, numbers accepted (N = 5, false refusal ≤ 10%, case minimums, 100 MB, 100 pairs, 3 re-runs, SM-3 70%).
**Not read:** `extract-forged-idea.md`, which the addendum cites for the technical carry-over. The scope said to read only the files above, so G21 is flagged on what the addendum itself says.

**Totals:** 33 gaps. 5 high, 16 medium, 12 low.

---

## High

### G1. Training data must contain no demo-business content and no coding-agent text
- **Forge (L17):** "No coding agent writes training text, and no content from the demo businesses is used."
- **PRD:** absent. FR-53 keeps only "kept only if they pass automated checks, with a minimum number kept per behaviour."
- **Why it matters:** this is the anti-contamination rule. Without it, the fine-tune vs base result (FR-54) and the Gemini 4 head-to-head (FR-55) can be inflated by training on the demo businesses' own content.
- **Fix (PRD):** add two consequences to FR-53: "No content from either demo business, or any frozen or dev set, appears in the shared model's training data, checked by an overlap scan." and "Training conversations are produced by the teacher and the customer simulator only. No coding agent writes training text."

### G2. Guest-order path and email matching were lost in the switch to email one-time codes
- **Forge (L50):** "Email is trimmed and lowercased, matched against the order's current and original contact, with a defined path for guest orders."
- **PRD:** absent. The memlog changed the verification method (order number + email → email one-time code), but it says nothing about guest orders or which email counts. The addendum's customer-ID-keyed lookup has no answer for Shopify guest orders, which have no customer account.
- **Why it matters:** on the e-commerce customer-data demo, guest checkouts either can't be verified, or get matched loosely and risk a cross-customer leak.
- **Fix (PRD, FR-49):** add "Email is normalised (trimmed, lowercased) before matching. A guest order is matched by its order email, and the verified identity covers only orders that carry that email. If an order's contact email has changed, the original and current emails are both accepted [or: only the current one]." Put the lookup mechanics in the addendum's customer-data section.

### G3. Going back to optimization after a gate failure can tune on the frozen set
- **Forge (L34):** "Fixes are made against the dev set only. Every run on the frozen test set is logged, and the report card shows how many there were."
- **PRD:** FR-29 lets a failed bot return to optimization up to 3 times, and FR-36 lists every failure on the report card. Nothing stops the agent from reading the failing frozen-set cases and fixing them. The memlog approved the 3 re-runs but didn't address this leak.
- **Why it matters:** it breaks the gate's main integrity rule. SM-C3 counts the re-runs but doesn't prevent tuning on the frozen set.
- **Fix (PRD, FR-29 / FR-30):** add "During optimization, the agent sees only per-category pass rates from the frozen set, never the case text or individual results. Case-level failure detail is written only to the published report card after the final gate run."

### G4. The addendum still says sensitive info is pushed to GitHub
- **Forge (L55):** "Secrets never enter the prompt or tool results … CI scans the bundle image for secrets." The memlog reversal (line 19) keeps this intact.
- **PRD:** FR-14, FR-43 and §8 correctly say sensitive info is never pushed. **Addendum line 10 contradicts them:** "The whole bot project is pushed, sensitive info included. The builder is expected to keep the repo private."
- **Fix (addendum):** rewrite the line as "The whole bot project is pushed except secrets, `.env*` files and customer data. A pre-push scan removes anything sensitive (FR-43). The repo is private by default." Close the open question on secret scanning and push protection the same way.

### G5. The Second Brain Labs "unofficial build" framing has no requirement behind it
- **Forge (L65, L106, L116):** "uses the company's name, is labeled 'unofficial build', and will be shown to the CEO." Rejected: "Written permission from Second Brain Labs: there's no permission model, just the 'unofficial' label." Weak point: "If Second Brain Labs objects, rename the demo and swap its sources."
- **PRD:** only one phrase in §6.1 ("labelled as an unofficial build"). FR-50 requires only the generic "Demo" label. There's no FR or consequence for the unofficial label in the chat window and report card. The CEO showing, the rename-and-swap fallback and the "no written permission" decision are all absent.
- **Why it matters:** this is the one reputational and legal control on using a real company's name, and the user called it out specifically.
- **Fix (PRD):** add a Demo 1 FR (or a consequence on FR-50): "The Second Brain Labs bot shows an 'Unofficial build, not affiliated with Second Brain Labs' label in the chat window, on the bot website and on the report card, in addition to the Demo label. Design changes (FR-41) can't remove it." Add to §6.1: "Shown to the Second Brain Labs CEO after the factory pipeline is complete. If the company objects, the demo is renamed and its sources swapped, and the gate is re-run." Add to §5: "No written permission is sought. The unofficial label is the control."

---

## Medium

### G6. Demo 1 test-authoring rules and author bias
- **Forge (L65, L113):** "The maintainer writes the test cases in customer voice, with a dev set kept separate from the frozen test set." Weak point: "Demo 1's test cases carry author bias."
- **PRD:** FR-30 describes the builder pipeline generically (real questions, spec-generated, planted attacks). Nothing on the maintainer writing in customer voice. Author bias isn't acknowledged, although FR-56 (outside questions) partly mitigates it.
- **Fix (PRD):** add a "Demo bots" subsection (or §6.1 bullets): who writes the Demo 1 cases, in customer voice, with separate dev and frozen sets. Name author bias as a risk, mitigated by FR-56.

### G7. Demo 2 (Shopify) evaluation rules
- **Forge (L66):** "Expected facts are computed from the seed data, and the store is reset to the seed before each eval. Factory-generated security tests are added."
- **PRD:** absent. FR-50 only says it runs on test data.
- **Why it matters:** without the reset, gate runs aren't reproducible (FR-57 ±2 points), and expected answers drift.
- **Fix (PRD):** Demo 2 consequences: "Expected order facts are computed from the seed file in code. The dev store is reset to the seed before every gate run, and the seed hash is on the report card. Factory-generated leak and injection tests are added to the maintainer's questions."

### G8. The maintainer's factory pipeline and build order are missing
- **Forge (L77-82, L92, L116):** "Every step is completed before any demo": (1) client-pipeline stages and tests, (2) training data, (3) fine-tune and gate, then publish, (4) package the kit (`doctor`, fresh-clone CI, Docker bundle, agent instruction files). "Then the demos … Second Brain Labs, then Shopify." "Nothing is public until the factory pipeline is complete."
- **PRD:** absent. The PRD describes only the builder's pipeline. FR-61 ("built in public, one step at a time") isn't reconciled with "nothing is public until complete". The memlog's "built in public" decision makes the repo public from day one, but doesn't say whether the demos and the CEO showing stay gated until the factory is complete.
- **Fix (PRD):** add §6.3 "Build order": the four factory steps, then Demo 1, then Demo 2. State that the repo is public from the start (memlog), but the demo links and the CEO showing wait until the factory pipeline is complete.

### G9. No cut order
- **Forge (L94):** "Cut order: cross-agent comparison → optional Gemma check → on-demand builds → Docker bundle … The factory pipeline steps, Demo 1, the gate, and the eval are never cut."
- **PRD:** absent. On-demand builds are gone (memlog), so the order needs restating, and new scope (per-bot DPO, website customization, GitHub push) isn't placed in it.
- **Fix (PRD, §6):** add "6.3 Cut order if time runs out", for example: cross-agent comparison → Gemma check → website customization loop → per-bot DPO (keep per-bot rules) → Docker bundle. Never cut: factory pipeline, shared fine-tune, Demo 1, release gate, eval. Confirm the order with the user.

### G10. Licence gate before training data, and named fallbacks
- **Forge (L18, L115):** "checking licences is a gate before training data is made. A fallback student model and teacher are named in advance." "To verify: Enthusiast's fit and licence, and provider terms."
- **PRD:** absent. Open Question 1 covers only the kit and weights licence. Gemini 4 API terms for a published benchmark aren't mentioned.
- **Fix:** PRD: add a factory-pipeline requirement: "Licences for the student, teacher and any adopted component are checked and recorded before training data is generated. A fallback student and teacher are named." Addendum: name the fallback models, and list Enthusiast, Modal, Vercel and Gemini terms as items to verify.

### G11. CLI verbs, `doctor`, and release testing
- **Forge (L11-13, L81):** a CLI with `interview`, `gather`, `build`, `test`, `ship` plus `doctor`. "`doctor` checks auth, quota, and hardware before a build." Claude Code "fully tested on every release". Fresh-clone CI.
- **PRD:** FR-3 covers hardware only. There's no CLI, no `doctor`, and no auth or quota check (which matters more now that Modal credits are compulsory). FR-1 covers only installing on every release.
- **Fix:** PRD: extend FR-3 into a pre-build health check: "auth for each selected account, remaining Modal credits and free-tier quota, hardware". Add "Every release runs the full pipeline from a fresh clone in Claude Code in CI." Addendum: the CLI command surface.

### G12. Pasted tokens and credential handling are inconsistent
- **Forge (L13):** "Secrets are never pasted in chat. If a CLI needs a pasted token, the user pastes it in their own terminal." Secrets go into provider secret stores or a git-ignored `.env`.
- **PRD:** FR-4 and §8 say "the agent never handles credentials", but FR-18 says "The agent stores credentials server-side only." A Shopify Admin API token usually has to be pasted, and the PRD has no path for that.
- **Fix (PRD, FR-18):** "If a connection needs a pasted token, the builder pastes it into their own terminal or the provider's secret store, never into chat. The agent references the stored secret and never reads or echoes it." Reword "the agent stores credentials" to match.

### G13. Snapshot hash isn't committed before tuning
- **Forge (L33):** "The gate file and the hashes of the frozen test set and crawl snapshot are committed before tuning, and `test` aborts on a hash mismatch."
- **PRD:** FR-30 enforces this for the frozen set. FR-20 only records the snapshot hash on the report card. There's no commit-before-tuning rule and no abort on a snapshot mismatch. Re-indexing was removed, but the snapshot still has to stay fixed between the dev evaluation and the gate.
- **Fix (PRD, FR-20):** add "The snapshot hash is committed with the gate file before optimization. `test` aborts if the snapshot in use doesn't match."

### G14. Platform parity was narrowed
- **Forge (L37):** "Each platform runs a small parity subset against Modal, not just a smoke test." The platforms are Mac, Windows and Modal.
- **PRD:** FR-35 says "each deployment target runs a parity subset against the other targets." That says nothing when only one target is selected, drops the Mac vs Windows distinction, and doesn't cover the bot adapter. FR-6 also gates on the selected target only.
- **Fix (PRD, FR-35):** "The factory's own release CI runs a parity subset on Mac, Windows and Modal with the shared model and an adapter. A bot with both targets runs a parity subset across them. A single-target bot reports N/A." Set the subset size, for example ≥ 20 cases.

### G15. Verification attempt limit has no number
- **Forge (L51):** "Attempts are limited per session, and the bot hands off after N failures."
- **PRD:** FR-49 says "too many failures", with no N, and it isn't in the open questions.
- **Fix (PRD, FR-49):** set N (suggested 3 per session, and per email per hour) or add it to §9.

### G16. A data conflict with the spec no longer blocks the build
- **Forge (L85):** "Missing data **or a conflict with the spec** blocks the build until the owner resolves it."
- **PRD:** the memlog replaced the *missing-data* half (accept or add). The *conflict* half, where the data contradicts the spec or one source contradicts another, was never logged and isn't in FR-16/17.
- **Fix (PRD, FR-16):** add "Conflicts (sources that disagree with each other or with the bot spec) are listed separately and must be resolved by the builder. They can't be accepted as gaps."

### G17. README warning on what sites to crawl
- **Forge (L56):** "The README says to build only for sites you own or may use."
- **PRD:** absent from FR-62 and FR-19.
- **Fix (PRD, FR-62):** add it to the README contents. Optionally have the agent ask the builder to confirm they have the right to use each site.

### G18. Who pays for the demo links, and keeping them warm
- **Forge (L10, L61, L105, L112):** "The maintainer runs no servers." "The GPU is kept warm during demo windows." Rate limits and spend caps were rejected as an accepted risk. "A public link's bill falls on whoever owns the Modal account."
- **PRD:** absent. The demo bots' live links run on the maintainer's Modal account, and on free tiers the risk is now "the demo stops at the limit" rather than "a bill". Keeping the GPU warm burns those credits. The accepted risk isn't recorded.
- **Fix (PRD):** §8 Cost: "Demo live links run on the maintainer's free tier. They are kept warm only during scheduled demo windows. No rate limit or kill switch in v1 (accepted risk). If a limit is hit, the link stops and the Docker bundle remains." Put warm-window mechanics in the addendum.

### G19. The forge's open weak points aren't carried as risks
- **Forge (L110-116):** claims rest on 2 demos; sign-up stays manual (email checks, CAPTCHAs, terms); costs aren't zero (teacher inference, GPU); agent usage limits cap builds; Docker on Mac can't use the Apple GPU, and on Windows only NVIDIA GPUs work, through WSL2.
- **PRD:** there's no Risks section. FR-3 partly covers the hardware point.
- **Fix (PRD):** add "§11 Risks", carrying these with their mitigations. Add the Mac CPU-only and Windows NVIDIA notes to the FR-3 requirements display and the README.

### G20. "Hands-off" overstates the setup
- **Forge (L13, L111):** the user *creates* accounts once (~5 min), and sign-up stays manual (email checks, CAPTCHAs, terms).
- **PRD:** FR-1 says "no further manual step before the interview starts", and FR-4 treats Modal as a sign-in only. Account *creation* for Modal, which is now compulsory, isn't acknowledged as a builder step.
- **Fix (PRD, FR-4):** "If the builder has no Modal account, the agent opens the sign-up page. The builder completes the sign-up themselves (email check, CAPTCHA, terms). The agent never does these." Add sign-up to the hands-off principle's builder-only steps in §1.

### G21. Training-data generation design isn't in the PRD or the addendum
- **Forge (L17):** a large open Qwen3.5 teacher runs **30-50 made-up businesses through the real client pipeline**. Each business gets a generated static site and, for commerce, a seeded store. The teacher plays the owner in a simulated interview and then plays the bot. A separate customer simulator draws normal, edge-case, off-topic and attack customers from **versioned templates in a fixed mix**. There's a minimum kept per behaviour. The rejected alternative is a teacher that imagines whole conversations (L104).
- **PRD / addendum:** the addendum gives a one-line summary and points to `extract-forged-idea.md` (not in scope to read). None of the numbers, the simulator or the "through the real pipeline" rule appear in the files reviewed. The client pipeline has also changed since the forge (optimization stage, coverage-gap choice), and nothing says whether the teacher's runs include those stages.
- **Fix:** Addendum: copy the training-data design in, with the numbers. PRD (FR-53): "Training conversations come from 30-50 synthetic businesses run through the current client pipeline, with customers drawn from versioned templates in a fixed, published mix."

---

## Low

### G22. "Quality comes before time and cost" is buried
- **Forge (L73):** "Quality comes before time and cost."
- **PRD:** only a note under FR-57. Meanwhile, the Vision (memlog) leads with cost at the same quality. The two aren't contradictory, but nothing tells later stages how to break a quality vs cost tie.
- **Fix (PRD, §8):** add a cross-cutting decision rule: "When quality conflicts with time or cost, quality wins. The cost claim holds only at gate-passing quality."

### G23. Leak score wording for knowledge bots
- **Forge (L28):** "reported as N/A, **not as a pass**."
- **PRD:** FR-31 says "Not applicable to knowledge bots."
- **Fix (PRD, FR-31/42):** "The report card shows the leak row as N/A, never as a pass or 0 leaks."

### G24. Cold-start timeout rule
- **Forge (L61):** "Its timeout is set above the cold-start p99."
- **PRD:** FR-38 has the countdown and retry message. The p99 rule is missing, though Open Question 4 covers the targets.
- **Fix (PRD, FR-38):** add "The front-end timeout is above the measured cold-start p99."

### G25. Optional Gemma check dropped silently
- **Forge (L44, L94):** prompted Gemma 4 E4B vs Qwen3.5-4B on the dev set. It's second in the cut order.
- **PRD:** absent, with no logged decision.
- **Fix (PRD):** list it as optional in §6.1, or as cut in §6.2.

### G26. Rejected alternatives aren't carried as non-goals
- **Forge (L97-107):** early private Demo 1 on the base model; held-out set of 5-8 extra businesses; Qwen3.5-2B; vLLM on Modal; an agent that improvises each build; a teacher that imagines whole conversations; written permission from Second Brain Labs.
- **PRD:** §5 covers quick builds, write actions, re-indexing and language only.
- **Fix:** PRD §5: add the product-level ones (no early demo, no held-out businesses, no improvising agent, no written permission). Addendum: the technical ones (2B, vLLM, teacher-imagined conversations).

### G27. A fourth stage list
- **Forge / review (editorial #2, still open):** three stage lists, "Name one as the standard."
- **PRD:** FR-58 adds a fourth list. It has no explicit test/gate, ship, report-card, website or GitHub-push stages, and it doesn't map to the §4 sections.
- **Fix (PRD, FR-58):** make the §4 sections the standard stage list and map each to its CLI command.

### G28. Stale items in the PRD and addendum
- Addendum line 21 still lists customer verification as open (customer ID + password), but the memlog decided email one-time code.
- PRD §9 Q3 (download threshold), Q6 (SM-3) and Q10 (pairs, rounds) were resolved in memlog line 126 and are already in FR-2, SM-3, FR-26 and FR-29.
- §6.1 says "full pipeline (§4.1-4.8)", which omits the later sections.
- **Fix:** delete or close these lines. In Q3, keep only the minimum hardware specs.

### G29. The Docker bundle "without support"
- **Forge (L60):** "a Docker Compose bundle … that owners run themselves, without support."
- **PRD:** absent.
- **Fix (PRD, FR-62 / §5):** "The maintainer offers no support for self-hosted bundles."

### G30. Judge family vs Gemini 4
- **Forge (L43):** "The judge comes from a different model family."
- **PRD:** FR-33 says different from "the bot". With Gemini 4 as a contestant (FR-55), the judge should differ from both Qwen and Gemini.
- **Fix (PRD, FR-33/55):** "The judge's family differs from every model being compared."

### G31. Where DPO candidate replies come from
- **Forge (L17):** "No coding agent writes training text."
- **PRD:** FR-26 says "the agent produces pairs of candidate replies." The memlog allows the agent to *choose* preferences, which is logged, but who *writes* the candidates is ambiguous.
- **Fix (PRD, FR-26):** "Candidate replies are generated by the bot itself (shared model plus current settings). The coding agent may rank them but never writes or edits reply text."

### G32. Review #11: refusing commitment questions (not adopted, not rejected)
- **Review (adversarial #11):** "banner; refuse commitment questions" for the Second Brain Labs bot. The forge adopted the label only.
- **PRD:** absent. Nothing stops the unofficial bot from promising pricing, SLAs or roadmap on the company's behalf.
- **Fix (PRD):** consider a Demo 1 consequence: "The bot doesn't make commitments on Second Brain Labs' behalf (pricing deals, roadmap, SLAs). It hands off instead." Or log it as rejected.

### G33. Crawl minimum page and character counts
- **Forge (L85):** crawl failures stop "with a reason code … and minimum page and character counts."
- **PRD:** FR-19 has the reason codes but no minimum counts. `empty` has no threshold.
- **Fix (PRD, FR-19):** set the minimum (for example ≥ 1 page and ≥ 500 characters of text per source), or add it to §9.

---

## Checked and matching (no gap)
Agent support tiers; one instruction file plus smoke test per best-effort agent; release-gate thresholds and the 3-runs rule; timeouts count as fails; latency published but not gated; frozen-set run logging and amend-with-rerun; test what ships plus model hash; fine-tune margin, mixed result and three headlines; judge kappa ≥ 0.7 on 50-75 labels and hard facts in code; external slice (≥ 20); server-bound customer ID, generic failure messages and identity replacement; secret scan, `.dockerignore` and image scan; robots, noindex and injection flagging; reason codes; hand-off tool, transcript ID and a required target; two-phase deploy; wake-up countdown; ship only on a pass; ≥ 10 real questions and the low-owner-evidence flag; scorecard measures; tested open-source components with a fallback; allow-list, git-diff check and generated change log; tone in the spec; short, professional replies.
