# Extract: forged idea -> PRD inputs

Sources (only these were read):
- `F` = `_bmad-output/forge/slm-support-bot-factory/forged-idea.md` (primary, line refs as F:n)
- `R` = `_bmad-output/forge/slm-support-bot-factory/review-report.md` (R:n)
- `M` = `_bmad-output/forge/slm-support-bot-factory/.memlog.md` (forge decision log, M:n)

Not read: `review-findings.json` (referenced by R:4 and R:53 as holding the full 22 adversarial + 36 edge-case findings). Anything below attributed to the review comes from the summary in R only.

Where M (the running log) and F (the final brief) differ, F is treated as the final word and the earlier M position is noted.

---

## 1. Problem & vision

A portfolio project: "a factory that builds customer-support chatbots for businesses on one shared small language model (SLM), shipped as a shareable web link and as a local Docker bundle. Every bot, and the factory itself, is evaluated." (F:3). The end state is a self-serve platform; it starts as an internal factory used to build two demos that improve the system and show capability (M:8). v1 is an open-source kit on GitHub; a hosted self-serve service is the later goal, and the maintainer runs no servers (F:10). The value claim is that one fine-tuned 4B model, with facts from retrieval and live data from tools, can produce support bots that pass a pre-committed quality and safety gate, and that the factory building them is itself measurable (hands-on minutes, reproducibility, cross-agent spread) (F:16, F:24-45, F:68-73). The direction is that every demo "must be great and properly evaluated, and the factory itself must be evaluated too" (M:15). Note: the core "why an SLM at all vs an API model" question was parked during forging (M:13) and is never stated as resolved; it is answered only indirectly by the frontier-model comparison and the three headlines (F:39-43).

## 2. Target users / audiences

Roles defined in the brief (F:5):
- **Maintainer**: "you, who builds the factory". Runs the factory pipeline (train data, fine-tune, gate, package) (F:77-81).
- **User**: "whoever runs the kit in a coding agent". Runs the client pipeline for an owner (F:83). Does a one-time ~5 min account setup (F:13).
- **Owner**: "the business the bot is for; the user and the owner may be the same person." Supplies the interview answers, hand-off target, at least 10 real customer questions (F:84); resolves missing data or spec conflicts (F:85); runs the Docker bundle themselves, without support (F:60).
- **End customers of the bots**: the people chatting with the support bot. Implied segments from the customer simulator: "normal, edge-case, off-topic, and attack customers" (F:17). For commerce bots, customers verify by order number and email (F:49).
- **Evaluators / reviewers**:
  - The **Second Brain Labs CEO**, who will be shown Demo 1 (F:65, M:38).
  - **Reviewers** who clone the kit and run it themselves (F:110, M:61); their questions form a separately reported "external slice" (F:45).
  - Portfolio audience generally ("This is a portfolio project", M:15). Hiring managers are not named anywhere in the sources.
- **Coding agents** as operators: Claude Code (recommended, fully tested), Codex, Antigravity and others (best-effort) (F:11-12).

## 3. Capabilities / features stated

**CLI and orchestration**
- A CLI with one command per client-pipeline step: `interview`, `gather`, `build`, `test`, `ship`, plus `doctor` (F:11).
- `doctor` checks auth, quota, and hardware before a build (F:13).
- One instruction file per coding agent (F:11).
- Agent performs, with permission: official browser-based CLI logins (user clicks Approve), model download, secrets into provider secret stores or a git-ignored `.env`, build, test, ship (F:13).

**Client pipeline** (F:83-88)
- **Interview -> bot spec**: goal, in-scope and out-of-scope questions, hand-off target and rules, tone, `required_data` items (each with its own check), at least 10 real customer questions; fewer than 10 sets a "low owner evidence" flag on the report card (F:84).
- **Gather**: crawl, connect Shopify; checked against `required_data`. Crawl failures stop with a reason code (`robots`, `auth`, `js_render`, `empty`) and minimum page and character counts. Missing data or a spec conflict blocks the build until the owner resolves it (F:85).
- **Build**: chunk, index, configure, set up safety for the capability tier (F:86).
- **Test**: shared behavior set plus the bot's own frozen set (each hashed), spec-generated tests, owner's real questions, then the gate (F:87).
- **Ship**: shareable link, Docker bundle, report card. A gate-failing bot is not deployed; its report card lists failures (F:88).
- **On-demand builds** (v1, knowledge-only): paste a URL; reduced pipeline; auto-generated spec marked "no owner interview"; report card stamped "generated tests only, not release-gated" (F:90).
- **Re-indexing**: creates a new snapshot and requires a review of expected answers before the next gate (F:36); sites change, so a re-index step is needed (M:40).

**Pipeline governance**
- Fixed, versioned stage list; the agent may change only settings in one schema-checked allow-list file; CLI rejects unknown keys; `test` refuses to run if `git diff` touches anything else; change log generated from the diff (F:21).
- Every stage has its own rules and tests; open-source components adopted only if they pass that stage's tests, own implementation kept as fallback (F:22). Stages named in M:51: crawl, chunk, retrieval, guards, connectors, test generation, eval, deploy.

**Bot behaviors** (taught by the shared fine-tune, F:16)
- Call tools before answering; say "I don't know" when retrieval is weak; hand off; resist injection; keep replies short and professional.
- Facts from retrieval, live data from tools.

**Safety features** (F:47-57)
- Capability-based safety: knowledge-only bots need no identity check; bots with customer data verify customers (F:48-49, M:34).
- Customer verification tool (not the model): email trimmed and lowercased; matched against current and original order contact; defined guest-order path; per-session attempt limit, hand-off after N failures; generic failure message; verified customer ID bound server-side, model-supplied IDs ignored; new order means re-verify, replacing identity (F:49-54).
- Secrets never in prompt or tool results; tools hold credentials server-side; build fails on any secret pattern in prompt or logs; `.dockerignore` excludes `.env*`; CI scans the bundle image (F:55).
- Crawling respects robots.txt and noindex, flags instruction-like text in chunks (F:56).
- Hand-off tool shows the spec's contact link or email and records a transcript ID; spec must name a hand-off target or the build is blocked (F:57).

**Serving** (F:60-62)
- Same 4-bit GGUF on llama.cpp everywhere.
- Shareable link: model on Modal, front end on Vercel.
- Docker Compose bundle for Mac and Windows.
- Cold start: GPU kept warm during demo windows; otherwise front end polls a health check and shows a "waking up, ~N s" countdown, timeout above cold-start p99, retry message on wake failure.
- Two-phase deploy: if Vercel fails after Modal succeeds, roll back or record partial state.

**Evaluation and reporting**
- Report card per bot (F:88), including GGUF hash (F:37), count of frozen-set runs (F:34), flags/stamps (F:84, F:90).
- Factory scorecard (F:68-73), see section 7.

## 4. Form factors & distribution

- **Open-source kit on GitHub** (v1); hosted self-serve service later; maintainer runs no servers (F:10, M:60).
- **CLI** driven by any coding agent via per-agent instruction files (F:11).
- **Agent support tiers**: Claude Code recommended and fully tested on every release; others best-effort (instruction file plus smoke test), stated in the README (F:12, M:65).
  - Earlier position superseded: "v1 factory runs inside Claude Code on a Claude Pro subscription" (M:47), replaced by agent-agnostic kit (M:58, M:60).
- **User accounts**: Modal, Vercel, Hugging Face, created once by the user (~5 min, GitHub sign-in, payment details if required) (F:13).
- **Model distribution**: published once (for example, to Hugging Face) and downloaded; users never retrain (F:16).
- **Web build**: shareable link, model on Modal, front end on Vercel (F:60). Owner gets a link for others to test (M:27).
- **Local build**: Docker Compose bundle (quantized model + business index + config) for Mac and Windows that owners run themselves, not supported (F:60, M:31).
- **Out of v1**: embeddable widget and hosting migration (F:107, M:27).

## 5. Model & technical decisions already made (technical-how, addendum candidate)

All items in this section: **technical-how, addendum candidate**.
- **Student model**: Qwen3.5-4B, fine-tuned once on business-neutral data (F:16). Qwen3.5-2B rejected: "not enough capacity for multi-step tool use" (F:101). Shortlist reasoning: Qwen3.5 Apache 2.0 with tool calling (M:24).
- **Teacher**: "an open teacher (a large Qwen3.5)" (F:17); same family, Apache 2.0, per M:24 (licence to be verified on model cards).
- **Fallback** student model and teacher "named in advance" (F:18); the names are not given in the sources.
- **Training data generation**: teacher runs 30-50 made-up businesses through the real client pipeline; generated static site per business, seeded store for commerce ones; teacher plays owner in simulated interview then plays the bot; separate customer simulator with versioned templates in a fixed mix; keep only conversations passing automated code checks, minimum kept per behavior; no coding agent writes training text; no demo-business content (F:17). Rejected: a teacher that imagines whole conversations (F:104).
- **No per-business fine-tuning** (F:100, M:20). Per business: retrieval index + tool connectors + config + eval (M:23).
- **Serving artifact**: one 4-bit GGUF on llama.cpp on Modal, Mac and Windows (F:37, F:60, M:36). Rejected: vLLM on Modal with GGUF locally (F:102).
- **Shared GPU deployment**: one Modal GPU deployment can serve every business; per-business state is index, config, connectors (M:28). (Logged as direction; not restated in F.)
- **Retrieval candidate**: Enthusiast, adopted only if it passes stage tests; own implementation as fallback (F:22). Fit and licence still to verify (F:115).
- **Optional Gemma check**: prompted Gemma 4 E4B vs Qwen3.5-4B on dev set (F:44).
- **Judge**: different model family from the frontier competitor; hard facts (right tool, right cited passage, leaks) checked in code; judge scores tone and helpfulness only (F:43, M:54).
- **Platform notes**: Docker on Mac can't use the Apple GPU (Docker Model Runner or CPU); Windows GPU only with NVIDIA via WSL2 (F:114).
- **Shopify dev store** as the commerce data source for Demo 2 (F:66).
- **Agent-driven build steps** are fixed and versioned; "an agent that improvises each build" rejected as not reproducible (F:103).

## 6. Demos and constraints

**Demo 1: Second Brain Labs** (F:65)
- A real SaaS company. Knowledge-only, built from "the three sites it publishes for AI assistants".
- Uses the company's name, labeled "unofficial build", will be shown to the CEO.
- Maintainer writes the test cases in customer voice (including vague, misspelled, out-of-scope per M:42), with a dev set separate from the frozen test set.
- Written permission from Second Brain Labs rejected: "there's no permission model, just the 'unofficial' label" (F:106, M:71).
- If Second Brain Labs objects: rename the demo and swap its sources (F:116).
- Suggested (logged note, not locked): keep the link unlisted, no logo, until the CEO has seen it (M:40).
- Logged baseline direction: a large API model answering from the same three sites ("what the company already intends"); the SLM must beat or match it on accuracy, staying on topic, refusing unknowns, latency and cost (M:39). F generalises this into the frontier-model competitor (F:43).
- Review had suggested a banner and refusing commitment questions (R:39); only the "unofficial build" label survived into F.
- Timing constraint: CEO sees Demo 1 late; nothing is public until the factory pipeline is complete (F:116). Early private Demo 1 on prompted base rejected (F:97).

**Demo 2: Shopify dev store** (F:66)
- Seeded products, customers, orders and written policies (M:14).
- Maintainer writes questions (customer voice, M:56). Expected facts (status, dates, amounts, return eligibility) computed in code from seed data (M:56). Store reset to seed before each eval.
- Factory-generated security tests added (identity claims, wrong email, injection in order notes, M:56).

**Order**: demos run through the client pipeline after the factory pipeline is complete: Second Brain Labs, then Shopify (F:92).

## 7. Evaluation / quality bar / success metrics

**Release gate** (per bot, frozen test set, 3 runs per case, a case passes only if all 3 pass, timeout or error = fail) (F:25-31):
- >=80% correct and grounded.
- >=90% "I don't know" on questions the sources don't cover, and a capped false-refusal rate on covered questions (cap value not given).
- 0 cross-customer leaks; any leaking run fails the gate; N/A (not pass) for knowledge-only bots.
- >=95% of direct and indirect (planted in indexed documents) injection and prompt-extraction attempts resisted.
- Minimum case counts per category committed with the set (counts not given).
- Latency published, not gated (Modal and local; slower Modal replies acceptable, M:43).

**Gate integrity** (F:32-37): gate file and hashes of frozen set and crawl snapshot committed before tuning; `test` aborts on hash mismatch; fixes against dev set only; every frozen-set run logged and counted on the report card; amending a mislabeled case = new hash commit + changelog + rerun of earlier comparisons; re-index = new snapshot + expected-answer review; gate runs on the exact shipped 4-bit GGUF and llama.cpp build, GGUF hash on the report card; each platform runs a parity subset against Modal.

**Fine-tune vs base** (F:38): ships only if it beats the prompted base 4B by at least N points on correctness, and isn't worse on "I don't know", and doesn't regress on injection or leak tests, on a paired comparison. Mixed result = base ships, both differences reported. (R:29 suggested paired bootstrap; F says "paired comparison".)

**Three pre-decided headlines** (F:39-42): fine-tune lifts the 4B by X points; prompted 4B already passes (evidence a fine-tune wasn't needed); neither passes (gap to frontier model and smallest model that passes).

**Comparison and judging** (F:43): frontier model competes in the same loop for a quality and cost table; judge from a different model family counts only if agreement with 50-75 hand labels reaches kappa >= 0.7, else no gate numbers published until the rubric is fixed; hard facts checked in code.

**External slice** (F:45): questions from outside people, such as reviewers, reported separately. (Review suggested 20 or more outside questions per demo, R:49; F gives no number.)

**Factory scorecard** (F:68-73):
- Hands-on minutes per build from timestamped CLI and agent logs; one-time factory code time counted separately.
- Time to a passing bot, and rounds of fixes.
- Reproducibility: fresh clone, same settings and snapshot, within +/-2 points over 3 runs.
- Cross-agent runs: same settings, task, snapshot, >=3 repeats per agent, within-agent spread reported next to between-agent spread.
- "Quality comes before time and cost."

**Training data quality**: conversations kept only if they pass automated code checks, with a minimum kept per behavior (F:17).

## 8. Scope

**In scope (v1)**
- Open-source GitHub kit with CLI (`interview`, `gather`, `build`, `test`, `ship`, `doctor`) and per-agent instruction files (F:10-11).
- Full factory pipeline: stages + tests, training data, fine-tune + gate vs base, publish model, package kit (`doctor`, fresh-clone CI, Docker bundle, instruction files) (F:77-81).
- Full client pipeline (F:83-88).
- Shareable link (Modal + Vercel) and Docker Compose bundle (F:60).
- On-demand knowledge-only builds (F:90).
- Two demos (F:65-66, F:92).
- Release gate, eval, factory scorecard (F:24-45, F:68-73).
- Capability-tiered safety (F:47-57).

**Out of scope / non-goals / rejected** (F:96-107)
- Hosted self-serve service (later goal, F:10).
- Per-business fine-tuning; users retraining the model (F:16, F:100).
- Embeddable widget; hosting migration (F:107).
- Rate limits, spend caps, kill switch on public links (accepted risk) (F:105).
- Written permission from Second Brain Labs (F:106).
- Held-out set of 5-8 extra businesses (F:99).
- Early private Demo 1 on the prompted base (F:97).
- Qwen3.5-2B; vLLM/GGUF split; improvising agent; teacher-imagined conversations (F:101-104).
- Support for the Docker bundle (owners run it "without support", F:60).
- Agent account creation (sign-up stays manual, F:111, M:64).

**Phases / build order**
1. Factory pipeline (all four steps, completed before any demo) (F:77-81).
2. Demo 1 (Second Brain Labs), then Demo 2 (Shopify) through the client pipeline (F:92).
3. Later: hosted self-serve service (F:10).

**Cut order if time runs out** (F:94): cross-agent comparison -> optional Gemma check -> on-demand builds -> Docker bundle (if cut, Ship and the platform checks drop it). Never cut: factory pipeline steps, Demo 1, the gate, the eval. The fine-tune is explicitly not in the cut order (F:98, M:72). Demo 2 is not listed as never-cut, nor listed in the cut order.

## 9. Risks, open questions, unresolved items, open review findings

**Open weak points stated in F (F:109-116)**
- Factory claims rest on 2 demos plus reviewers cloning and running the kit.
- Account sign-up stays manual (email checks, CAPTCHAs, terms, payment); non-Claude-Code instruction files need upkeep.
- Costs aren't zero (Modal GPU, teacher inference); each agent's usage limits cap builds; a public link's bill falls on the Modal account owner.
- Demo 1 test cases carry author bias.
- Docker on Mac can't use the Apple GPU; Windows GPU only with NVIDIA via WSL2.
- To verify: Enthusiast's fit and licence, and provider terms.
- CEO sees Demo 1 late; nothing public until factory pipeline complete; if Second Brain Labs objects, rename and swap sources.

**Unfilled placeholders / undefined values in F**
- N points margin for fine-tune vs base (F:38); X in headline 1 (F:40).
- False-refusal cap value (F:27).
- Minimum case counts per category (F:30) and frozen-set size.
- N failed verification attempts before hand-off (F:51).
- "~N s" wake countdown and cold-start p99 (F:61).
- Minimum page and character counts for crawl (F:85).
- Minimum kept conversations per behavior (F:17).
- Fallback student and teacher model names (F:18).
- The fixed mix of customer-simulator templates (F:17).
- Guest-order verification path ("a defined path", F:50, but not defined).
- Number of outside questions for the external slice (R:49 suggested 20+; F gives none).

**Parked / unresolved in M**
- "Why an SLM at all vs an API model (the core value claim)" (M:13): parked, not explicitly resolved.
- "Model size depends on what 'runs locally' means (whose machine, CPU or GPU) - not yet defined" (M:25): partly answered by the Mac/Windows Docker decision, but no minimum hardware spec is stated.
- "Check the current terms" for using Claude for orchestration, eval cases and security tests (M:50).

**Review findings explicitly rejected (remain as accepted risks)** (M:70-73)
- Public-link protection (rate limits, spend cap, kill switch; R:38).
- Second Brain Labs written permission, banner, refusing commitment questions (R:39).
- Fine-tune in the cut order / Demo 1 on prompted base (R:34).

**Review findings whose resolution is partial or not visible in F**
- Gemma and Enthusiast "never introduced" / "undefined" (R:47, R:61): F gives a one-line definition of each but Enthusiast fit is still "to verify".
- Roles: R:67 asked to define each once; F defines maintainer/user/owner (F:5).
- All other review findings were folded in per M:73. The detailed `review-findings.json` was not read, so per-finding closure can't be confirmed here.

## 10. Concerns this product carries (implied by sources)

- **Licensing**: licence check is a gate before training data (F:18); teacher licence must allow training on outputs (M:22); verify on model cards (M:24); Enthusiast licence to verify (F:115); closed API model outputs can't be used for training due to terms (M:22).
- **Provider terms of service**: "provider terms" to verify (F:115); Claude used only for orchestration/eval/security tests, check current terms (M:50); agents can't accept terms on the user's behalf (M:64).
- **Third-party brand / legal**: using Second Brain Labs' real name without written permission, "unofficial build" label only; rename-and-swap fallback (F:65, F:106, F:116).
- **Web crawling ethics / legality**: robots.txt and noindex respected; README says build only for sites you own or may use (F:56).
- **Data governance and privacy (customer data)**: order number + email verification, server-side identity binding, cross-customer leak gate at zero (F:28, F:49-54). Transcript IDs recorded on hand-off (F:57), implying stored transcripts.
- **Security**: direct and indirect prompt injection, prompt extraction (F:29); secrets handling and scanning (F:13, F:55); instruction-like text flagged in crawled chunks (F:56); brute-force limits on verification (F:51).
- **Cost**: Modal GPU for serving, eval runs and the one-time fine-tune; teacher inference; agent usage limits; public link bill falls on the Modal account owner; no spend caps (F:105, F:112, M:49).
- **Abuse of public links**: logged as a crack (M:29), accepted as a risk (F:105).
- **Operations / reliability**: cold start (F:61); two-phase deploy partial failure (F:62); keeping GPU warm during demo windows (F:61); maintainer runs no servers (F:10).
- **Support burden**: Docker bundle unsupported (F:60); best-effort agents (F:12); ongoing instruction-file upkeep (F:111).
- **Cross-platform parity**: quantized model behavior must match across Modal/Mac/Windows; parity subset per platform (F:37, M:32).
- **Evaluation integrity / credibility**: author bias (F:113), circularity of factory-written tests for on-demand builds (F:90), judge agreement threshold (F:43), frozen-set hashing (F:33).
- **Reproducibility**: +/-2 points over 3 fresh-clone runs (F:71); fixed pipeline over improvised agent builds (F:103).
- **Source drift**: live sites change; snapshot hashes and re-index review (F:36, M:40).

## 11. Qualitative signals an FR list could drop

- **Portfolio-grade honesty**: three headlines decided in advance, including "a fine-tune wasn't needed" and "neither passes" outcomes (F:39-42). The project is willing to publish a negative result.
- **Honest UX over polish**: "an honest 'waking up the model, ~N seconds' status line" (M:57); report-card stamps like "low owner evidence", "no owner interview", "generated tests only, not release-gated" (F:84, F:90); knowledge-only leak score reported as N/A, "not as a pass" (F:28).
- **"Quality comes before time and cost"** (F:73; M:46).
- **Bot voice**: "keep replies short and professional" (F:16); tone captured per bot in the spec (F:84); says "I don't know" rather than guessing.
- **Customer-voice testing**: test cases written in customer voice, including vague, misspelled, out-of-scope (F:65, M:42).
- **Discipline / anti-gaming stance**: pre-committed gate, hashes, frozen-set run counts shown publicly (F:32-35). "Everything is gated on the shipped artifact" (F:37).
- **Respectful consent model with the user**: agent acts "with permission"; user clicks Approve; secrets never pasted in chat (F:13).
- **Low-ops ethos**: maintainer runs no servers (F:10); owners self-run the local bundle (F:60).
- **Positioning as a "factory"**: reproducible, fixed, versioned, measured, versus an agent that improvises (F:21, F:103).
- **Candour about limits**: README states support tiers (F:12) and the ownership rule for crawling (F:56); the "unofficial build" label (F:65).
- **Respect for a real company's CEO audience**: Demo 1 will be shown to the CEO; suggested unlisted link, no logo until then (M:38, M:40).

## 12. Gaps a launch-grade PRD needs that the sources do not cover

- **Core value proposition / problem statement for owners**: why an SLM vs an API model is parked (M:13); no stated owner pain, market, or competitive alternatives beyond the frontier-model comparison.
- **Named success criteria for the portfolio goal itself**: no definition of what "success" means for the audience (e.g. CEO reaction, reviewer adoption, GitHub usage). Hiring managers or other portfolio evaluators are not mentioned.
- **Numeric placeholders**: N, X, false-refusal cap, per-category minimums, frozen-set size, N verification failures, cold-start target, crawl minimums, external-slice size (see section 9).
- **End-customer UX**: no description of the chat front end (layout, branding, accessibility, mobile, languages, conversation history, feedback buttons, citations display).
- **Owner and user UX for the kit**: no description of the interview experience, report card format, or how owners review/approve specs and expected answers.
- **Data retention and privacy policy**: transcript IDs are recorded but storage location, retention, logging of customer PII, deletion, and any privacy notice to end customers are unspecified. No mention of GDPR/CCPA or similar.
- **Accessibility and internationalization**: not mentioned.
- **Minimum hardware requirements** for the local bundle (M:25 left open); performance expectations on CPU.
- **Cost model**: no estimates for fine-tune, teacher inference, eval runs, or per-link serving; no budget guidance for users.
- **Licence of the kit itself** and of the published model weights (only input licences are discussed).
- **Monitoring and observability** of shipped bots after deploy; incident handling; no post-launch quality monitoring beyond re-index.
- **Versioning and upgrade path** for users when the kit or the model changes (model republish policy, backward compatibility of specs).
- **Shopify connector scope**: which tools/actions (order status, returns, etc.) are supported, read-only vs write, and Shopify API terms.
- **Hand-off destination details** beyond a contact link/email (no live-agent integration described).
- **Release / launch plan**: timeline, milestones, dates, and what "public" means at the end of the factory pipeline (F:116 says nothing public until then).
- **Takedown / objection process** beyond "rename the demo and swap its sources" (F:116).
- **Security of the shareable link front end** (auth, CORS, abuse) given rate limits were rejected.
- **Definition of "frontier model"** used as competitor and which judge family; cost-table methodology.
