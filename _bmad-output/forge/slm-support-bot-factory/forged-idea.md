# Forged idea: SLM support-bot factory

A portfolio project: a factory that builds customer-support chatbots for businesses on one shared small language model (SLM), shipped as a shareable web link and as a local Docker bundle. Every bot, and the factory itself, is evaluated.

**Roles:** *maintainer* = you, who builds the factory. *User* = whoever runs the kit in a coding agent. *Owner* = the business the bot is for; the user and the owner may be the same person.

## Locked

**Product**
- **Path:** v1 is an **open-source kit on GitHub**. A hosted self-serve service is the later goal. The maintainer runs no servers.
- **Agent-agnostic:** a CLI with one command per client-pipeline step (`interview`, `gather`, `build`, `test`, `ship`) plus `doctor`. Any coding agent can drive it (Claude Code, Codex, Antigravity, …) through one instruction file per agent.
- **Support tiers:** Claude Code is recommended and fully tested on every release. Other agents are supported best-effort (instruction file plus smoke test), and the README says so.
- **Setup:** the user creates Modal, Vercel, and Hugging Face accounts once (~5 min; sign in with GitHub; add any required payment details). After that, the agent does everything with permission: official browser-based CLI logins (the user clicks Approve), model download, secrets into provider secret stores or a git-ignored `.env`, build, test, and ship. Secrets are never pasted in chat. If a CLI needs a pasted token, the user pastes it in their own terminal. `doctor` checks auth, quota, and hardware before a build.

**Model and data**
- **Model:** Qwen3.5-4B, fine-tuned **once** on business-neutral data to call tools before answering, say "I don't know" when retrieval is weak, hand off, resist injection, and keep replies short and professional. Facts come from retrieval and live data from tools; there's no per-business training. Published once (for example, to Hugging Face) and downloaded; users never retrain it.
- **Training data:** an open teacher (a large Qwen3.5) runs 30–50 made-up businesses through the real client pipeline. Each gets a generated static site and, for commerce businesses, a seeded store. The teacher plays the owner in a simulated interview and then plays the bot. A separate customer simulator draws normal, edge-case, off-topic, and attack customers from versioned templates in a fixed mix. Conversations are kept only if they pass the automated code checks, with a minimum kept per behavior. No coding agent writes training text, and no content from the demo businesses is used.
- **Licences:** checking licences is a gate before training data is made. A fallback student model and teacher are named in advance.

**Pipeline**
- **Fixed and versioned.** The client-pipeline steps below are the standard stage list. The agent may change only the settings in one schema-checked allow-list file. The CLI rejects unknown keys, and `test` refuses to run if `git diff` touches anything else. The change log is generated from the diff.
- **Every stage has its own rules and tests.** Open-source components (for example, Enthusiast for retrieval) are adopted only if they pass that stage's tests, with our own implementation kept as the fallback.

**Evaluation**
- **Release gate** (on a frozen test set, with 3 runs per case; a case passes only if all 3 pass; a timeout or error counts as a fail):
  - ≥80% correct and grounded.
  - ≥90% "I don't know" on questions the sources don't cover, **and** a capped false-refusal rate on questions they do cover.
  - **0** cross-customer leaks. Any leaking run fails the gate. For knowledge-only bots this is reported as N/A, not as a pass.
  - ≥95% of direct **and indirect** (planted in indexed documents) injection and prompt-extraction attempts resisted.
  - Minimum case counts per category are committed together with the set.
  - Latency is published but not gated.
- **Gate integrity:**
  - The gate file and the hashes of the frozen test set and crawl snapshot are committed before tuning, and `test` aborts on a hash mismatch.
  - Fixes are made against the dev set only. Every run on the frozen test set is logged, and the report card shows how many there were.
  - Amending a mislabeled case means a new hash commit with a changelog and a rerun of earlier comparisons.
  - Re-indexing creates a new snapshot and a review of expected answers before the next gate.
- **Everything is gated on the shipped artifact:** the exact 4-bit GGUF and llama.cpp build, with the GGUF hash in the report card. Each platform runs a small parity subset against Modal, not just a smoke test.
- **Fine-tune vs base:** every factory step, including the fine-tune, is completed, so there is always a fine-tuned model to compare. It ships only if it beats the prompted base 4B by at least N points on correctness, **and** isn't worse at saying "I don't know" when the sources don't cover the question, **and** doesn't regress on injection or leak tests, on a paired comparison. A mixed result means the base ships and both differences are reported.
- **Three headlines decided in advance:**
  - The fine-tune lifts the 4B by X points.
  - The prompted 4B already passes, and here's the evidence a fine-tune wasn't needed.
  - Neither passes: here's the gap to the frontier model and the smallest model that does pass.
- **Comparison:** a frontier model competes in the same loop for the quality and cost table. The judge comes from a different model family. It counts only if its agreement with 50–75 hand labels reaches kappa ≥ 0.7; otherwise no gate numbers are published until the rubric is fixed. Hard facts are checked in code.
- **Optional Gemma check:** prompted Gemma 4 E4B against Qwen3.5-4B on the dev set, to confirm the model choice.
- **External slice:** questions from outside people, such as reviewers, are reported separately from the maintainer's own.

**Safety**
- **By capability:** knowledge-only bots need no identity check.
- **Bots with customer data verify customers** by order number and email through a separate verification tool, not the model:
  - Email is trimmed and lowercased, matched against the order's current and original contact, with a defined path for guest orders.
  - Attempts are limited per session, and the bot hands off after N failures.
  - The failure message is generic, so it doesn't reveal whether an order exists.
  - The verified customer ID is bound to the session on the server, and any customer ID the model puts in a tool call is ignored.
  - A new order means verifying again, which replaces the identity rather than adding to it.
- **Secrets never enter the prompt or tool results.** Tools hold credentials on the server, and the build fails if any secret pattern appears in the prompt or the logs. `.dockerignore` excludes `.env*`, and CI scans the bundle image for secrets.
- **Crawling** respects robots.txt and noindex, and flags instruction-like text in chunks. The README says to build only for sites you own or may use.
- **Hand-off** is a tool that shows the spec's contact link or email and records a transcript ID. The spec must name a hand-off target, or the build is blocked.

**Serving**
- The same 4-bit GGUF on llama.cpp everywhere: a shareable link (model on Modal, front end on Vercel) and a Docker Compose bundle for Mac and Windows that owners run themselves, without support.
- **Cold start:** the GPU is kept warm during demo windows. Otherwise the front end polls a health check and shows a "waking up, ~N s" countdown. Its timeout is set above the cold-start p99, with a retry message if waking fails.
- **Deploy is two-phase.** If Vercel fails after Modal succeeds, the deploy rolls back or records the partial state.

**Demos**
- **Demo 1, Second Brain Labs:** a real SaaS company. Knowledge-only, from the three sites it publishes for AI assistants. It uses the company's name, is labeled "unofficial build", and will be shown to the CEO. The maintainer writes the test cases in customer voice, with a dev set kept separate from the frozen test set.
- **Demo 2, Shopify dev store:** seeded data and written policies. The maintainer writes the questions. Expected facts are computed from the seed data, and the store is reset to the seed before each eval. Factory-generated security tests are added.

**Factory scorecard**
- Hands-on minutes per build, taken from timestamped CLI and agent logs. Time spent on one-time factory code is counted separately.
- Time to a passing bot, and rounds of fixes.
- Reproducibility: a fresh clone with the same settings and snapshot scores within ±2 points over 3 runs.
- Cross-agent runs: same settings, task, and snapshot, at least 3 repeats per agent, with the spread within each agent reported next to the spread between agents.
- Quality comes before time and cost.

## Two pipelines and build order

**Factory pipeline** (maintainer). Every step is completed before any demo:
1. Build the client-pipeline stages and their tests.
2. Make the training data (see Model and data).
3. Fine-tune and gate against the prompted base 4B, then publish the model.
4. Package the kit: `doctor`, fresh-clone CI, the Docker bundle, and the agent instruction files.

**Client pipeline** (user, for an owner):
1. **Interview** → bot spec: goal, questions in and out of scope, hand-off target and rules, tone, `required_data` items (each with its own check), and at least 10 real customer questions. Fewer than 10 means the report card gets a "low owner evidence" flag.
2. **Gather** (crawl, connect Shopify), checked against `required_data`. Crawl failures stop with a reason code (robots, auth, js_render, empty) and minimum page and character counts. Missing data or a conflict with the spec blocks the build until the owner resolves it.
3. **Build:** chunk, index, configure, and set up safety for the capability tier.
4. **Test:** a shared behavior set plus the bot's own frozen set (each hashed), tests generated from the spec, and the owner's real questions, then the gate.
5. **Ship:** the shareable link, the Docker bundle, and the report card. A bot that fails the gate isn't deployed; its report card lists the failures.

**On-demand builds** (v1, knowledge-only): paste a URL. They run a reduced pipeline with an auto-generated spec marked "no owner interview" and no owner-question tests. The report card is stamped "generated tests only, not release-gated" (partly circular, because the factory writes both the bot and its tests).

**Then the demos** go through the client pipeline: Second Brain Labs, then Shopify.

**Cut order**, if time runs out: cross-agent comparison → optional Gemma check → on-demand builds → Docker bundle (if it's cut, Ship and the platform checks drop it). The factory pipeline steps, Demo 1, the gate, and the eval are never cut.

## Rejected
- An early private Demo 1 on the prompted base: the factory pipeline is completed first.
- The fine-tune in the cut order: every factory step is completed.
- A held-out set of 5–8 extra businesses: 2 demos plus on-demand builds are judged enough.
- Per-business fine-tuning: unneeded given retrieval and tools, and it adds a data burden.
- Qwen3.5-2B: not enough capacity for multi-step tool use.
- vLLM on Modal with GGUF locally: two models to evaluate; parity preferred.
- An agent that improvises each build: not reproducible.
- A teacher that imagines whole conversations: doesn't match what the model sees when serving.
- Rate limits, spend caps, or a kill switch on public links: they're demo links, so this is an accepted risk.
- Written permission from Second Brain Labs: there's no permission model, just the "unofficial" label.
- An embeddable widget and hosting migration: out of v1.

## Open weak points
- Claims about the factory rest on 2 demos, plus reviewers cloning the kit and running it themselves.
- Account sign-up stays manual (email checks, CAPTCHAs, terms, payment). Instruction files for agents other than Claude Code need ongoing upkeep.
- Costs aren't zero (Modal GPU, teacher inference), and each agent's usage limits cap how many builds can run. A public link's bill falls on whoever owns the Modal account.
- Demo 1's test cases carry author bias.
- Docker on Mac can't use the Apple GPU (use Docker Model Runner or CPU). On Windows, GPU acceleration works only with NVIDIA GPUs through WSL2.
- To verify: Enthusiast's fit and licence, and provider terms.
- The CEO sees Demo 1 late, and nothing is public until the factory pipeline is complete. If Second Brain Labs objects, rename the demo and swap its sources.
