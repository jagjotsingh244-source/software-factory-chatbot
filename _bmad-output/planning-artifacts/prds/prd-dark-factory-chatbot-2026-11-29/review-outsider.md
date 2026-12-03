---
title: "Outsider Review: SLM Support-Bot Factory PRD"
reviewed: prd.md, addendum.md, .memlog.md (2026-11-29)
created: 2026-11-29
---

# Outsider Review: SLM Support-Bot Factory PRD

Two outsider perspectives on the PRD. The review treats decisions recorded in `.memlog.md` as deliberate. For example, it does not argue against "all v1 bots are demo-only"; it asks whether that decision is presented honestly and consistently. Third-party facts flagged "verify" (Modal, Vercel, Docker and coding-agent plan terms) are based on general knowledge and must be checked against current terms during architecture.

## Verdicts

- **Perspective A (outside builder):** A solo developer could probably get through the pipeline with patience. A non-technical business owner would likely get stuck before the gate. The blockers are prerequisites outside the "one click", a compulsory Modal account whose credit terms are unverified, a judge model with no stated source or cost, and hours of CPU-bound gate runs that the PRD never mentions. The vision copy also promises a working support bot, and v1 doesn't deliver one.
- **Perspective B (hiring manager / senior AI engineer):** The evaluation design would impress a reviewer: pre-registered thresholds, hashed frozen sets, counter-metrics, a three-outcome fine-tune result and "leak tests confirm, binding guarantees". The headline claim, same quality at far lower cost, isn't checkable as specified, though. The cost method is undefined, 100 cases can't resolve a 5-point margin, and the head-to-head fairness rules are missing. The scope is also several person-quarters of work, with the most expensive items marked never-cut.

## Counts by severity

| Severity | A (builder) | B (evaluator) | Total |
|---|---|---|---|
| Critical | 2 | 2 | 4 |
| High | 6 | 4 | 10 |
| Medium | 5 | 5 | 10 |
| Low | 4 | 4 | 8 |
| **Total** | 17 | 15 | 32 |

## Strengths worth keeping (and surfacing in the README)

A senior evaluator would notice these and should be able to find them fast:
- Thresholds fixed and committed before tuning, frozen sets hashed, and every frozen-set run counted (FR-29, FR-30, SM-C3).
- Counter-metrics that block the obvious ways to game the gate: refusing everything, cutting scope, re-running until a pass (SM-C1 to C4).
- The fine-tune outcome is declared in advance with three possible results, including "the fine-tune wasn't needed" (FR-54).
- A server-bound customer ID, with leak tests framed as confirmation rather than proof (FR-32, FR-49).
- Test what ships: the same quantized file and runtime, recorded by hash (FR-35).
- The agent sees only per-category pass rates during optimization, and re-runs are capped at 3 (FR-29).
- Demo-only is stated as a non-goal, with the reasons (§5).
- The memlog itself is evidence of disciplined decision-making, reversals included.

---

## Perspective A: Outside builder

Walkthrough assumed: someone finds the repo, opens Claude Code, runs the install and follows the pipeline. Where the two builder personas differ, the finding says so.

### A1. The judge model has no stated source, cost or calibration owner for builders' bots. **Critical**
- **Section:** FR-33, §8 Cost, FR-31.
- **What's wrong:** Every gate score depends on a judge "from a different model family than the bot", calibrated against 50–75 hand-labelled cases at kappa ≥ 0.7. For a builder's own bot, the PRD doesn't say:
  - which model the judge is;
  - where it runs: a paid API, which would break the §8 "no paid API key" promise; another local download, which adds GBs and CPU time; or the coding agent itself, which would make the judge vary by agent;
  - who hand-labels the 50–75 cases. If it's the builder, that's a large manual step missing from the §1 list of builder steps. If calibration happens once at factory level, the PRD should say so and explain why it transfers to every business.
- **Builder impact:** The builder either hits a surprise API-key prompt or a surprise labelling task, or the gate publishes no numbers ("no gate numbers are published until the scoring rubric is fixed").
- **Fix:** Add an FR that names the judge for builders' bots: its source, its cost ($0 in the default path, or a disclosed cost) and where it runs. State that kappa calibration is done once by the maintainer per factory release on a published labelled set, and add a smaller per-bot spot-check the builder can do in minutes. Add the judge to the FR-2 download disclosure if it's local.

### A2. Compulsory Modal has unverified card terms, no spend cap, shared credits and a dead end when credits run out. **Critical**
- **Section:** FR-4, FR-27, FR-3, FR-6, FR-38, §8 Cost, §9 Q8, §11.
- **What's wrong:** Modal is on 100% of builder paths, including local-only builds, because DPO is compulsory. Four problems stack up:
  1. Whether the free credits need a card on file is still an assumption (§11). If they do, the "no payment details" principle fails for every builder, not just some.
  2. "Never spends beyond the builder's free credits" (FR-27) needs a spend limit on the Modal workspace. Setting one is an account setting the agent shouldn't change, and with a card on file any overrun is billed. It's also unverified that `doctor` can read the remaining credits through an API (FR-3).
  3. One credit pool pays for DPO, for the gate when the target is Modal (FR-6: at least 130–180 cases × 3 runs, plus up to 3 re-runs) and for live hosting (FR-38). A warm GPU uses up a $30 allowance quickly. The PRD never budgets these together.
  4. If credits fall short, the pipeline pauses (FR-27). Optimization is compulsory, and the agent can't upgrade (FR-5), so the builder has no path forward unless they add a card themselves. The PRD doesn't say this.
- **Builder impact:** A non-technical owner signs up for an unfamiliar GPU cloud just to build a bot they planned to run locally, and may end up stuck at DPO.
- **Fix:**
  - Verify Modal's terms before architecture and record the result in the PRD.
  - Add a credit budget table: DPO, gate on Modal and live hosting per day, each as an estimate against the free allowance. Show it at FR-4 sign-in.
  - Define the out-of-credits path explicitly: wait for a monthly refresh if one exists, add credits yourself, or ship on the shared model alone with "DPO skipped: no credits" on the report card.
  - Consider making DPO compulsory to attempt but skippable with a visible flag. That would also remove Modal from the local-only path.

### A3. A paid coding-agent plan is a hidden cost, so "no paid plan" is misleading. **High**
- **Section:** §8 Cost, §1 Vision, FR-1, §10 (usage limits).
- **What's wrong:** §8 says the default path needs "no paid API key or paid plan". Running the factory at all requires a coding agent. Claude Code is the recommended agent and generally needs a paid Claude plan or API billing (verify current terms). The pipeline is also long and token-heavy: interview, crawl, test generation, 100+ preference pairs, website generation and revisions, and up to 3 optimization loops. Plan usage limits may stop it several times (§10 acknowledges this but gives no estimate).
- **Fix:** Reword §8 to say "no paid API key or hosting plan beyond the coding agent you already use". Add an estimated agent-usage budget per build to the README and the FR-2 disclosure. Extend pause and resume (see A8) so that hitting a usage limit never loses work.

### A4. Prerequisites outside the "one click" break FR-1's "no further manual step". **High**
- **Section:** FR-1, FR-3, FR-37, §8 Platforms.
- **What's wrong:** The local target needs Docker Desktop. Windows GPU use also needs WSL2 and NVIDIA drivers. The live build and pushes will likely need the Modal CLI, the Vercel CLI, `git` and `gh`, and probably a Python or Node runtime. None of these is installed by "one action". Docker Desktop's licence also requires a paid subscription for larger companies (verify the thresholds), which is a hidden cost for the "small SaaS teams" and agency personas. A non-technical owner installing WSL2 is a likely point to give up.
- **Fix:** Split FR-1 into "one action installs the kit" and an explicit prerequisites list, checked by `doctor` before the interview, with install links. Add the Docker Desktop licence note to FR-5's disclosures. State which prerequisites the agent may install itself and which the builder must install.

### A5. Customer-data bots can't be used with the builder's real data, and the SaaS variant has no connector. **High**
- **Section:** FR-9, FR-18, FR-50, §9 Q6, addendum "Customer-data access".
- **What's wrong:** A business owner who picks "e-commerce customer-data bot" learns only at the gate (FR-50: "the release gate fails any customer-data bot connected to data that isn't marked as test data") that they can't connect their real store. They first need a Shopify dev store (which usually means a Partner account) seeded with test customers and orders. No FR covers who creates that test data. The SaaS customer-data type is one of the four promised types, but "every SaaS has its own API" (§9 Q6) and there's no defined connection, so that builder has nowhere to go.
- **Fix:**
  - Tell the builder at bot-type selection (FR-9) that customer-data bots run on test data only in v1, before any data gathering.
  - Add an FR for test-data setup: the agent generates a seed file, and for Shopify guides the builder through creating a dev store.
  - For SaaS customer-data bots, define one generic read-only input in v1, such as a JSON or CSV test fixture keyed by customer ID. Otherwise cut the type from v1 and list it as deferred.

### A6. The vision and JTBD promise a working support bot, but every v1 bot is a demo. **High**
- **Section:** §1 Vision, §2.1 Builder JTBD, §2.2 Non-Users, FR-50, FR-65.
- **What's wrong:** The memlog records demo-only as deliberate, and FR-50, FR-65 and §5 handle it honestly. But §1 never says "demo": it says the factory "builds, tests and ships the bot", for "anyone who … can't afford to get it wrong". The builder's JTBD in §2.1 is a production need. §2.2 then excludes "businesses that need a production-ready bot", which is almost everyone holding that JTBD. If README copy is drawn from §1, a business owner will spend hours and only discover at the end that they can't put the bot in front of customers.
- **Fix:** Add one sentence to §1: "In v1, every bot is a labelled demo: it proves the approach on your data, but isn't for live customers yet." Restate the v1 builder JTBD as "see whether a grounded, gated bot works on my documents before I commit". Require FR-65's demo statement to appear above the fold in the README and as the agent's first message after install, before the model download.

### A7. Hours of CPU-bound gate runs aren't disclosed, and pause and resume covers only the interview. **High**
- **Section:** FR-31, FR-32, FR-29, FR-13, FR-60, SM-6, §8 Platforms.
- **What's wrong:** One gate run is at least 130 cases for a knowledge bot or 180 for a customer-data bot, × 3 runs, plus judge calls. Add the dev-set evaluation, DPO candidate generation and up to 3 re-runs. On a Mac, Docker runs the model on CPU only, so this can take hours. The PRD gives no time estimate, SM-6 sets no target, and FR-13 resumes only the interview. A crash, a usage limit or a laptop sleeping mid-gate isn't covered.
- **Fix:** Add an estimated end-to-end time per platform to the FR-3 `doctor` output and the README. Extend FR-13 to every pipeline stage: checkpoints, and resume from the last completed case. Consider letting a Mac builder run the gate natively (with Metal) while still testing the shipped artifact, if FR-35 parity can be kept.

### A8. The allow-list contradicts website generation and code-based guards. **High**
- **Section:** FR-25, FR-39, FR-41, FR-62, §4.10.
- **What's wrong:** FR-62 says the agent may change only settings in one allow-list file, and `test` refuses to run if `git diff` shows changes outside it. But FR-25 has the agent "add code-based rules and guards", and FR-39 and FR-41 have it generate and regenerate a whole website. Both produce code outside a settings file. A builder would hit a `test` refusal, or the agent would have to break governance to continue.
- **Fix:** Define the per-bot writable surface precisely:
  - settings in the allow-list file;
  - guards picked from a factory-provided rule library and set up through config, never as free-form code;
  - the website under a separate path that is excluded from the behaviour diff check but has its own checks (demo label, source display and the "unofficial" label are present, and it calls no endpoint other than the bot API).
  
  State in FR-62 which paths the `git diff` check covers.

### A9. Doctor runs after the target is chosen, and the model downloads before it is. **Medium**
- **Section:** FR-2, FR-3, FR-6, FR-14.
- **What's wrong:** The builder chooses deployment targets during the interview (FR-14). `doctor`, which decides whether local is allowed (FR-6), runs only "before the build stage" (FR-3). The multi-GB model download starts before the first interview question (FR-2), before the builder has said whether they want local at all. A live-only builder, or one whose machine will fail `doctor`, downloads the model for nothing, and a builder who chose local may be told after the interview that they can't have it.
- **Fix:** Run the hardware part of `doctor` right after install, before the interview, and the account checks before the build. Ask about the deployment target first, before the download starts, or say that the local download is only for local and gate runs. Add the model, judge, embedding model and Docker images to one total in the size disclosure.

### A10. Pasted tokens and secret stores are beyond a non-technical owner. **Medium**
- **Section:** FR-18, §1 builder steps.
- **What's wrong:** A Shopify Admin API token has to be created in the Shopify admin, scoped read-only, and pasted "into their own terminal or the provider's secret store". That's a real engineering task, and §1 doesn't list it as a builder step.
- **Fix:** Add it to the §1 builder-step list. Give a plain-language, step-by-step guided flow, with checks of the required read-only scopes, and prefer an OAuth or app-install flow in the agent's browser where the provider offers one.

### A11. Free-tier terms and the live-build lifetime may surprise builders. **Medium**
- **Section:** FR-5, FR-38, §8 Cost and Demo hosting.
- **What's wrong:** Vercel's Hobby tier is generally limited to non-commercial use (verify), so a business's support bot on Hobby may breach its terms even as a demo. Serving a 4B model on a Modal GPU uses credits fast, and cold starts can run to tens of seconds. The FR-5 disclosure covers "limits" but not terms of use, or how long a link will typically stay up.
- **Fix:** Add terms-of-use and expected-lifetime lines to the FR-5 disclosure, for example "about N hours of active chat on free credits". Check Vercel and Modal terms against the bot's business use as part of the FR-59 licence and terms gate.

### A12. The preference-judging burden and compulsory DPO cost time even when the adapter is thrown away. **Medium**
- **Section:** FR-24, FR-26, FR-28.
- **What's wrong:** At least 100 preference pairs per bot is a lot of A/B reading for an owner who chooses to judge, and reviewing the minimum sample of 10 still takes real effort. The dev-set size isn't defined, so it's unclear whether 100 pairs needs several pairs per question. DPO is compulsory even when FR-28 then throws the adapter away. That spends credits and time for no shipped benefit, and the report card should make this visible.
- **Fix:** Define the minimum dev-set size and pairs per question. Give a time estimate for judging. Record "adapter discarded" with its cost on the report card. Consider compulsory attempt but a skippable run (see A2).

### A13. Coding-agent differences and usage budgets are unstated. **Medium**
- **Section:** §3 Coding agent, FR-1, FR-60, §10.
- **What's wrong:** Best-effort agents get "an instruction file and a smoke test", but the builder isn't told what's likely to break on Codex or Antigravity. If the agent chooses preferred replies (FR-26) or acts as a judge, results depend on which agent is used.
- **Fix:** Add a support matrix in the README that says which stages are tested end to end per agent. State that agent-dependent judgments are recorded on the report card with the agent's name and version.

### A14. Mac Docker CPU-only is a self-imposed slowdown, and Linux is absent. **Low**
- **Section:** FR-3, FR-37, §8 Platforms.
- **What's wrong:** A native llama.cpp run on Apple Silicon would use Metal. Docker removes it. Linux, likely common among solo developers, isn't listed.
- **Fix:** State why Docker-only (parity, FR-35) in the PRD, and add Linux as a target or name it out of scope.

### A15. Sign-in and consent timing is ambiguous. **Low**
- **Section:** FR-1, FR-4, FR-5, FR-14, addendum (GitHub).
- **What's wrong:** FR-1 says there's no manual step before the interview, §4.1 places the Modal sign-in in setup, and FR-5 places a disclosure "before the first account sign-in". The addendum puts GitHub consent "at the start of the interview", and FR-14 says "during". The two can be reconciled, but a builder will meet the steps in an order the PRD doesn't pin down.
- **Fix:** Add a short ordered timeline of builder touchpoints to §4.1.

### A16. Crawl failures on JS-heavy site builders have no clear fallback. **Low**
- **Section:** FR-19.
- **What's wrong:** Many small-business sites run on JS-heavy builders. `js_render` failure is reported, but the PRD doesn't say what the builder should do next.
- **Fix:** For each reason code, name a next step: upload PDFs, paste the text, or provide a sitemap.

### A17. The design revision loop is unbounded. **Low**
- **Section:** FR-41.
- **What's wrong:** "Repeats until satisfied" can use up agent usage without limit.
- **Fix:** Show a revision counter and a usage note after N rounds. There's no need for a hard cap.

---

## Perspective B: Hiring manager / senior AI engineer

### B1. The scope is unrealistic for one person, and the cut order protects the most expensive work. **Critical**
- **Section:** §6.1, §6.3, §6.4, whole PRD (65 FRs).
- **What's wrong:** The never-cut list contains:
  - a synthetic-data pipeline running 30–50 synthetic businesses through a large teacher model, with generated sites and seeded stores;
  - a shared fine-tune with its own gate;
  - compulsory per-bot DPO on a third-party GPU cloud;
  - a release gate with a calibrated cross-family judge;
  - two demos, each with 400+ frozen cases;
  - a Gemini head-to-head.

  On top of that sit four bot types, OTP verification, Docker, Modal and Vercel deployment, a website generator, multi-agent support and full-pipeline CI. The cut order (§6.3) removes the cheap items first: the cross-agent comparison, the design loop, then Docker. A reviewer will read this as scope creep that is likely to stall, and an unfinished public repo is worse evidence than a smaller finished one.
- **Fix:**
  - Define a "v1 minimum credible slice": one demo, the shared fine-tune OR the prompted base (whichever FR-54 picks), the gate and the head-to-head. Put DPO, the SaaS customer-data type, the website generator and multi-agent support in a v1.1 milestone.
  - Add rough effort or calendar estimates per §6.4 step, and a dated milestone where the repo is "reviewable" even if incomplete.
  - Reorder the cut list so that per-bot DPO and the SaaS customer-data type can be cut before the head-to-head.

### B2. The cost claim isn't checkable: no cost method, no Gemini tier, no idle GPU cost. **Critical**
- **Section:** §1 Vision ("far less to run"), FR-55, SM-2.
- **What's wrong:** "Costs less to run" and "running cost per 1,000 conversations" are the core value claim (memlog: "cost-at-parity is the core value claim"), and the PRD has no method for them. A senior engineer will ask straight away:
  - Which Gemini 4 tier? A small, cheap tier at API prices can be cheaper per conversation than a serverless GPU at low volume.
  - Does the 4B cost include warm-window idle time, cold starts, the GPU type, and amortized training and teacher cost?
  - At what traffic volume? Self-hosting wins only above some break-even point.
  
  Without these, the table looks chosen to make the factory win.
- **Fix:** Add a cost-method FR:
  - pin the exact Gemini model ID and the pricing date;
  - include a cheap-tier baseline as well as a flagship one;
  - count GPU-seconds including idle and warm time;
  - publish a break-even curve (cost per 1,000 conversations vs monthly volume) for Modal, the local Docker bundle and the Gemini API;
  - state training and teacher cost separately as a one-time amortized figure.
  
  Define "far less" as a number, or drop it from §1.

### B3. 100 cases can't resolve a 5-point margin. **High**
- **Section:** FR-32, FR-54, FR-55, SM-2, SM-4.
- **What's wrong:** With 100 correct-and-grounded cases and a pass rate around 85%, the 95% margin of error is about ±7 points. "Within 5 points of Gemini" (FR-55) and "beats base by ≥ 5 points" (FR-54) are therefore inside the noise. FR-32 shows margins of error but doesn't tie the pass decision to them. Any statistically literate reviewer will catch this.
- **Fix:** Define the decision rules statistically: a paired test on the same cases (McNemar or a paired bootstrap) for FR-54, and a non-inferiority or equivalence test with a stated alpha for FR-55. Size the demo sets from that, which may mean 300+ grounded cases for demos, or drawing from the full frozen set plus outside questions. Publish confidence intervals beside every head-to-head number.

### B4. The head-to-head fairness rules are missing: optimization parity and judge bias. **High**
- **Section:** FR-55, FR-33, FR-25 to FR-28.
- **What's wrong:**
  - The factory bot gets per-bot rules, retrieval tuning and DPO tuned on the dev set. The PRD doesn't say whether the Gemini bot gets the same prompt and rule tuning budget. If it doesn't, the comparison favours the factory. If it gets the same guards, that should be said.
  - FR-33 requires the judge to be from a different family than "the bot", but the head-to-head has two bots. If the judge is Gemini-family it favours its own family, and if it's Qwen-family the same applies the other way.
- **Fix:** Add fairness rules to FR-55:
  - both bots get identical retrieval, guards and an equal tuning budget on the dev set, recorded in the change log;
  - the judge's family differs from both bots;
  - optionally, a second judge, with both judges' agreement published;
  - the order in which answers are shown to the judge is blinded or randomized.

### B5. "Full pipeline from a fresh clone in CI" is impossible as written. **High**
- **Section:** FR-1 (CI consequence), FR-35 (parity CI), FR-60, SM-5.
- **What's wrong:** The pipeline needs an interactive interview, sign-ins in the agent's browser, preference choices, website approval, Modal credits and GPU time. CI can't do any of that without a scripted builder and stored maintainer secrets. FR-35's parity subset on "Mac, Windows and Modal" also needs GPU and macOS runners, which may be paid. A reviewer who checks the CI badge and finds it skips half the pipeline will discount the other claims too.
- **Fix:** Add a non-interactive "scripted builder" mode. The memlog's training-data design already has the teacher play the owner, so this can be reused. Specify which stages CI runs on every release and which on a schedule. State the CI cost and where the secrets live, and publish the CI run logs as evidence.

### B6. Most of the evidence is self-authored. **Medium**
- **Section:** FR-30, FR-56, FR-57, FR-58, §10.
- **What's wrong:** Demo 1's cases are written by the maintainer. Demo 2's store is seeded by the maintainer. Builders' frozen sets are mostly generated by the same agent that builds the bot. The external check is 20 outside questions per demo. The PRD acknowledges author bias but doesn't add enough independent evidence to offset it.
- **Fix:** Publish the frozen sets, with their hashes, after the final gate run so anyone can inspect them. Raise the number of outside questions, or report them with a confidence interval. For builders' bots, require a minimum share of owner-supplied or owner-edited cases and show that share on the report card.

### B7. The public demo link is fragile, has no rate limit, and the evidence can go dark. **High**
- **Section:** §8 Demo hosting, §10 Risks, FR-38.
- **What's wrong:** The live demos are the main evidence a hiring manager will click. With warm windows only, a reviewer arriving outside one waits through a cold start. With no rate limit or spend cap, anyone can script the endpoint and run down the maintainer's free tier, and the link then stops. An open GPU endpoint with no protection, in a project selling rigor and safety, is exactly the kind of thing a senior engineer notices.
- **Fix:** Make a minimal per-IP rate limit and a spend cap with a kill switch part of v1. Treat that as security hygiene, not production readiness. Add a static fallback that always works: a recorded walkthrough, sample transcripts and the report cards hosted with the repo. Show the warm-window schedule on the landing page.

### B8. The demo-only framing is honest but poorly positioned. **Medium**
- **Section:** §1, §2, §5, FR-65.
- **What's wrong:** Demo-only is a strength if it's presented as deliberate scoping: "v1 proves quality and safety under a strict gate, and production auth is v2". Right now it reads as a caveat added after a production-sounding vision (see A6). Hiring managers reward clear scoping and penalize promises that shrink later.
- **Fix:** Lead the README and §1 with what v1 proves and what it doesn't. Add a short "path to production" list: real OTP delivery, re-indexing, rate limits, audit logs and data retention (§9 Q2). This shows the maintainer knows exactly what is missing.

### B9. The unofficial Second Brain Labs demo carries brand and optics risk. **Medium**
- **Section:** FR-50, §5, §6.1, §10.
- **What's wrong:** Skipping written permission is a deliberate decision (memlog), with the "unofficial build" label as the control. An evaluator may still see publicly benchmarking a bot on a real company's content, then showing it to that company's CEO, as risky or as a job-application tactic. That would distract from the engineering. A head-to-head that shows a weak bot on a real brand can also look bad for that brand.
- **Fix:** Keep the decision but add a pre-launch checkpoint: get a permission or no-objection response before the public link goes live, or launch Demo 1 on a permissively licensed open-source project's docs and use the Second Brain Labs version privately. Keep the rename-and-swap fallback (§6.1).

### B10. The reproducibility claim is ambiguous about rerunning DPO. **Medium**
- **Section:** FR-60, SM-5, FR-20.
- **What's wrong:** "A fresh clone scores within ±2 points across 3 runs" doesn't say whether DPO is rerun. GPU training isn't bit-for-bit deterministic, and a re-crawl can change the sources. A reviewer can't tell what is actually being reproduced.
- **Fix:** Define two levels: (a) a published adapter and snapshot reproduce the gate within ±2 points, and (b) a full rebuild, including DPO, reproduces within a wider stated band. Fix seeds and temperature where possible and state the sources of nondeterminism.

### B11. The model card, data card and training-cost disclosure are missing. **Medium**
- **Section:** FR-53, FR-54, FR-59.
- **What's wrong:** An AI engineer will look for a model card (base model, method, hyperparameters, evals), a data card for the synthetic set (mix of customer types, filter pass rates, overlap-scan results) and the training cost. The PRD requires the checks but not the published artifacts.
- **Fix:** Add an FR requiring a model card and a data card at shared-model release, including the per-behaviour kept counts, the overlap-scan result and the GPU-hours spent.

### B12. Several FRs can't be tested. **Low**
- **Section:** FR-33, FR-36, FR-42, FR-52, FR-61, FR-63.
- **What's wrong:** FR-52 ("short and professional") has no measure. FR-61 and FR-63 have no testable consequences, and FR-33 and FR-42 rely on prose only. This undercuts a PRD that sells testability.
- **Fix:** Add measurable consequences, for example: a reply-length cap and tone checked by the judge for FR-52; each stage has a DoD file checked by CI for FR-61; the adopted component passes the stage's test suite in CI for FR-63.

### B13. Agent-chosen preferences sit awkwardly with "no coding agent writes training text". **Low**
- **Section:** FR-26, FR-53.
- **What's wrong:** FR-53 keeps coding agents out of shared-model training data, but FR-26 lets the coding agent supply the preference signal for per-bot DPO. That signal is training data too. The rule is defensible for the shared model only, but a reviewer may see the two as inconsistent.
- **Fix:** Say explicitly that FR-53 applies only to the shared model. Record the agent's name and version for agent-judged pairs.

### B14. The "Gemini 4" model isn't pinned, and the benchmark terms are unverified. **Low**
- **Section:** FR-55, addendum (licences and terms).
- **What's wrong:** "Gemini 4" names a model family, not a model version. Results go stale as the provider updates models. Publishing a benchmark may also have terms implications, which the addendum already notes.
- **Fix:** Pin the model ID and the run date in FR-55, and record the terms check result alongside the FR-59 licence gate.

### B15. The public history doesn't show who wrote what. **Low**
- **Section:** FR-64.
- **What's wrong:** In a project built mostly by coding agents, an evaluator wants to see the maintainer's judgment, not just the agent's output. Commits alone don't show that.
- **Fix:** Publish the decision log (the memlog, or ADRs derived from it) in the repo. Use a consistent commit trailer or a short note per stage on what was human-decided and what was agent-generated.

---

## Suggested PRD changes in priority order

1. Say how builders' bots are judged and who pays (A1). Verify Modal's terms and define the out-of-credits path (A2).
2. Write the cost method and the statistical decision rules (B2, B3). Add fairness rules to the head-to-head (B4).
3. Narrow v1 to a minimum credible slice, reorder the cut list and add effort estimates (B1).
4. Fix the internal contradictions: allow-list vs generated code (A8), `doctor` and target-choice ordering (A9), and the CI claim (B5).
5. Align the vision and JTBD with demo-only, and add total cost, time and prerequisites disclosure (A3, A4, A6, A7).
6. Add a rate limit, spend cap and static fallback for the demo links (B7).
