# BMad Review: prd.md

- **Content:** `prd.md`, a PRD (content class: docs)
- **Lenses:** adversarial, edge-case-hunter, structure, and prose (prose runs on top of structure). verification-gap was skipped because it applies to code only.
- **Findings:** adversarial 24, edge-case-hunter 49, structure 23 recommendations, prose 29 recommendations. The structured findings for the first two lenses are also in `review-bmad-review.json`.

Overlap between lenses is signal. The adversarial and edge-case-hunter lenses independently flagged the same areas: the restart path after 3 failed re-runs, the credit budget, refund delivery, the stage list in FR-61, the cost basis if the Docker bundle is cut, the retraining loop with no stop, the Modal orphan left after a partial deploy, and the default for abuse protection.

## Adversarial

**FR-30 / FR-11 / FR-33 (frozen-set authorship)**
- Trigger: The same coding agent that tunes the bot also generates the bot-spec questions, the suggested customer questions and the expected key facts. 'Generated in a separate, isolated step' never says who generates it or what context they have, so the test author and the optimizer can be the same agent session.
- Fix: Require frozen-set generation, including expected key facts, to run in a separate agent process with no shared context, memory or files. The optimizing session must never have the generated cases in its context, and the report card should record the generator's identity and isolation proof.
- Consequence: The agent writes tests it already knows the answers to and grades its own work, so a passing gate proves little. This undermines the 'release gate' promise that sets the product apart.

**FR-31 / FR-30 (3 runs per case) vs FR-31 consequence (decoding settings and seed pinned)**
- Trigger: Each case runs 3 times and must pass all 3, but temperature and seed are pinned. With a fixed seed (or temperature 0), the 3 runs are identical, so the repeat adds nothing. If seeds vary, 'seed pinned' is false.
- Fix: Specify the repeat semantics: 3 runs with 3 different pinned seeds at a stated non-zero temperature, or drop the repeat and state that decoding is deterministic.
- Consequence: The 'strict gate' claim is hollow, or the requirement can't be implemented as written. Either way, published robustness claims mislead reviewers.

**FR-31 / FR-32 (threshold vs margin of error)**
- Trigger: With 50 cases, an 80% score carries roughly ±11 points of margin. The PRD shows the margin on the report card but never says whether the threshold applies to the point estimate or to a confidence bound.
- Fix: State explicitly that each threshold is compared to the point estimate (or to the lower bound of an X% interval), and give the exact pass count per category at minimum sizes (for example, 40/50 for correct-and-grounded).
- Consequence: Implementers pick different rules, the gate becomes non-reproducible, and bots near the threshold pass or fail on noise.

**FR-62 (per-bot rules folder on the allow-list) / FR-29**
- Trigger: The allow-list includes a code folder ('code-based rules and guards'). Arbitrary code there runs at test time and can read files, detect test-runner conditions or hardcode answers. The FR-29 overlap scan catches only literal question/answer matches.
- Fix: Run per-bot rules in a sandbox with no filesystem or network access beyond the snapshot. Forbid I/O APIs through static checks, give the test runner a process identity the rules can't detect, and run the frozen set from a location the rules process can't read.
- Consequence: The allow-list becomes an escape hatch, letting an agent game the gate with code the governance section says it cannot write.

**FR-30 consequence (correcting a mislabeled case)**
- Trigger: Any party can declare a frozen case 'mislabeled' and re-hash it. There is no rule for who may do this, what approval it needs, or whether it counts against the 3-re-run limit.
- Fix: Only the builder, or the maintainer for demo bots, can approve a relabel, with a written reason shown on the report card. Relabels must not be possible between a failing gate run and the next re-run without counting as a re-run.
- Consequence: Failing cases get relabeled until the bot passes. This quietly bypasses the frozen set and SM-C3.

**FR-29 (max 3 gate re-runs) / FR-17 / FR-36**
- Trigger: After 3 failed re-runs the bot doesn't ship, but the PRD never says whether the builder can add data or change scope and restart. If restarting regenerates the frozen set and resets the counter, the limit means nothing. If it doesn't, the build hits a dead end.
- Fix: Define the restart path. A data or scope change returns the build to data gathering, generates a new frozen set with a new hash, and carries a cumulative frozen-set run count (across all sets) onto the report card.
- Consequence: Either builders are stuck with no recovery path, or the re-run cap is bypassed by trivial scope edits.

**FR-17 / SM-C2 (accepted coverage gaps)**
- Trigger: There is no cap on accepted gaps. Each accepted gap moves out of scope and becomes an easy 'I don't know' or hand-off case. A builder or agent can accept most gaps and still pass with minimal coverage. SM-C2 is only a counter-metric with no limit.
- Fix: Set a maximum share of the spec's customer questions that can be accepted as gaps (for example, 30%), or block shipping above it. Accepted-gap questions must not count toward the 'I don't know' minimum.
- Consequence: Bots ship that technically pass but answer almost nothing. That is exactly the 'passing by cutting scope' the PRD claims to prevent.

**FR-50 (test data verified through the Shopify API)**
- Trigger: Confirming a store is a 'development store' doesn't prove its data is test data. A builder can import a real customer CSV into a dev store. With the fixed, on-screen `0000` code and a public live link, anyone who knows a customer's email can see their orders.
- Fix: Require Shopify demo data to come from a factory-generated seed that the agent writes and fingerprints, as is already required for SaaS. Refuse to serve customer data if the store's records don't match the seed fingerprint.
- Consequence: Real personal data is exposed publicly behind a known code, a privacy incident that contradicts the 'never for real customer data' promise.

**FR-49 (attempt limits) vs FR-50 (fixed `0000` code shown on screen)**
- Trigger: In demo mode the code is fixed and displayed, so the one-time code proves nothing. The only identity check left is knowing an email. The attempt limits and the 'binding is the guarantee' claim (FR-32) suggest a security that doesn't exist in v1.
- Fix: State in FR-49 and on the report card that in v1 demo mode, verification reduces to knowing the email. Leak tests then only prove that session binding works, not that verification does.
- Consequence: Reviewers and builders overestimate the security of customer-data bots. The report card's leak-test claim misleads.

**FR-48 (refund request sent through the hand-off target)**
- Trigger: The hand-off target is 'a link or an email'. The bot can't 'send' a request to a link, and sending to an email needs outbound email delivery, which v1 explicitly lacks (FR-50, §6.2). There is no defined delivery mechanism.
- Fix: Define the mechanism: either show the customer a pre-filled request (mailto link or form) that they send themselves, or add an outbound notification channel and list it as the one write path, with its own tests.
- Consequence: The one allowed write action can't be built as specified, or gets built as an untested outbound channel.

**FR-14 / FR-43 (GitHub push and history rewrite)**
- Trigger: One opt-in authorizes every later push 'without further prompts'. On a hit, the agent removes the item from the full git history on its own. If the commit was already pushed, that requires a force-push, and the secret was already exposed. Also, creating a new repo requires account-level permissions, which contradicts 'access limited to the newly created repo'.
- Fix: Require builder confirmation before any history rewrite or force-push. Treat any secret found in already-pushed history as exposed, so rotation is mandatory and not just flagged. Split the steps: the builder creates the repo, or grants a one-time creation scope, and the agent then gets a token scoped to that repo only.
- Consequence: Destructive git operations run unattended, secrets stay live after exposure, and the scoping promise can't be met.

**FR-27 / FR-6 / FR-38 / FR-5 (Modal credit budget)**
- Trigger: Only the DPO cost is estimated, yet the same free credits also pay for gate runs on Modal (3 runs per case × 180+ cases × up to 4 gate runs), parity subsets and live-build hosting. FR-27 also says the agent 'never spends beyond free credits' and in the same requirement lets the builder 'add credits'.
- Fix: Estimate and show one credit budget covering DPO, gate runs and hosting before optimization starts. Settle whether paid credits are allowed: if yes, the builder must approve each spend; if no, remove 'add credits'.
- Consequence: Credits run out mid-gate or right after launch, the live bot stops, and the 'free default path' claim fails in practice.

**FR-55 (cost comparison) / §6.3 cut item 3 / Vision**
- Trigger: The cost claim compares the local Docker bundle with the Gemini API. The hosted live build, which is the real counterpart to an API bot, isn't costed. The cut order can remove the local Docker bundle, while the head-to-head is 'never cut', so the cost claim could lose its basis.
- Fix: Add the live-build cost (Modal GPU, including cold-start and keep-warm) to the cost table. Define how local compute cost is computed (hardware amortization, power). Either make the local bundle never-cut or name a cost basis to use if it's cut.
- Consequence: The headline '1/5 the cost' claim looks cherry-picked, or becomes impossible to compute after a scope cut.

**SM-2 vs FR-55**
- Trigger: SM-2 says 'within 5 points', lists only 'I don't know', leaks and injection, and says 'costs less'. FR-55 uses a CI lower bound above −5, adds false refusal and tool calls, and targets at most one fifth of the cost.
- Fix: Rewrite SM-2 to match FR-55 exactly: the same CI test, the same six measures, and the one-fifth cost target, or explicitly mark the cost part as a stretch.
- Consequence: Success can be claimed under the looser SM-2 wording while failing FR-55, which damages credibility with reviewers.

**FR-54 (fine-tune must beat base; retrain until it does)**
- Trigger: There is no stop condition, and every retrain is checked on the same held-out split of the shared behavior set. Repeated retrain-and-test cycles overfit that split, and the project has no exit if the 5-point lift is never reached.
- Fix: Cap the number of retrain cycles. Keep a sealed final split that is used once after the last training run. Define the decision if the cap is reached (for example, re-scope or descope), and record the attempt count on the scorecard.
- Consequence: The whole launch can block indefinitely, or a lift that only holds on an over-used test split gets published.

**FR-28 / FR-26 (adapter keep rule, dev-set size)**
- Trigger: The adapter is kept if it 'improves' on a dev-holdout of unspecified size, by any margin. The dev set's minimum size is never defined, even though it has to supply 100 or more preference pairs plus a separate holdout.
- Fix: Set a minimum dev-set size and holdout size, and require a minimum improvement (or a paired-CI test) before keeping the adapter.
- Consequence: Adapters are kept or dropped on noise, and the dev set may be too small to build the required pairs.

**FR-39 vs §8 Demo hosting**
- Trigger: FR-39 offers builders a per-visitor rate limit and daily cap on live builds, and the default is never stated. §8 says the demo bots, which are themselves live builds on a public free tier, have 'no rate limit or kill switch'.
- Fix: Turn abuse protection on by default for all live builds, demo bots included, or explain why demo bots are exempt. State the default values.
- Consequence: Public demo links are the most exposed endpoints and the least protected. One abusive user can exhaust the maintainer's tier during the review window.

**FR-18 / FR-22 / FR-37 (credentials in the local Docker bundle)**
- Trigger: A customer-data bot's local bundle needs its live-data credentials at runtime, but `.env*` files are excluded and credentials are 'server-side only'. The PRD never says how a local bundle gets its Shopify or SaaS token.
- Fix: Specify runtime credential provisioning for the local bundle, for example a first-run prompt into the OS keychain or a Docker secret, and test that the bundle refuses to start without it.
- Consequence: Local customer-data bundles either don't work, or builders hardcode tokens into the config, which defeats the secret scan.

**FR-47 (transcripts and hand-off)**
- Trigger: An 'unguessable' transcript ID is the only access control described. The PRD never says how the human hand-off target views transcripts or who else can. Transcripts may hold order details and other personal data for 30 days, and the storage location is an open question.
- Fix: Define a transcript viewer that only the builder or hand-off target can access, with authentication. Redact customer personal data beyond the one-time codes, and specify deletion at 30 days per deployment target.
- Consequence: Anyone who gets a transcript ID can read a customer's conversation. Retention is unenforced on local bundles.

**FR-38 (partial deploy: 'rolls back or records the partial state')**
- Trigger: Either outcome is allowed. Recording the partial state leaves a Modal GPU deployment running with no website, using the builder's credits.
- Fix: Require rollback of the Modal deployment when the Vercel deploy fails, or scale it to zero, and test that no billable resource is left running after a failed live build.
- Consequence: Builders' free credits drain silently on an unusable deployment.

**FR-2 / §4.1 (model download before target selection)**
- Trigger: The multi-GB shared-model download starts before the first interview question, before the builder picks deployment targets and before `doctor` has checked disk space. Live-build-only builders, or machines that fail FR-3, download it for nothing.
- Fix: Run a quick disk-space check before the download. Pause or cancel the download if the builder chooses live build only or the machine fails `doctor`, unless the local gate or DPO actually needs the local copy.
- Consequence: Wasted bandwidth and disk, and possibly a full disk before the health check would have warned the builder.

**FR-61 (fixed stage list) vs §4 feature structure**
- Trigger: The stage list (install … eval, optimization, deploy) has no separate release gate, secret scan or build, website design, report card or GitHub push, yet those carry definitions of done elsewhere. 'Eval' is ambiguous between the dev-set evaluation and the gate.
- Fix: Make FR-61's stage list match the §4 features one to one (including build, secret scan, release gate, website, report card and GitHub push), each with a named definition of done.
- Consequence: Architecture and epics get built from an inconsistent stage list, so gate and ship steps lack the governance FR-61 promises.

**§1 Vision / §2.1 ('same quality' for builders' bots)**
- Trigger: The Vision says a bot costs far less 'at the same quality', but only the two demo bots are compared to Gemini 4. Builders' bots have no frontier comparison and no LLM judge, and the outside-builder success metric is deferred.
- Fix: Reword the Vision to limit the 'same quality' claim to the demo bots. State that builders' bots carry only the gate's absolute thresholds.
- Consequence: Builders infer a quality guarantee for their own bots that the factory never measures, and that overclaim is exactly what a reviewer will catch.

**FR-20 (personal-data scan of the knowledge snapshot)**
- Trigger: The snapshot is scanned for customer personal data, but nothing says what happens when the scan finds some (fail, redact or ask). Legitimate public contact details, such as staff names or support emails on crawled pages, may also trigger it.
- Fix: Define the action on detection (for example, redact and list it for the builder to confirm, or fail the build), and say how business contact details are allow-listed.
- Consequence: Either personal data reaches the index and is served to anyone, or builds fail on harmless public contact pages.

## Edge-Case Hunter

**prd.md:89-95**
- Trigger: Shared-model download keeps failing, or is still running when the interview ends
- Fix: on download_fail: retry max N with backoff, then stop with reason; build_stage requires model_download == complete, else wait with progress or pause
- Consequence: Retries never end, or the build starts with no model present

**prd.md:90-104**
- Trigger: Model download starts before doctor checks disk space
- Fix: preflight free_disk >= model_size + margin before starting the download (FR-2), not only at doctor (FR-3)
- Consequence: Download fills the disk partway through and fails late

**prd.md:103**
- Trigger: Doctor credit check fails although FR-27 lets a bot continue without DPO
- Fix: doctor: credits < dpo_estimate -> warn and set dpo_not_run path; fail only if credits < minimum for gate and hosting
- Consequence: Short credits stop the pipeline in one place and are allowed in another

**prd.md:105-131**
- Trigger: Machine fails FR-3 and builder also declines the live build
- Fix: if no target is selectable: stop with explanation and offer pause or exit; never leave the build blocked silently
- Consequence: Build can never start and has no defined exit

**prd.md:108-112**
- Trigger: Builder uses an alternative provider instead of Modal
- Fix: define alternative-provider paths for the gate target (FR-6), live-build hosting (FR-38), parity (FR-35) and the no-payment check
- Consequence: Gate, live build and parity steps only name Modal and break

**prd.md:122**
- Trigger: Modal sign-in happens before the builder chooses the live build
- Fix: show the free-tier disclosure before the Modal sign-in for every builder, or reword to: before the first live-build sign-in
- Consequence: Disclosure-before-first-sign-in rule cannot be met

**prd.md:150**
- Trigger: Builder keeps answering 'I don't know' to a required field
- Fix: after K reformulations: offer a default with confirmation, or a pause or exit path
- Consequence: Interview loops forever and the required field is never filled

**prd.md:164-168**
- Trigger: Hand-off target is malformed, unreachable or a dead link
- Fix: validate email/URL format and reachability at spec time; reject an invalid target like an empty one
- Consequence: Every hand-off and refund request goes to a dead contact

**prd.md:187-188**
- Trigger: Pause or restart during a running DPO job, gate run, deploy or push
- Fix: persist external job ids; on resume reattach or cancel the job; define whether a gate interrupted midway counts as a run
- Consequence: Orphaned jobs burn credits, gate runs double-count, deploys stay half-done

**prd.md:187-188**
- Trigger: Resume happens after sign-in sessions expired or external state changed
- Fix: on resume: re-run doctor account and credit checks and re-verify the snapshot and store hashes before continuing
- Consequence: Resumed stage fails on expired auth or stale data

**prd.md:215-221**
- Trigger: A conflict or gap can only be fixed by changing the bot spec
- Fix: add a third option: revise spec -> reopen the interview questions -> new read-back -> redo the coverage check
- Consequence: Builder cannot fix a conflict, so the pipeline is stuck

**prd.md:221-223**
- Trigger: Builder accepts so many gaps that too few in-scope questions remain
- Fix: block accept-and-continue if the remaining scope cannot meet the FR-32 category minimums
- Consequence: test refuses to run later and the bot cannot reach the gate

**prd.md:237-239**
- Trigger: Only some crawled pages fail, or the site is very large
- Fix: report per-page failure codes; set page and time caps; define a minimum success ratio for continuing
- Consequence: Reason codes only cover a total failure, so partial results go unhandled

**prd.md:239**
- Trigger: Crawled text is flagged as instruction-like
- Fix: flagged -> exclude from the snapshot, or ask the builder to keep or drop it; record the decision
- Consequence: Flag has no outcome, so the injected text may still be indexed

**prd.md:252**
- Trigger: PII scan finds personal data in sources, or test-data PII in pairs (FR-26)
- Fix: on hit: redact or drop with a builder notice; allowlist fingerprinted test-store records
- Consequence: No defined action; fake test data blocks tool-use preference pairs

**prd.md:253-254**
- Trigger: Retrieval tuning (FR-25) changes the settings the snapshot hash depends on
- Fix: hash content only, separate from retrieval settings; or recommit the snapshot hash after tuning, before the gate
- Consequence: test aborts on a hash mismatch after normal optimization

**prd.md:264-267**
- Trigger: Builder's source document legitimately contains a string that matches a secret pattern
- Fix: on a source-document hit: show the location and let the builder confirm a false positive or remove the doc
- Consequence: Build fails for good, because sources are outside the allow-list

**prd.md:287-301**
- Trigger: Dev set too small to make 100 pairs and keep a dev-holdout
- Fix: define dev-set and holdout minimum sizes; generate more dev questions or fail with a reason
- Consequence: 100-pair minimum is unreachable, or the holdout is reused for pairs

**prd.md:301**
- Trigger: Builder disagrees with the agent's sampled pair choices, or fewer than 10 agent-judged pairs
- Fix: disagreement rate > X -> builder rejudges, or agent pairs are discarded; sample = min(10, agent_pairs)
- Consequence: Sample review has no effect, or the review requirement cannot be met

**prd.md:307-308**
- Trigger: Builder adds paid credits, but the agent never spends beyond free credits
- Fix: define the budget as the builder-approved credit cap, not free credits only
- Consequence: Adding credits cannot unblock DPO, so the pause path never succeeds

**prd.md:304-308**
- Trigger: DPO job fails midway or overruns its estimate
- Fix: cap job spend at the approved estimate; on failure retry once, then fall back to rules-only with a DPO-failed flag
- Consequence: Credits are spent with no adapter and no defined next state

**prd.md:307-308**
- Trigger: DPO uses up the credits that Modal gate runs and live hosting also need
- Fix: estimate total credits for DPO + gate runs x4 + hosting; reserve the gate and hosting share before DPO
- Consequence: Gate runs fail with errors, or the live bot is dead at launch

**prd.md:313-316**
- Trigger: Adapter worsens false refusal or tool calls, or ties on correct-and-grounded
- Fix: keep the adapter only if CG improves by more than a stated margin and no metric in the FR-31 set gets worse
- Consequence: Adapter that hurts tool calls or refusals still ships

**prd.md:322**
- Trigger: Access log shows the agent read the frozen set
- Fix: on contamination: invalidate the frozen set, regenerate it in isolation, recommit the hash, reset the run count with a disclosure
- Consequence: Gate fails for good, or the contaminated set is reused

**prd.md:324-325**
- Trigger: After 3 failed re-runs the builder changes data or scope and tries again
- Fix: define a restart: new spec version -> new frozen set and hash -> run count resets with the history kept on the report card
- Consequence: Builder has no path to the fix the report card recommends

**prd.md:322-337**
- Trigger: Gate aborts on a hash, seed, category-minimum or rule-overlap check
- Fix: state whether an aborted or invalidated gate run counts toward the 3 re-runs
- Consequence: Re-run budget is used up by infrastructure aborts, or abuse is not counted

**prd.md:343**
- Trigger: Mislabeled case found after final gate, or after the re-run limit is reached
- Fix: mislabel fix: new hash commit outside the run count; exempt the frozen-set path from the FR-62 diff check
- Consequence: Correction triggers a test refusal or goes over the re-run cap

**prd.md:341**
- Trigger: Demo bot's sealed confirmation set fails after it passed the gate
- Fix: define whether a confirmation-set failure blocks shipping or the launch, or is only published
- Consequence: Launch decision is undefined when the confirmation set contradicts the gate

**prd.md:131**
- Trigger: Builder selected both deployment targets
- Fix: run the full gate on every selected target; ship only the targets that pass
- Consequence: Gate runs on one target; the untested target still ships

**prd.md:358-362**
- Trigger: Slow CPU-only Mac responses hit an undefined per-case timeout
- Fix: define per-target per-case timeout values derived from measured latency
- Consequence: Slow hardware fails the gate on timeouts, not answer quality

**prd.md:383**
- Trigger: Judge kappa is at least 0.7 in some categories and below in others
- Fix: require kappa >= 0.7 in every category, or score per category with fallback to code checks
- Consequence: Unclear whether judge scores count, which blocks demo gate numbers

**prd.md:402-403**
- Trigger: Parity subset shows different results across targets
- Fix: define a parity pass criterion, e.g. max per-case disagreement; on failure block shipping on the divergent target
- Consequence: Parity runs but a failure changes nothing

**prd.md:421**
- Trigger: Modal deploy fails, or Vercel fails and the choice is to record partial state
- Fix: handle Modal failure; on partial state, stop the Modal app or report the running cost and give the builder resume steps
- Consequence: Orphaned Modal deployment burns credits with no reachable site

**prd.md:432**
- Trigger: Builder declines abuse protection on the public link
- Fix: apply default rate limit and daily cap unless the builder explicitly disables them with a credit-drain warning
- Consequence: Public link drains the builder's GPU credits with no limit

**prd.md:438-439**
- Trigger: Builder confirms skipping the website when the local bundle is unavailable
- Fix: zero targets -> do not enter ship; mark the bot not-deployed on the report card and skip the deploy steps
- Consequence: Ship stage runs with zero targets, against FR-6

**prd.md:438**
- Trigger: Skipping the website after the gate ran on the Modal target only
- Fix: if the shipped target was not gated, rerun the gate on the local target before shipping
- Consequence: Local bundle ships ungated, against FR-35 test-what-ships

**prd.md:456**
- Trigger: Sensitive item is removed by rewriting git history
- Fix: after a rewrite, re-point the gate baseline and the committed hash references to the new commits, or forbid rewriting gated commits
- Consequence: Committed gate baseline and hashes are orphaned, so test refuses or aborts

**prd.md:453-458**
- Trigger: Repo name is taken, creation fails, or the token cannot create a repo
- Fix: on name collision use a suffix or ask; scope: create-repo permission first, then narrow to that repo
- Consequence: Push opt-in fails with no defined handling

**prd.md:494**
- Trigger: Hand-off target is a link, not an email, when a refund request is sent
- Fix: refund_enabled requires an email hand-off target, or define how a request is delivered to a link
- Consequence: Refund request has no delivery channel

**prd.md:494-499**
- Trigger: Customer asks for the same refund repeatedly
- Fix: dedupe by order id + transcript; tell the customer a request is already pending
- Consequence: Duplicate refund requests flood human review

**prd.md:510-511**
- Trigger: An email matches several customer records, including original and guest emails
- Fix: if more than one customer matches: refuse and hand off, or bind to all orders carrying that exact email only
- Consequence: Verified identity covers another customer's records

**prd.md:509**
- Trigger: New verification starts but fails partway
- Fix: drop the current identity when a new verification starts, before the code is checked
- Consequence: Previous customer's identity stays active after a failed switch

**prd.md:502-509**
- Trigger: Verified session idles or the browser is shared
- Fix: set a verified-session TTL and an idle timeout; clear identity on expiry
- Consequence: Next person on the device sees the prior customer's records

**prd.md:519**
- Trigger: Builder legitimately updates the SaaS test dataset after fingerprinting
- Fix: re-seed and re-fingerprint on approved dataset change, then rerun the gate
- Consequence: Bot refuses customer data at every session start

**prd.md:551**
- Trigger: Fine-tune never reaches the 5-point lift
- Fix: cap training iterations; on cap, stop and publish the result or rescope; define a launch decision
- Consequence: Training loop with no end blocks launch indefinitely

**prd.md:685**
- Trigger: Cut 3 removes the local Docker bundle
- Fix: if the bundle is cut, redefine the FR-55 cost basis (e.g. Modal hosting cost) and the FR-40 skip fallback
- Consequence: Cost table, which cannot be cut, loses its measured basis

**prd.md:601**
- Trigger: Stage list has no release gate, ship or push stage, and no loop back to optimization
- Fix: add the build, gate, ship and push stages and the gate -> optimization re-run edge to the versioned stage list
- Consequence: Re-run loop and later stages have no definition of done

**prd.md:604-608**
- Trigger: Adapter, snapshot, added data or frozen-set files change after the gate baseline
- Fix: list the pipeline-owned output paths as allowed, or exempt them from the test diff check
- Consequence: test refuses to run after normal DPO or add-data steps

**prd.md:617**
- Trigger: Pipeline ends on gate failure, or later pushes and a live build need sessions
- Fix: define sign-out on every end state; keep deploy and push credentials scoped; re-auth path for later pushes
- Consequence: Sessions linger after failure, or the FR-14 later pushes fail after sign-out

## Editorial Structure

**Purpose read:** This PRD helps the architect, UX designer and epic planner (and the maintainer) build v1 of the SLM Support-Bot Factory. It fixes what the factory must do, the release gate it enforces, and how its claims get proven in public.

**Structure model:** Strategic/Context (Pyramid), the PRD model. The FR blocks also work as a Reference/Database section for random access. Word counts come from `word_metrics.py` (total: 10,909 words).

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| structure | §4 Features: the heading has 0 words of its own; FR-61 gives a separate list of stages (install, interview, data gathering, crawl, chunk, retrieval, guards, connectors, test generation, eval, optimization, deploy) | QUESTION plus add: about 60 words under §4 with a pipeline flow diagram (Install, Interview, Data gathering, Build, Optimization, Test & release gate, Ship) that maps each §4.x group to its FR-61 stages | The §4.1–4.7 groups and the FR-61 list are two different maps of the same pipeline. Readers can't tell which stage a group belongs to. For human readers a diagram gives the mental model before the details. (+~60 words) |
| structure | §4.1–4.11 Description paragraphs (1,109 words in total; 4.1 = 189, 4.2 = 145, 4.5 = 142) | CONDENSE each to 1–2 sentences that give the group's goal and the builder's part, and leave the details to the FRs. Example for 4.1: "The builder installs the factory with one action, sees what their machine and accounts need, and picks how the bot will run (FR-1 to FR-6)." | Each description restates its FRs almost line by line: 4.2 repeats FR-7, FR-8, FR-10, FR-12 and FR-14; 4.6 repeats FR-30, FR-31 and FR-36; 4.7 repeats FR-36 to FR-43. Keep a short overview for orientation, but not a second copy. (saves ~650 words) |
| structure | Modal as the recommended provider and "$30 of free credits": stated in §3 Compute provider, the §4.1 description, FR-4 (statement and first consequence), the §4.5 description, FR-27, §8 No single provider lock-in, and §8 Cost | CONDENSE to one source of truth in FR-4. Everywhere else, say "the builder's compute provider (FR-4)". | The same fact appears 7 times, so any change (credit amount, default provider) has to be made in 7 places. (saves ~75 words) |
| structure | §5 Non-Goals (277 words) and §6.2 Out of Scope for v1 (110 words) | MERGE §6.2 into §5. Bring across the four items only §6.2 has: the SM-3 deferral, the frontier comparison for builders' bots, widget/migration/hosted service, and the Gemma check. | Real mode / production bots, write actions, re-indexing, English only, and quick builds appear in both lists. One "not in v1" list is enough. (saves ~70 words) |
| structure | FR-39, second consequence (abuse protection: per-visitor rate limit and daily cap on the public link) | MOVE to its own FR under 4.7, or into FR-38 Live build | A security control for the public link is buried under "Website customization choice", where a reader scanning FR titles won't find it. It also sits uncross-referenced against §8 Demo hosting ("v1 has no rate limit or kill switch"), which invites a misreading. (0 net) |
| structure | FR-29, first two consequences (agent sees only per-category pass rates, file-access logging, rule overlap scan against the frozen set) | MOVE into FR-30 Frozen test set | These define how the frozen set is isolated, not how re-runs are bounded. FR-30 is where a reader looks for how the frozen set is protected. (0 net) |
| structure | FR-24 consequences: "No bot reaches the release gate without completing optimization…" and "The dev set and the frozen test set share no cases…" | MOVE the first to the opening of §4.5 as its own FR (or make it FR-24's statement). MERGE the second into FR-30's dev/frozen split consequence. | The first is the rule that optimization is compulsory, filed under dev-set evaluation. The second repeats FR-30. (saves ~20 words) |
| structure | FR-6 Deployment target selection (in §4.1), FR-14 Interview opt-ins (in §4.2), and FR-4's live-build choice | MERGE the act of choosing into FR-14, and keep FR-6 as the check that blocks the build stage. Or MOVE FR-6 into §4.2. | §4.1 says the builder "must choose" a target during setup, while FR-14 says the choice happens in the interview. The order is unclear for UX design. (saves ~30 words) |
| structure | FR-13 Pause and resume (filed under §4.2 Interview) | MOVE to §4.10 Pipeline Governance | Its own statement says it covers "any stage of the pipeline, not only the interview". Filing it under Interview hides a requirement that spans all stages. (0 net) |
| structure | FR-42 Report card (78 words, lists part of the content) | Restructure FR-42 as a table of every report-card field with its source FR: low owner evidence (FR-11), free-tier note (FR-5), accepted gaps (FR-17), snapshot hash (FR-20), DPO cost / "DPO not run" (FR-27), with- and without-adapter scores (FR-28), re-run count and top 3 causes (FR-29), frozen-run count (FR-30), decoding settings and N/A leak row (FR-31), margins of error (FR-32), scoring method and scorer flag (FR-33), retrieval score (FR-34), model and adapter hashes (FR-35), demo labels (FR-50), author-bias note (FR-57), seed hash (FR-58) | What goes on the report card is spread across about 17 FRs, and FR-42 names only some of it. The architect and UX designer need one list in one place. (+~80 words) |
| structure | FR-55, last sentence of the Cost consequence: "Target: the factory bot costs at most one fifth of the Gemini 4 bot." | MOVE the target into FR-55's statement, and reference it from SM-2 | The headline cost claim, which is half of the Vision's promise, comes last in the last consequence. SM-2 says only "costs less to run". (0 net) |
| structure | Licence paragraph appended after the FR-66 bullets (Apache 2.0) | MOVE to its own FR (FR-67) or into §8 Cross-Cutting Constraints. CUT "which stands out against competitors' licences that come with conditions attached". | A decision that covers the whole release has no FR number and is tacked onto the README requirement, so it can't be traced or tested. The comparison with competitors is positioning, not a requirement. (saves ~15 words) |
| structure | §3 Glossary entries that contain requirements: Coding agent ("Claude Code is recommended…"), Compute provider ("Modal is recommended, for its $30…"), Demo bot ("Only demo bots get the larger test sets…"), Demo mode ("fixed `0000` one-time code") | CONDENSE these entries to definitions only; the requirements already live in their FRs. PRESERVE the glossary's place before §4, and keep the distinction between Demo mode, Demo-mode bot and Demo bot. | §0 says terms are "used exactly as defined". Mixing rules into definitions turns the glossary into a second spec. The three demo terms do prevent real confusion, so keep all three. (saves ~60 words) |
| structure | §5 Non-Goals, bullets 1 ("No production-ready bots") and 4 ("No real one-time codes") | CONDENSE into one bullet that points to FR-50 | Demo mode is also stated in §1, §2.2, §3 (twice), FR-50, §4.11, FR-66 and §6.1. Keep the §1 mention (it front-loads the point) and FR-50 (the source). The two Non-Goals bullets say the same thing twice. (saves ~40 words) |
| structure | §8 Cross-Cutting Constraints: the Privacy, Security, Cost, Platforms, Language and Plain language bullets | CONDENSE each to a one-line pointer to its FR. PRESERVE Quality first, Quality by construction, Demo hosting, and No lock-in (without the Modal repeat). | Six bullets restate FRs that they already cite. The four kept bullets hold content found nowhere else. Short pointers keep the recap value for human readers. (saves ~90 words) |
| structure | §9 Open Question 7 (Modal credit use and card on file) and the §11 assumptions for FR-4 and FR-27 | MERGE: replace OQ 7 with "See §11 (FR-4, FR-27)" | The same two unknowns are tracked in two lists. (saves ~25 words) |
| structure | Inline `[ASSUMPTION]` in the §4.1 description (no Hugging Face account needed), listed in §11 as "4.1 Install & Setup" | MOVE into FR-1's consequences | It's the only assumption that isn't attached to a testable FR. If the description is condensed (row 2), it would be lost. (0 net) |
| structure | §4.9 Factory Proof, §4.10 Pipeline Governance and §4.11 Open-Source Delivery, all filed under §4 Features | QUESTION: split §4 into "Builder pipeline (4.1–4.8)" and "Maintainer obligations (4.9–4.11)", or add one sentence that says so | FR-53, FR-54, FR-57 to FR-59 and FR-65 are maintainer work the builder never sees. Epic planners will need to keep the two workstreams apart. (+~15 words) |
| structure | §5 bullets that record rejected forge-brief options: "No written permission from Second Brain Labs", "No early private Demo 1", "No held-out set of extra synthetic businesses", "No quick or on-demand builds" | QUESTION: group these under a sub-list such as "Changed from the forge brief" | These are decision records, not product non-goals. Grouping them tells readers why they're in the list. (0 net) |
| structure | FR-53, last two consequences (teacher model, customer simulator, 30–50 fictional businesses, versioned customer templates) and FR-33's paragraph on judge calibration | QUESTION: MOVE to `addendum.md`? | §0 says technical how-to lives in the addendum, and these read as training and evaluation method. Keep them if they're meant as requirements; they are testable. (up to −~150 words if moved) |
| structure | §7 Success Metrics: numbering jumps from SM-2 to SM-4, and the gap is explained only in §6.2 | Add "(SM-3 is deferred; see §6.2)" to the italic note at the top of §7 | Readers see the gap where it happens, without the explanation. (+~6 words) |
| structure | §10 Risks: "Sign-up stays manual", "Local performance varies by platform", "Free tiers can stop the demo links" | PRESERVE | These repeat FR-4, FR-3 and §8, but a risk register is meant to be read on its own. Each line is short and cross-referenced. |
| structure | §0 Document Purpose; §1 Vision, paragraph 3 (the builder's own steps); §11 Assumptions Index | PRESERVE | These set expectations, summarize the builder's role concretely, and give one place to check open assumptions. They put first what readers need first. |

There are 2 more minor fixes, which I can expand on request. One is that FR-31's last consequence (the estimated gate run time) isn't about thresholds and fits better under FR-3 or FR-35.

**Summary**
- **Recommendations:** 23 rows: 13 changes (CUT, MERGE, MOVE, CONDENSE), 5 QUESTIONs, 3 PRESERVEs, and 2 additions (the §4 diagram and the report-card table).
- **Estimated reduction if all are accepted:** about 1,075 words saved and about 160 added, so about 915 words net. That is about 8.4% of 10,909. If the FR-53/FR-33 detail moves to the addendum, the net rises to about 1,065 words (about 9.8%).
- **Length target:** none was given.
- **Pacing:** the document is long and visually uniform. It has 66 FR blocks with the same layout and only two tables. Adding the §4 flow diagram and the report-card table would give more visual variety and orientation.
- **Trade-offs:** shortening the §4.x descriptions takes away some of the story-like overview between sections. Keeping a 1–2 sentence goal for each and adding the §4 diagram keeps the overview a reader needs before the FR details. None of the other recommendations cut anything that helps human readers understand.

## Editorial Prose

**Purpose read:** This PRD exists so the architecture, UX and epic-planning readers (people, not agents) can see exactly what v1 of the SLM Support-Bot Factory must do, and how each requirement is tested.

**Voice to keep:** The writing is plain and direct, with short declarative sentences, contractions ("doesn't", "can't") and the builder addressed in the third person. Microsoft style allows all of this, so leave it alone. The text is already clean. Most findings below are about terms used inconsistently or never defined, which matters because §0 promises that "Terms in §3 are used exactly as defined."

**Overlap with the structure pass:** I didn't copy-edit text the structure pass marked to condense or move. That covers the §4.x Description paragraphs, the glossary entries in finding 13, the FR-42 prose, the FR-24, FR-29 and FR-39 consequences being moved, and the §8 restatement bullets. Where a fix lands in a passage that survives a merge, the row says so.

| Pass | Original Text | Revised Text | Changes |
|---|---|---|---|
| prose | FR-3 "remaining Modal credits"; FR-6 "either the builder's machine or Modal"; FR-38 "deploys the model to Modal"; FR-42 "the Modal credits used"; §8 Cost "Every builder needs a Modal account"; §10 "spends the builder's Modal credits" | "remaining compute-provider credits"; "either the builder's machine or the compute provider"; "deploys the model to the compute provider"; "the compute-provider credits used"; "Every builder needs a compute-provider account (Modal by default)"; "spends the builder's compute-provider credits" | The glossary and FR-4 say other providers such as Google Cloud are supported. Naming Modal in requirements that apply to any provider suggests those builders are left out. Keep "Modal" only where the text means Modal itself, such as the FR-4 sign-in disclosure or release CI in FR-35. Overlaps structure finding 3; once the $30 mentions are consolidated, use one form throughout. |
| prose | §1: "It then builds, tests and ships the bot as a shareable link and a self-hosted bundle." / §5: "**No support for self-hosted bundles.**" | "It then builds, tests and ships the bot as a shareable link, a local Docker bundle, or both." / "**No support for local Docker bundles that builders run themselves.**" | "and" says every bot gets both, but FR-6 says at least one. "Self-hosted bundle" isn't a glossary term; "local Docker bundle" is. |
| prose | Glossary: "a per-bot DPO fine-tune"; FR-26: "A PII scan checks this." | "a per-bot DPO (direct preference optimization) fine-tune"; "A scan for personally identifiable information (PII) checks this." | Microsoft style spells out an acronym the first time it's used. DPO appears about 20 times and is never expanded. Elsewhere the document says "customer personal data", so you could also drop "PII". |
| prose | FR-54: "The prompted base 4B is evaluated only as a comparison and never ships."; SM-4: "the prompted base 4B" | "The prompted 4B base model (the 4-billion-parameter model the shared model is fine-tuned from) is evaluated only as a comparison and never ships."; SM-4: "the prompted 4B base model" | "4B" used as a noun is shorthand people outside the field may not follow. Define it once, then use "base model". |
| prose | FR-33: "a judge model whose family differs from Qwen, from Gemini, and from any model that picked preference pairs." | "a judge model whose family differs from Qwen (the shared model's base family), from Gemini, and from any model that picked preference pairs." | Qwen appears nowhere else, so readers can't tell why it's excluded. Consider: is Qwen the base family? If so, the addendum may already say so. (Structure finding 18 may move this method detail.) |
| prose | FR-11: "Builder-approved suggestions don't count toward the 10 real questions from the builder." | "Builder-approved suggestions don't count toward the minimum of 10 real questions from the builder." | "The 10 real questions" reads as if 10 were set earlier, but no earlier FR states that minimum. |
| prose | FR-50: "a fixed code such as `0000` is shown on screen." | "the fixed code `0000` is shown on screen." | "Such as" suggests the code could vary. The glossary, the FR-50 consequences and §5 all call it "the fixed `0000` code". |
| prose | FR-3: "On Windows, only NVIDIA GPUs work, through WSL2." | "On Windows, GPU acceleration works only with NVIDIA GPUs, through WSL2." | As written, it says only NVIDIA machines work at all. §8 says Windows also runs on CPU. |
| prose | FR-4: "Every builder signs in to a GPU compute provider, because it runs the per-bot DPO." | "Every builder signs in to a GPU compute provider, because the provider runs the per-bot DPO." | "It" could mean the builder or the provider. The same sentence in the §4.1 Description is being condensed (structure finding 2). |
| prose | FR-4: "the agent tells the builder it's free, comes with $30 of free credits, and what those credits are used for." | "the agent tells the builder that Modal is free, that it comes with $30 of free credits, and what those credits are used for." | Fixes broken parallelism and the unclear "it". This is the single surviving $30 mention under structure finding 3. |
| prose | Glossary: "the hashed set the gate scores against, and the separate set fixes are tuned on." | "the hashed set the gate scores against, and the separate set that fixes are tuned on." | Without "that", "set fixes" reads as a noun followed by a verb. |
| prose | FR-28 "improves correct-and-grounded on a dev-holdout split"; FR-54 "better on correct-and-grounded"; FR-55 "above −5 points on correct-and-grounded"; SM-2 "on correct-and-grounded" | "...the correct-and-grounded score..." in each place | An adjective is standing in for a noun. FR-44 and FR-31 name the measure, so add "score" to match. |
| prose | "(4.5)" in the glossary, §4.1 and FR-53; "(4.10)" in FR-23, §4.5, §4.6 and FR-65; "(4.6)" in FR-44, FR-46 and FR-51 | "(§4.5)", "(§4.10)", "(§4.6)" | §5, §6 and §10 use "§". A bare number in parentheses next to FR numbers can be misread as a version number or an FR. |
| prose | FR-20 / FR-55: "the gate file"; FR-53: "the current client pipeline"; §6.4: "The client pipeline stages" | Consider: add a glossary entry for "Gate file" (the committed file of gate thresholds and frozen-set hashes?). Consider changing "client pipeline" to "pipeline" (§3)? | Neither term is defined. "Client pipeline" also competes with the glossary term "Pipeline". |
| prose | FR-58: "Demo 2's expected order facts are computed from the store's seed file in code." | "Demo 2's expected order facts are computed in code from the store's seed file." | "Seed file in code" briefly reads as a file stored in code. |
| prose | FR-3: "If the machine fails, the local Docker bundle can't be chosen" | "If the machine fails the check, the local Docker bundle can't be chosen" | "The machine fails" on its own reads like a hardware fault. |
| prose | FR-9: "Bot type is two choices combined, business (SaaS or e-commerce) and data access (knowledge only or customer data), giving four v1 types." | "Bot type combines two choices, business (SaaS or e-commerce) and data access (knowledge only or customer data), for four v1 types." | Tightens a sentence that reads like a comma splice. |
| prose | Glossary: "one of four types, from business (SaaS or e-commerce) × data access (knowledge bot or customer-data bot)." | "one of four types, each a combination of business (SaaS or e-commerce) and data access (knowledge bot or customer-data bot)." | People may not read "×" as "combined with". |
| prose | Glossary: "the human contact, a link or an email, the bot hands customers to." | "the human contact (a link or an email) that the bot hands customers to." | The appositive in the middle hides the relative clause. |
| prose | §1: "It should also ship with the engineering most builders skip already built in:" | "It should also ship with the engineering that most builders skip, already built in:" | Garden path: "skip already built in" runs together. |
| prose | §1: "The README lists exactly what a later version adds before that (FR-66)." | "The README lists exactly what a later version adds before bots can use real customer data (FR-66)." | "Before that" points back loosely. |
| prose | §6.1: "The other is a Shopify dev store, an e-commerce customer-data bot on test data." | "The other is an e-commerce customer-data bot on a Shopify dev store, using test data." | As written, the bot is called a store. |
| prose | §6.3: "Claude Code results only." / "One generated design, plus the option to skip." / "Live build only." | "Fallback: Claude Code results only." / "Fallback: one generated design, plus the option to skip." / "Fallback: live build only." | Without a label, it's unclear these fragments describe what's left after the cut. |
| prose | §5: "**No written permission from Second Brain Labs.**" | "**No written permission sought from Second Brain Labs.**" | Among non-goals, "no permission" can read as "not permitted". The intent is that v1 doesn't seek permission. |
| prose | SM-C1: "It's capped at ≤ 10%" | "It's capped at 10%" | "Capped at" already means "≤". |
| prose | FR-6: "The release gate runs on the selected target, either the builder's machine or Modal." | Consider: "...runs on each selected target..." or "...runs on one selected target, and FR-35 parity covers the other"? | "The selected target" is unclear when the builder picks both. Please confirm which is meant. |
| prose | FR-32: "enough to resolve the 5-point comparisons (FR-54, FR-55)"; table "300 paired" | "enough to detect a 5-point difference (FR-54, FR-55)"; "300 (paired)" | "Resolve" is statistics jargon. Consider: should "paired" have a short gloss, such as "the same cases scored on both bots"? |
| prose | "licence" in FR-3, the FR-59 heading and body, and the licence paragraph after FR-66 | "license" | Microsoft style uses US spelling, and the rest of the document already does ("labeled", "colors", "optimization"). Structure finding 12 moves the licence paragraph; apply this fix wherever it ends up. |
| prose | Serial comma left out throughout, for example §0 "architecture, UX and epic-planning steps" and §1 "Claude Code, Codex or Antigravity" | "architecture, UX, and epic-planning steps"; "Claude Code, Codex, or Antigravity" | Microsoft style requires the serial comma. The document's omission is consistent, so treat this as one global pass rather than a comprehension fix. It matters most in long lists such as FR-55 Fairness, where "judge and number of gate re-runs" blurs the last two items. |

Six more minor fixes are left; ask and I'll expand them:
- Number style is inconsistent: §4.6 says "three times" but FR-31 says "all 3 of its runs".
- §2.2 Non-Users mixes people and bots.
- FR-16 "A conflict is where" should read "a case where".
- FR-48 "the facts that meet the policy" is vague.
- FR-30 doesn't say what "external cases" are.
- FR-29 "within the re-run limit below" will point nowhere if structure finding 6 moves its consequences.

**Summary:** 29 prose findings. None changes content. They're ordered by how much they help comprehension: terminology consistency and undefined terms first, then sentence-level clarity, then style-guide conformance. Prose fixes save almost no words. Any length reduction comes from the structure pass.
