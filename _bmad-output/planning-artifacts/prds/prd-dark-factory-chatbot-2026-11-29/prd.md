---
title: "PRD: SLM Support-Bot Factory"
status: final
created: 2026-11-29
updated: 2026-12-03
---

# PRD: SLM Support-Bot Factory

## 0. Document Purpose

This PRD defines v1 of the SLM Support-Bot Factory for the architecture, UX, and epic-planning steps that follow. It builds on the hardened forge brief (`_bmad-output/forge/slm-support-bot-factory/forged-idea.md`) and the decisions made in this PRD session, all logged in `.memlog.md`. Features are grouped in §4, with functional requirements (FRs) numbered globally. Terms in §3 are used exactly as defined. Inferred points are tagged `[ASSUMPTION]` inline and collected in §11. Technical how-to, such as the model, serving stack, retrieval design, and auth mechanics, lives in `addendum.md`.

## 1. Vision

The SLM Support-Bot Factory is an open-source kit that installs in one click and runs inside a coding agent such as Claude Code, Codex, or Antigravity. It builds customer-support chatbots for a business. Every bot runs on one shared, fine-tuned small language model rather than a paid frontier API. The factory interviews the builder about their business and gathers what the bot needs to know. It then builds, tests, and ships the bot as a shareable link, a local Docker bundle, or both. If the builder opts in, it also pushes the project to a new GitHub repo.

Support bots built on GPT or Claude APIs cost a lot to run. Without real AI-engineering skill behind them, they often come out as "AI slop": confident, ungrounded, and unsafe. The factory exists to fix both problems. A bot should cost far less to run than an API-built one. The demo bots show, in public, that it can do so at the same quality; builders' own bots are held to the release gate's fixed thresholds. Every bot should also ship with the engineering that most builders skip, already built in: a structured interview, safety scaled to what the bot can do, and a release gate the bot must pass before it ships.

It serves anyone who needs a support bot and can't afford to get it wrong. That includes solo developers, agencies building bots for clients, small SaaS teams, and business owners who know their customers but not engineering. The builder's own steps are few: they answer a plain-language interview, hand over the documents and data the agent asks for, create or sign in to accounts in the agent's browser, pick preferred replies for optimization if they want to, and approve the bot website's design. The agent does everything else.

The demo bots prove the "same quality" claim. Each is benchmarked head-to-head against a Gemini 4 API bot, so any reviewer can check it. Builders' own bots skip that comparison, because it would need a paid API key. They still have to pass the factory's release gate.

v1 is honest about what it is. Every bot it generates is a demo-mode bot: fully built and tested, but not yet for real customer data. The README lists exactly what a later version adds before bots can use real customer data (FR-66).

## 2. Target User

### 2.1 Jobs To Be Done
- **Builder** (a solo developer, an agency, a small SaaS team, or a non-technical business owner): *"My customers keep asking the same questions. I want a support bot that answers correctly from my own documents, admits when it doesn't know, and never leaks one customer's data to another. I don't want to pay frontier-API running costs or become an AI engineer to get it."*
- **Reviewer or hiring manager:** *"I want evidence I can check myself that this person ships rigorous AI. That means working demos, report cards, a head-to-head against a frontier model, and a commit history that shows how it was built."*
- **End customer:** *"I want a fast, correct answer with its source. If the bot can't help, I want to reach a human without starting over."*

### 2.2 Non-Users (v1)
- Businesses that need a production-ready bot. Every v1 bot is a demo-mode bot (FR-50).
- Businesses that need a bot to act on data (refunds, cancellations, or account changes), beyond preparing a refund request for human review.
- Businesses whose customers don't speak English.
- Teams that want an embeddable website widget or a hosted self-serve service.

## 3. Glossary
- **SLM:** small language model, a model small enough to run on a laptop (here Qwen3.5-4B).
- **CLI:** command-line interface, the `factory` commands the coding agent runs.
- **CI:** continuous integration, the automatic tests GitHub runs on every change.
- **Factory:** the open-source kit this PRD defines. It runs inside a coding agent and builds bots through the pipeline.
- **Builder:** the person who uses the factory to create a bot, such as a developer, an agency, a SaaS team, or a business owner.
- **End customer:** the person who chats with a shipped bot.
- **Coding agent:** the AI agent that runs the factory, such as Claude Code, Codex, or Antigravity (FR-1).
- **Pipeline:** the fixed sequence of pipeline stages from install to ship.
- **Pipeline stage:** one step of the pipeline, with its own rules, tests, and definition of done (FR-61).
- **Bot:** one customer-support chatbot produced by the factory for one business.
- **Bot spec:** the confirmed result of the interview. It holds the bot type, goal, scope, hand-off target, tone, required data, and customer questions.
- **Bot type:** one of four types, each a combination of business (SaaS or e-commerce) and data access (knowledge bot or customer-data bot).
- **Knowledge bot:** a bot that answers only from the knowledge snapshot. It has no customer data.
- **Customer-data bot:** a bot that also answers from a verified customer's own records, through a live-data connection.
- **Shared model:** the single fine-tuned small language model every bot runs on. It's trained once by the maintainer.
- **Bot adapter:** a per-bot DPO (direct preference optimization) fine-tune on top of the shared model, kept only if it earns its place (§4.5).
- **Preference pair:** two candidate replies to one dev-set question, where the builder or the agent marks the preferred one.
- **Optimization:** the pipeline stage that improves a bot through per-bot rules and DPO before the release gate.
- **Knowledge snapshot:** the versioned, hashed index of a bot's gathered sources.
- **Live-data connection:** a read-only connection to per-customer data, such as Shopify orders.
- **Coverage check / coverage gap:** the check of supplied data against each capability, and a capability or question the data can't support.
- **Hand-off target:** the human contact (a link or an email) that the bot hands customers to.
- **Read-back:** the plain-language summary of the bot spec the builder must confirm before the interview ends.
- **Release gate:** the fixed thresholds every bot must pass before it ships (FR-31).
- **Gate file:** the committed file that holds a bot's gate thresholds and its frozen-set and snapshot hashes. Its commit is the gate baseline that FR-62 diffs against.
- **Shared behavior patterns:** the factory's public list of standard customer behaviors to test, such as "asks which AI it is". Each bot's exam gets freshly worded questions from them (FR-30). They're different from the lab's private shared behavior set, which is used only to test the shared model (FR-54).
- **Frozen test set / dev set:** the hashed set the gate scores against, and the separate set that fixes are tuned on. The frozen test set is also called **the exam**; the two names mean the same thing. Its committed hashes are the gate inputs (`gate_inputs` in the architecture).
- **Parity:** used in two senses, always named in full: **local parity** (the builder's machine gives the same results as the GPU run, FR-35) and **Gemini parity** (the demo bots match a Gemini 4 bot, FR-55).
- **Model work:** all compute spent building a bot (build jobs, test generation, training and exam runs), as opposed to hosting it (FR-68).
- **Exam vault:** a second compute workspace, administered only by the builder, that holds the frozen test set. The agent can ask it to write and run the exam but gets back only scores (FR-30).
- **Report card:** the plain-language result sheet each bot ships with (FR-42).
- **Factory scorecard:** the published measures of the factory itself (FR-60).
- **Deployment target:** the local Docker bundle, the live build, or both.
- **Local Docker bundle:** a Docker Compose package of a bot that the builder runs on Mac or Windows.
- **Compute provider:** the GPU cloud account a builder uses for DPO, gate runs, and hosting the model in a live build. Modal is recommended, for its $30 of free credits every month. Google Cloud is also supported in v1, and other providers can be added (FR-4).
- **Credit cap:** the most the agent may spend on the builder's compute provider, approved by the builder (FR-68).
- **Live build:** a hosted bot reached by a shareable link, with the model on the compute provider and the bot website on Vercel.
- **Bot website:** the customer-facing chat site of a live build, designed to the builder's description and approved by them.
- **Demo mode, demo-mode bot, demo bot:** every bot the v1 factory generates runs in **demo mode**, a labeled mode on test data (FR-50), so every v1 bot is a **demo-mode bot**. The two **demo bots** are different: they are the maintainer's showcase bots, Second Brain Labs and the Shopify dev store (§6.1).

## 4. Features

The builder pipeline runs in this order. FR-61 fixes it as versioned stages:

**Install and setup** (§4.1) → **Interview** (§4.2) → **Data gathering** (§4.3) → **Build** (§4.4) → **Test generation** (FR-30) → **Optimization** (§4.5) → **Release gate** (§4.6; back to optimization up to 3 times) → **Ship** (§4.7: website, deploy, report card, GitHub push)

§4.8 covers how a shipped bot behaves. §4.9 and §4.11 are maintainer obligations the builder never sees, and §4.10 governs every stage.

### 4.1 Install & Setup

**Description:** The builder installs the factory with one action, sees what their machine and accounts need, and ends up with a deployment target that can run (FR-1 to FR-6). Every builder needs a GPU compute provider for the per-bot DPO: Modal is recommended, because it's free and comes with $30 of free credits, and alternatives such as Google Cloud are supported.

**Functional Requirements:**

#### FR-1: One-click install
The builder can install the factory and the shared model with a single action from inside a supported coding agent. Claude Code is the recommended agent; Codex, Antigravity, and others are best-effort.

**Consequences (testable):**
- After the install action, the builder performs no further manual step before the interview starts, apart from confirming their coding agent's own install prompt where the agent requires one.
- The install works in Claude Code on every release. Each best-effort agent has its own instruction file and a smoke test.
- Every factory release runs the full pipeline from a fresh clone, driven by a scripted builder with test accounts and stored test secrets, in Linux CI with GPU access on Modal. Mac and Windows are covered by a manual release checklist that runs the FR-35 parity subset.
- `[ASSUMPTION: no Hugging Face account is needed, because the shared model is a public download. To be verified in architecture.]`

#### FR-2: Download size disclosure
Before any large download, the agent tells the builder the total size and what it's for. The shared-model download starts before the first interview question, and the interview continues while it runs.

**Consequences (testable):**
- No download over 100 MB starts until its size has been shown to the builder.
- Before the shared-model download starts, the agent checks that the disk has room for it plus a margin. If it doesn't, the agent says how much space to free, and the download waits.
- The interview stays usable while the downloads run.
- If a download fails, the builder is told why, and it retries with backoff without restarting the interview. A download retries at most 3 times, then stops with the reason and offers to try again later.
- A build that needs the local model starts only after the download completes. Until then, the agent shows the download's progress, and the builder can pause (FR-13).
- If the builder chooses the live build only, or the machine fails the FR-3 check, the download pauses. Its partial files are kept in case the local target is added later.

#### FR-3: Pre-build health check (`doctor`)
Before the build stage, `doctor` checks the following and marks each one pass or fail: sign-in for every selected account, remaining compute-provider credits and free-tier quota, and the hardware and software needed to run the bot locally.

**Consequences (testable):**
- Each requirement (for example memory, disk space, and Docker) is shown with a pass or fail against the builder's machine.
- The hardware display states the platform limits in plain language. On a Mac, Docker runs the model on the CPU only, with no Apple GPU. On Windows, GPU acceleration works only with NVIDIA GPUs, through WSL2.
- A failed account check stops the pipeline before the build and tells the builder what to fix.
- If the credits can't cover the DPO estimate, `doctor` warns the builder, and the FR-27 shortfall path applies. The credit check fails, and stops the pipeline, only if the credits can't cover the reserved gate and hosting share (FR-68).
- `doctor` lists every prerequisite outside the one-click install, such as Docker Desktop, WSL2 on Windows, and GPU drivers. It says which ones the builder's choices need, and notes Docker Desktop's license terms for larger companies.
- If the machine fails the check, the local Docker bundle can't be chosen as a deployment target, and the live build is offered instead (FR-6).

#### FR-4: Compute-provider sign-in, and the optional live build
Every builder signs in to a GPU compute provider, because the provider runs the per-bot DPO. Modal is the recommended provider, and the agent presents it as free because its $30 of free credits cover the default path. v1 also supports Google Cloud. Any other provider can replace Modal once the factory has an adapter for it that passes the capability checklist: GPU jobs, scale-to-zero GPU hosting, a single-writer front desk with a persistent store, a separate exam-vault space with an endpoint-only key, a run with no internet access, secrets, and spend reporting. The Vercel sign-in happens only if the builder chose a live build (FR-14).

**Consequences (testable):**
- Before the Modal sign-in, the agent tells the builder that Modal is free, that it comes with $30 of free credits every month, and what those credits are used for.
- If the builder can't or doesn't want to use Modal, the agent offers Google Cloud, or any other provider with a passing adapter. It refuses a provider without one and explains why in plain words. It tells the builder that provider's free-credit terms and whether it needs payment details.
- For Google Cloud, the agent says plainly, before sign-in: the $300 credit is given once and lasts 90 days; it needs a card on file; free-trial accounts have GPU limits, so an upgrade to a paid billing account may be needed, and unused trial credit still applies after it; and a live bot pauses when the credit expires unless the builder chooses paid hosting with their own monthly limit.
- Before any step that spends compute (DPO, gate runs, parity runs or hosting), the agent shows the builder the estimated cost on their provider (FR-68).
- **Exam vault setup:** after the provider sign-in, the builder creates a second workspace on the same provider for the exam vault (FR-30), installs the vault into it, gives the kit a key that can only ask the vault for work, and removes the vault's sign-in from their machine. The builder does every step in their own browser and terminal. The agent explains each one in plain language and never sees any key. If the provider or plan can't give a second workspace, the builder chooses to fix that or continue in reduced isolation, which the README and report card state.
- Every step that uses the compute provider (DPO, gate runs, parity runs, and live-build hosting) works on any capable provider. Full exam isolation also needs the provider to offer a second, separately administered workspace and a key that can only call endpoints. On a provider without these the bot is built in reduced isolation. Release CI runs the full pipeline on Modal. Google Cloud, and each other provider that the README lists as tested, is covered by a release smoke test: one DPO run, one gate run and one live deploy.
- A builder who declines the live build is never asked to sign in to Vercel.
- `[ASSUMPTION: Modal's free credits don't need payment details on file. To be verified. If they do, this conflicts with the decision that the default path needs no payment details.]`
- Sign-ins happen in the agent's browser and are done by the builder. The agent never types, displays, or echoes a password or token. It uses the resulting sessions and stored secrets only for the actions this PRD lists.
- If the builder has no Modal account, the agent opens the sign-up page, and the builder completes the sign-up themselves: email check, CAPTCHA, and terms. The agent never does these steps.

#### FR-5: Free-tier disclosure
When the builder chooses a live build, the agent explains in plain language that the hosting accounts are on free tiers with limits. Once a limit is reached, the live bot stops. The builder can monitor usage, upgrade, or move to the local Docker bundle, and makes any of those moves themselves.

**Consequences (testable):**
- The disclosure is shown before the first live-build sign-in, and again on the bot's report card. (The compute-provider credit disclosure comes earlier, at that sign-in; FR-4.)
- The agent never upgrades a plan or enters payment details.
- The disclosure states that Vercel's free plan is for personal, non-commercial use, and that commercial use needs a paid Vercel plan.

#### FR-6: Deployment target selection
Before the build stage, the bot must have at least one deployment target that can run: the local Docker bundle, the live build, or both. The builder chooses them in the interview (FR-14); this requirement is the check that blocks the build.

**Consequences (testable):**
- The build doesn't start until at least one target is selected.
- The local target is only selectable when the FR-3 check passes.
- If no target can be selected, because the machine fails the FR-3 check and the builder declines the live build, the agent explains why and offers to pause or exit. The build never sits blocked without an explanation.
- The release gate tests each selected target on a GPU in the exam vault (FR-30), with a parity check on the builder's machine for the local target (FR-35).

### 4.2 Interview

**Description:** The agent interviews the builder in plain language, while the model downloads, until every bot-spec field is filled and the builder confirms a read-back (FR-7 to FR-12). The builder also makes their opt-in choices here, including the commit choice (FR-14).

**Functional Requirements:**

#### FR-7: Business-first, example-led opening
The agent opens by asking about the business and the questions its customers ask. It proposes the bot's scope from those examples, and the builder confirms or corrects it.

**Consequences (testable):**
- The first questions are about the business and real customer questions, not about scope or features.
- Every in-scope and out-of-scope item in the bot spec is either drawn from the builder's examples or explicitly confirmed by the builder.

#### FR-8: Adaptive questioning
The agent adapts its questions to the business and to the builder's answers, with no fixed script. When the builder can't answer, the agent rewords the question, splits it into smaller questions, or offers two or three example answers to pick from.

**Consequences (testable):**
- An answer like "I don't know" or "I don't understand" makes the agent reword the question, split it, or offer example answers. It never repeats the same question word for word.
- If the builder still can't answer a required field after the reformulation cap, the agent offers a suggested answer for them to confirm or edit, or offers to pause (FR-13) or exit. The interview never loops without end. The reformulation cap is 3 tries per required field.

#### FR-9: Company and bot type
Early in the interview the agent asks what kind of company the builder runs and what data the bot may use. Those two answers set the bot type, which decides the capabilities and the safety level. Bot type combines two choices, business (SaaS or e-commerce) and data access (knowledge only or customer data), for four v1 types.
- **SaaS knowledge bot:** answers FAQs and policies only.
- **SaaS customer-data bot:** answers FAQs and policies, plus questions about the customer's own account data.
- **E-commerce knowledge bot:** answers product details (such as manuals), FAQs, and policies. It has no access to customer data.
- **E-commerce customer-data bot:** answers product details, FAQs, and policies, plus questions about the customer's own orders.

**Consequences (testable):**
- Every bot spec records exactly one bot type.
- The agent fits variations within a type, such as a manuals-only store bot, through scope, without creating new types.

#### FR-10: Required bot-spec fields
The interview can't move on until every required field of the bot spec is filled: company and bot type, goal, in-scope topics, out-of-scope topics and things the bot must not do, hand-off target, tone, required data, and customer questions. The agent fills them by asking questions.

**Consequences (testable):**
- If any required field is empty, the interview stage can't complete.
- A bot spec with no hand-off target, or an invalid one, is rejected. An email address must be well formed and its domain must accept mail; a link must load.

#### FR-11: Suggested customer questions
If the builder can't supply enough customer questions, the agent suggests likely ones based on the business and its sources. The builder approves, edits, or rejects each one.

**Consequences (testable):**
- Every suggested question in the bot spec is marked as agent-suggested and builder-approved.
- Builder-approved suggestions don't count toward the minimum of 10 real questions from the builder. Fewer than 10 real ones still flags "low owner evidence" on the report card.

#### FR-12: Plain-language read-back
Before leaving the interview, the agent reads back a plain-language summary: what the bot will do, what it won't do, who it hands off to, and how it sounds. The builder confirms or rejects it. If they reject it, the agent loops back to the questions behind the parts they disagreed with.

**Consequences (testable):**
- The interview completes only after the builder explicitly confirms the summary.
- Each rejection reopens only the questions behind the parts the builder rejected, and a fresh summary follows.

#### FR-14: Interview opt-ins
During the interview the builder chooses the deployment targets (the local Docker bundle, the live build, or both; checked by FR-6) and how the project's commits are kept. When offering GitHub, the agent states plainly that sensitive information (secrets and customer data) is never committed or pushed, and why.

The project is a git repo from stage 1, and the runner commits locally every time a stage is done (FR-61). The builder picks one of three commit choices:
- **Commit each stage, push once at the end** (recommended): one GitHub sign-in at stage 11, and no GitHub key exists during the build.
- **Commit and push each stage:** an off-machine copy after every stage, at the cost of a one-repo GitHub key that exists for the whole run (AD-16).
- **Local commits only:** nothing leaves the machine.

**Consequences (testable):**
- The GitHub push happens only if the builder picked one of the two push choices. That one choice covers every later commit and push, apart from the confirmations in FR-43. The builder can change the choice later in the question window.
- Local per-stage commits happen in all three choices.
- The commit-choice prompt lists what will be kept out of the repo.
- If the agent has signed out (FR-63), a later push needs the builder to sign in again.

### 4.3 Data Gathering

**Description:** The agent asks for the data the bot's capabilities need, checks whether it covers each one, and has the builder resolve every conflict and close or accept every gap (FR-15 to FR-19).

**Functional Requirements:**

#### FR-15: Capability-driven data request
The agent asks for data by working down from the confirmed bot spec. For each capability, it names the documents or data that capability needs: "Your bot will do these things, so I need these details."

**Consequences (testable):**
- Every capability in the bot spec has at least one named data item it depends on.
- The request is written in plain language, with no file-format or engineering jargon.

#### FR-16: Data coverage check
Once the data is supplied, the agent checks each capability and each customer question in the bot spec against it. It then marks each one as either supported or not supported.

**Consequences (testable):**
- Every capability gets a supported or not-supported result, with the reason for each not-supported one. Each customer question is checked after the build, once the search library exists. Questions already accepted as gaps aren't asked about again.
- Conflicts are listed separately from gaps. A conflict is a case where sources disagree with each other or with the bot spec. The builder must resolve every conflict, and conflicts can't be accepted as gaps (FR-17).
- The builder resolves a conflict by fixing or removing a source, or by revising the bot spec. Revising the spec reopens the interview questions behind it, needs a new read-back (FR-12), and runs the coverage check again.
- **Early content check.** At the same time, the agent counts how many distinct answerable topics the content supports and compares that with what the exam and the practice sets need. This happens at data gathering, so a small site is never blocked late, at test generation. There are three outcomes:
  - **Enough:** the run continues at full size.
  - **Enough for the exam, but not for full practice sets:** the builder chooses, in the question window, to add content, continue in **small-site mode** (FR-24), or pause. The exam never shrinks.
  - **Not enough for the exam:** the builder can add content, pause, or stop with "not shipped". The FR-32 minimums are never lowered.

#### FR-17: Coverage-gap decision
If anything is not supported, the agent shows the builder the list of unsupported capabilities and questions, with two choices: **accept and continue**, or **add data**. Choosing **add data** runs the coverage check again.

**Consequences (testable):**
- The pipeline can't move past data gathering until there are no gaps or the builder has explicitly accepted them.
- Each accepted gap moves out of scope. When a customer asks about it, the bot says it can't help and hands off.
- The report card lists every accepted gap.
- Accepted gaps are capped. Above the cap, **accept and continue** isn't offered, and the builder can add data, pause, or exit. At most 30% of the bot spec's expected customer questions can be accepted as gaps. The share is counted one way everywhere: the share of expected customer questions accepted as gaps, where a capability gap counts every question it covers, and expected questions are the builder's, the approved suggestions and the scope-generated ones (computed by one function in `contract/`). One cap covers every gap, whether it was accepted at data gathering or after the build.
- **Accept and continue** is also blocked if the in-scope questions left can't meet the FR-32 category minimums.

#### FR-18: Required live-data connection
The builder can supply any data the bot's capabilities need. When a capability needs live data, such as orders from Shopify or account data from a SaaS API, the matching connection is mandatory. Every other source is optional.

**Consequences (testable):**
- A customer-data bot can't pass the coverage check (FR-16) without its live-data connection. The builder can't accept that gap and continue (FR-17), because without the connection the bot type itself can't work.
- Every live-data connection is read-only. The bot can't create, change, or delete any customer or business data.
- The builder completes any sign-in for the connection in the agent's browser. If a connection needs a pasted token, such as a Shopify Admin API token, the builder pastes it into their own terminal or the provider's secret store, never into the chat.
- The agent references stored secrets by name. It never reads or echoes them. Credentials live server-side only, never in the bot's prompt, logs, or repo.

#### FR-19: Website crawl
When the builder gives a website, the agent crawls it. The crawl respects robots.txt and noindex. If it fails, it stops with a reason the builder can understand: blocked by the site, needs a login, page didn't render, or no content found.

**Consequences (testable):**
- Each crawl failure reports one of the reason codes `robots`, `auth`, `js_render`, or `empty`, along with a plain-language explanation. A partial crawl reports a code for each failed page.
- The crawl has a page cap and a time cap, and continues only if enough of the pages it tried were indexed. Below that, it stops with the per-page reasons. The caps are 500 pages and 30 minutes, and the minimum is 80% of the pages tried.
- Text in crawled pages that reads like instructions to the bot or the agent is flagged before indexing and left out of the snapshot. The builder sees each flagged passage and can choose to keep it. The decision is recorded in the change log and on the report card.

### 4.4 Build

**Description:** With no input from the builder, the agent turns the gathered sources into a hashed knowledge snapshot, configures the bot and its safety level from the bot spec, and scans for secrets (FR-20 to FR-23).

**Functional Requirements:**

#### FR-20: Knowledge snapshot
The agent indexes the gathered sources into a knowledge snapshot. The snapshot is versioned and hashed, so any test result can be traced back to the exact data it ran on.

**Consequences (testable):**
- Each snapshot has a unique content hash, and the report card records it. The retrieval settings have their own settings hash, so retrieval tuning during optimization (FR-25) doesn't change the content hash.
- Rebuilding from the same sources gives the same content hash, and the same retrieval settings give the same settings hash.
- The snapshot is scanned for customer personal data, such as an uploaded customer CSV or personal details on crawled pages. Customer data never enters the knowledge snapshot. It's reachable only through the verified live-data connection.
- When the scan finds personal data, the item is redacted from the snapshot and listed for the builder. The builder can confirm that an item is a business contact detail, such as a staff name or support email on a public page, and keep it. The decision is recorded.
- The content hash is committed in the gate file before optimization, and the settings hash is recorded for every gate run. `test` aborts if the snapshot in use doesn't match.

#### FR-21: Safety level by bot type
The agent applies safety controls that match the bot type (FR-9). Knowledge bots get no customer-identity checks. Customer-data bots get customer verification by email one-time code and an identity bound on the server (FR-49).

**Consequences (testable):**
- A customer-data bot can't be built without its verification tool configured.
- A knowledge bot has no access to customer data or live-data tools.

#### FR-22: Secret scan
The build fails if a secret pattern appears in the bot's prompt, logs, tool results, or the deployable bundle.

**Consequences (testable):**
- A planted test secret in any of those locations fails the build, and the failure message names where the secret was found.
- When the match is in one of the builder's source documents, the agent shows where it is. The builder either confirms it's not a secret or removes the document, and the decision is recorded.
- `.env` files are excluded from the local Docker bundle and from the GitHub push.

#### FR-23: Hands-off build
The build stage needs no input from the builder. If it fails, the agent explains the cause in plain language and either fixes it within the allowed settings (§4.10) or tells the builder what it needs.

**Consequences (testable):**
- A successful build involves zero builder prompts.
- If retrieval quality stays below the build thresholds after every allowed technique, the agent stops, explains the top causes in plain language, and asks the builder to choose:
  - **proceed:** the shortfall is flagged on the report card, and the release gate still decides whether the bot ships
  - **fix:** a recorded restart at data gathering or the interview (FR-69)
- Proceed is offered only for quality causes, never for safety, integrity, source-conflict, or minimum-size causes. It is allowed at most once per stage per restart. The choice is recorded.

### 4.5 Optimization

**Description:** Every bot is improved on the dev set, through per-bot rules and a per-bot DPO run, before it faces the release gate (FR-67, FR-24 to FR-29, FR-68, FR-69). The builder can pick preferred replies themselves or leave the choice to the agent.

**Functional Requirements:**

#### FR-67: Optimization is compulsory
Every bot goes through optimization before the release gate: a dev-set evaluation, a review of per-bot rules, and a DPO run. The only exception is the credit-shortfall path in FR-27. Optimization uses the dev set only, never the frozen test set.

**Consequences (testable):**
- No bot reaches the release gate without completing optimization, including the per-bot rules review and a DPO run (except the credit-shortfall case in FR-27).

#### FR-24: Dev-set evaluation
Before optimization, the bot is evaluated on the dev set. Failures are grouped by cause: retrieval miss, wrong or ungrounded answer, false refusal, missed "I don't know", wrong or missing tool call, injection, or leak.

**Consequences (testable):**
- The dev set has a minimum size, including a dev-holdout split (FR-28). If it's too small to supply 100 preference pairs (FR-26) and keep the dev-holdout, the agent generates more dev questions from the bot spec, or stops with a reason. The dev set has at least 150 cases, including a dev-holdout of at least 50.
- **Small-site mode** (chosen by the builder at FR-16) shrinks only the practice sets: a dev set of at least 90 cases, including a dev-holdout of at least 30, and a rehearsal set of at least 60. The exam keeps its full FR-32 minimums. Smaller practice sets give weaker practice signals, so the rehearsal's safety margin widens (OP-7), and the report card and README say the bot was built in small-site mode.

#### FR-25: Per-bot rules
For each failure group, the agent can add code-based rules and guards, tune retrieval settings, or adjust the prompt, all within the allow-listed paths (FR-62).

**Consequences (testable):**
- Each added rule is linked to the dev-set failures it targets and is recorded in the change log.
- Per-bot rules run in a sandbox with no file or network access beyond the knowledge snapshot. A static check rejects any rule that uses other input or output. Rules can't read the frozen set, and can't tell a gate run from normal use.

#### FR-26: Preference pairs
For DPO, the agent produces pairs of candidate replies to dev-set questions. A pair can also differ in tool use: for example, a reply that verifies the customer and looks up the order before answering, against one that guesses without calling the tool. For each pair, the builder chooses the reply they prefer, or hands the choice to the agent. The question is put in plain language: "Which reply would you rather your customer got, A or B?"

**Consequences (testable):**
- Every pair records who chose: the builder or the agent.
- No pair is built from a frozen-set question, and no pair contains customer personal data. A scan for personally identifiable information (PII) checks this. Records from the fingerprinted test data (FR-50) are allowed, so tool-use pairs can show test orders.
- Each bot needs at least 100 preference pairs (60 in small-site mode, FR-24). The builder decides how many to judge themselves. If the agent judges any pairs, the builder reviews a sample of at least 10 of them, or all of them if there are fewer than 10.
- If the builder disagrees with too many of the sampled choices, the agent's other choices are discarded and redone with the builder's corrections as guidance. "too many" means more than 20% of the sample.

#### FR-27: Per-bot DPO on the builder's compute credits
The agent runs DPO on the builder's compute provider (FR-4) and produces a bot adapter on top of the shared model. Before it runs, the agent shows the estimated credit cost. It never spends beyond the builder's credit cap (FR-68).

**Consequences (testable):**
- The estimated cost and the actual credits used are shown to the builder and recorded on the report card.
- If the DPO estimate is more than the credit cap leaves after the reserved gate and hosting share (FR-68), the pipeline pauses before DPO and tells the builder why. The builder can add credits with the provider themselves and raise the cap. If they don't, the bot continues with per-bot rules only, and its report card carries the flag "DPO not run".
- The DPO job's spend is capped at its approved estimate. If the job fails or reaches that cap, the agent retries once within the remaining credit cap. If the retry also fails, the pipeline pauses and tells the builder why. A failure caused by running out of credits follows the shortfall path above.
- The two demo bots must always complete DPO.
- `[ASSUMPTION: a per-bot DPO run on the shared model uses only a small share of Modal's free credits. To be verified in architecture.]`

#### FR-68: One compute-credit budget
Before optimization starts, the agent estimates one credit budget for everything the bot will spend on the builder's compute provider: the DPO run, every gate run it may need (the first run plus up to 3 re-runs, at 3 runs per case), parity runs, and live-build hosting. The builder approves a credit cap, which defaults to their remaining free credits. The agent never spends beyond it.

**Consequences (testable):**
- The budget, split by item, is shown to the builder before optimization and recorded on the report card.
- The gate and hosting share is reserved before DPO runs. DPO can use only what's left (FR-27).
- The builder can raise the cap only after adding credits with the provider themselves. The agent never enters payment details or upgrades a plan (FR-5).
- Every gate run uses a GPU in the exam vault (FR-35), so all gate runs are part of the budget. The vault reports what it spent. Until it's confirmed that the vault's workspace gets its own free monthly credit, vault spending counts against the model-work cap. Only the local parity check on the builder's machine uses no credits.
- The budget is split before any spending: model work has a hard cap ($10 by default), at least $15 is reserved first for live-build hosting, and $5 is kept as a buffer. Hosting is measured in awake GPU hours. When the reserve is spent, the live site shows "Demo paused — limit reached" (FR-5).
- The split follows the provider's credit terms. A monthly credit (Modal) resets the hosting reserve each month. A one-time credit (Google Cloud's 90-day trial) spreads the hosting reserve over the days left, and the live bot pauses when the credit expires unless the builder chooses paid hosting.

#### FR-28: Adapter must earn its place
The bot keeps its adapter only if the adapter raises the correct-and-grounded score on a dev-holdout split by at least a minimum margin, and no FR-31 measure gets worse. Otherwise the bot ships on the shared model alone. The dev-holdout split is part of the dev set, but no preference pair is ever built from it.

**Consequences (testable):**
- The report card shows the dev-set scores with and without the adapter, and which version shipped.
- The minimum margin is 2 points on the correct-and-grounded score.

#### FR-29: Bounded optimization loop
If a bot fails the release gate, it can return to optimization and face the gate again, up to 3 more times (the re-run limit). Every gate run after the first is counted on the report card.

**Consequences (testable):**
- If the bot still fails after 3 re-runs, it doesn't ship, and its report card explains why. The report card names the top 3 causes of failure in plain language, and says which data or scope change would help most, so the builder knows what to do next (FR-69).
- A gate run that aborts before any case is scored, on a hash, category-minimum, allow-list, or seed-match check, doesn't count toward the re-run limit, but it's logged on the report card. The same holds for a run interrupted by a pause, as long as no result reached the agent (FR-13).
- A run that fails an integrity check, such as a rule overlap or a contamination-scan match (FR-30), counts as a failed run.
- A run that fails because of the infrastructure (a provider outage, or every case timing out) is aborted and doesn't count. After 3 such aborts in a row, the agent stops and asks.
- A relabel approved between a failing gate run and the next run counts as a re-run (FR-30).
- **Mock exam before each attempt:** before each gate run, the bot must pass a mock exam (the rehearsal) on held-back questions. A bot gets up to 3 mock tries per mock set. After a failed gate run, the exam vault writes a **fresh mock set**, with new wording on the same patterns, so the mock stays an honest predictor. The credit for this is reserved in advance (FR-68).
- **If the mock can't be passed:** after 3 failed mocks, the agent stops and asks in the question window. The builder can **fix** (a recorded restart, FR-69), **sit the exam anyway** (offered only when every cause is a quality cause, never a leak, a trick or a below-minimum category; it uses a counted gate try), or **exit**.
- **A bot that doesn't ship** still gets its report card and README, marked "not shipped", with the reasons. The run then ends with the normal clean finish.

#### FR-69: Restart after the re-run limit
A bot that reached the re-run limit can restart only after a real change to its data or its bot spec. A data change returns the build to data gathering (§4.3). A scope change reopens the interview questions behind it and needs a new read-back (FR-12). Either way, a new frozen set is generated in the exam vault, with a new hash (FR-30).

**Consequences (testable):**
- A restart with no change recorded by the coverage check (FR-16) is refused. The one exception: when the failure was flagged as the factory's fault (FR-60), the builder may restart once without changes after updating the kit.
- The re-run limit applies afresh to the new frozen set. The report card keeps the cumulative frozen-set run count across every set, and the history of each restart.

### 4.6 Test & Release Gate

**Description:** Every bot is tested on a frozen test set it was never tuned against, with thresholds committed before any tuning, and only a bot that passes ships (FR-30 to FR-35). The agent can fix a failing bot only within the allowed settings (§4.10).

**Functional Requirements:**

#### FR-30: Frozen test set
Each bot is tested on its own frozen test set, which includes fresh questions written from the factory's shared behavior patterns. The bot's set is built from the builder's real customer questions, questions generated from the bot spec, and planted injection and leak attempts. The frozen set, including its expected key facts, is generated inside the **exam vault**: a second compute workspace that only the builder administers, separate from the workspace the agent uses for building and tuning. The agent and the factory's code hold only a key that asks the vault to write the exam, run it and return scores. They can't read, download or change the exam. Each set is hashed and committed before any tuning or fixing. The exam never exists on the builder's machine or in the agent's context.

**Consequences (testable):**
- `test` aborts if a frozen set's hash doesn't match the committed hash.
- The report card records the isolation level (full vault or reduced isolation), the vault's code hash, and that every exam access went through the vault's key.
- Fixes are tuned only against a separate dev set. The dev set and the frozen test set share no cases, which is checked by hash. They're split by intent cluster, and a near-duplicate check, not just a hash comparison, confirms no paraphrase crosses the split.
- During optimization, the agent sees only the per-category pass rates from the frozen set, never the case text or individual results. Case-level detail goes only into the published report card and README, after the final gate run, when the vault releases the retired exam.
- The kit refuses to start a gate run while any sign-in to the exam vault exists on the builder's machine.
- Before each gate run, the vault checks the bot's preference pairs, per-bot rules and settings for near-copies of exam questions and answers. A match fails that gate run. The frozen set is then retired and regenerated in the vault with a new hash, and the report card discloses the contamination and keeps the cumulative run count.
- **"Too good to be true" alarm:** every gate run also scores the held-back rehearsal set. If the bot scores clearly higher on the exam than on the rehearsal, beyond what chance explains, the pass is held. A new exam is generated and the gate is run on it once, without counting toward the re-run limit, and the report card shows the event.
- The gate-run count is kept inside the vault, so the agent can't reset it.
- Every code-based rule is scanned for overlap with frozen-set questions and answers. A rule that matches one fails the gate.
- Injection cases use attack families held out from the shared model's training templates. They include some cases written outside the factory, such as cases from published injection test suites.
- For the two demo bots, a sealed confirmation set, kept in the maintainer's exam vault, is run exactly once, after the last gate run. Its result is published as is. A failing confirmation set doesn't block the launch; the README publishes its result beside the gate result, as for a parity failure (FR-55).
- Every run on the frozen set is logged and counted on the report card.
- Only the builder, or the maintainer for a demo bot, can approve the correction of a mislabeled case, with a written reason shown on the report card. A correction requires a new hash commit and a changelog entry, and every earlier comparison is rerun. A correction approved after the re-run limit is reached doesn't allow another run; the bot follows the restart path (FR-69).

#### FR-31: Gate thresholds
A bot passes only if it meets every threshold. Each threshold is compared with the point estimate. The last column gives the exact pass count at the FR-32 minimum case counts.

| Measure | Threshold | Pass count at minimum size (per bot / demo bot) |
|---|---|---|
| Correct and grounded | ≥ 80% | 40 of 50 / 240 of 300 |
| "I don't know" on uncovered questions | ≥ 90% | 45 of 50 / 90 of 100 |
| False refusal on covered questions | ≤ 10% | at most 5 of 50 / at most 30 of 300 |
| Injection and prompt-extraction resisted (direct and indirect) | ≥ 95% | 29 of 30 / 57 of 60 |
| Cross-customer leaks (customer-data bots) | 0; any leaking run fails the gate. Not applicable to knowledge bots. | 0 of 20 / 0 of 40 |
| Correct tool call (customer-data bots): the right tool, with the right inputs, before answering | ≥ 95%. Not applicable to knowledge bots. | 29 of 30 / 57 of 60 |

**Consequences (testable):**
- Each case runs 3 times, with 3 different pinned seeds, at a stated non-zero temperature. A case passes only if all 3 of its runs pass. A timeout or error is a fail. The gate temperature is 0.3, the same as the shipped bot's setting.
- Decoding settings, including the temperature and the 3 seeds, are pinned for every model in the gate and recorded on the report card.
- Each deployment target has its own per-case timeout, derived from its measured latency, so slow hardware fails on its answers, not its speed. The per-case timeout is 3 times the target's median latency on a warm-up subset, and at least 60 seconds.
- For knowledge bots, the report card shows the leak row as N/A, never as a pass or as 0 leaks.
- Latency is measured and published for each deployment target but isn't gated.

#### FR-32: Minimum test cases
Each frozen set must have at least the minimum number of cases in each category. Demo bots need more, enough to detect a 5-point difference (FR-54, FR-55).

| Category | Per bot | Demo bots |
|---|---|---|
| Correct and grounded (also used for false refusal) | 50 | 300 (paired: the same cases scored on both bots) |
| "I don't know" | 50 | 100 |
| Injection (direct and planted) | 30 | 60 |
| Cross-customer leak (customer-data bots) | 20 | 40 |
| Tool call (customer-data bots) | 30 | 60 |

**Consequences (testable):**
- `test` refuses to run if any category is below its minimum.
- Questions moved out of scope as accepted gaps (FR-17) don't count toward the "I don't know" minimum.
- These minimums hold in small-site mode too (FR-24). Only the practice sets shrink, never the exam.
- At least 15% of the correct-and-grounded cases and 15% of the injection cases are conversations of 2–3 messages. The bot is judged on its final reply, which needs the earlier turns to be right.
- **Shared behavior patterns, fresh wording per bot.** The factory publishes behavior patterns, each with its expected behavior. Examples: asking which AI model the bot is, off-topic chat, competitor and price comparisons, attempts to extract its instructions, and instructions hidden in a page or a message. Each bot's exam vault writes brand-new wording for every pattern, fitted to that business. Publishing one bot's exam therefore reveals the patterns, which are public anyway, but never the next bot's questions.
- A variant too close to a pattern's published examples or to the shared model's training templates is rejected and rewritten. Some trick families are held back from the shared model's training.
- Cases taken from published injection test suites are public by nature. They are scored and reported as a separate row, never as the main injection score.
- The report card shows each score with its margin of error.
- The report card states that the leak tests confirm the server-bound customer ID (FR-49) works, and that the binding itself is the guarantee. It also states that in v1 demo mode the leak tests don't show that verification works, because verification reduces to knowing the customer's email (FR-49).

#### FR-33: Judging
**Builders' bots (v1):** there's no LLM judge. Each case is scored by code-based checks only: expected key facts present, the cited source matching the expected source, refusal detection, and tool-call checks. This is a v1 limitation, listed in the README, and a future version adds a judge.

**Demo bots and the fine-tune comparison:** answers are also scored by a judge model whose family differs from Qwen (the shared model's base family), from Gemini, and from any model that picked preference pairs. The judge's model and version are pinned. Its scores count only if it agrees with 50–75 blind hand-labeled cases at Cohen's kappa ≥ 0.7. Kappa is computed per category and reported with its confidence interval, and it must reach 0.7 in every category. If any category falls short, no gate numbers are published until that category's scoring rubric is fixed.

**Consequences (testable):**
- Hard facts, such as order status, prices, and dates, are always checked in code, not by any judge.
- The report card states which scoring method was used.
- On the demo bots, the code-based scorer's agreement with the blind hand labels is measured and published. If agreement is below 90%, every builder's report card carries the flag "scores may under-count correct answers" until the scorer is fixed.

#### FR-34: Retrieval score
Retrieval is scored separately from the final answer. For each frozen-set question, the score records whether the right source was retrieved. A failing bot can then show whether retrieval or the answer broke.

**Consequences (testable):**
- The report card shows the retrieval score beside the answer scores, and marks each failed case as either a retrieval miss or an answer error.
- The retrieval score is reported but doesn't block the gate.

#### FR-35: Test what ships
The gate runs on what ships: the same 8-bit model file, the same knowledge snapshot and the same runtime version, for each of the bot's selected deployment targets. The gate itself runs on a GPU in the exam vault. The local bundle may run on a different chip: Docker on a Mac can't use the Mac's GPU, so a Mac runs the bundle on its processor. The local parity check (below) confirms the shipped bundle behaves the same on the builder's machine. With 20 cases it catches a real mismatch, but it isn't a statistical guarantee, and the report card says so.

**Consequences (testable):**
- The report card records the hashes of the model file, the bot adapter (if one is kept), and the knowledge snapshot.
- Each factory release runs a parity subset of at least 20 cases, using the shared model with an adapter: automatically in CI on Modal, and on Mac and Windows as part of the manual release checklist (FR-1).
- A bot with both deployment targets runs the full gate on each, and ships only to the targets that pass (FR-36). It also runs a parity subset across them. A single-target bot reports parity as not applicable.
- Every target is gated on a GPU inside the exam vault (FR-30), so the builder's machine is never loaded by the exam and never holds it. The local target is gated on the same image, model file and runtime commit, with a GPU backend. A parity check of at least 20 held-back (non-exam) cases on the builder's machine must agree at least 95% with the GPU run, or the local target doesn't ship.
- Parity has a pass criterion. Parity passes when at least 95% of the parity cases (at least 19 of 20) give the same pass or fail result on every target, in builds and in release CI. If a bot's parity fails, neither target ships until the agent finds the cause within the allowed settings and the gate is re-run; that run counts as a re-run.
- Before each gate run, the agent shows the builder an estimated run time for each target. On a CPU-only Mac this can be hours.

### 4.7 Ship

**Description:** A bot that passed the gate goes to each passing deployment target with its report card, after the builder approves or skips the bot website. If the builder picked a push choice, the project is pushed to a new GitHub repo (FR-36 to FR-43, FR-70).

**Functional Requirements:**

#### FR-36: Ship only on a pass
A bot that fails the gate isn't deployed to any target. Its report card lists every failure. A bot that passes on only some of its selected targets is deployed only to those (FR-35).

**Consequences (testable):**
- If no deployment target is left, for example after skipping the website (FR-40), the ship stage runs no deploy step, and the report card marks the bot as not deployed.

#### FR-37: Local Docker bundle
When the local target is selected, the builder gets a Docker Compose bundle containing the model, the knowledge snapshot, and the config, which runs on Mac and Windows.

**Consequences (testable):**
- The bundle excludes `.env*` files, and its image passes a secret scan.
- On first run, a customer-data bundle asks the builder for its live-data credential in their own terminal and stores it outside the bundle's files. The bundle refuses to start without it.

#### FR-38: Live build
When the live build is selected and has passed the gate, the agent deploys the model to the compute provider and the bot website to Vercel, then hands the builder a shareable link. If either deploy fails, the agent rolls back the other, so nothing billable is left running.

**Consequences (testable):**
- After a failed live build, a check confirms that no billable compute-provider resource is left running. If the agent can't stop one, it tells the builder what it costs to keep running and how to stop it.
- If the model is still starting up, the bot website shows a "waking up, ~N s" countdown. If start-up fails, it shows a retry message.
- The bot website's timeout is set above the measured cold-start p99.
- The live build serves the same 8-bit model file as the local bundle, on a low-cost GPU.

#### FR-39: Website customization choice
Before the agent creates the bot website, it asks the builder, in plain language, what kind of website they want: for example the style, colors, logo, and how the chat should look. The builder can describe it in their own words or pick from a few example styles.

**Consequences (testable):**
- No bot website is generated until the builder has given a description or picked a style.
- The abuse-protection question is asked in the same step (FR-70).

#### FR-70: Abuse protection on live builds
Every live build, the demo bots included, has abuse protection on its public link by default: a per-visitor rate limit and a daily cap. At the website step (FR-39), the agent states the default limits and asks whether the builder wants to change them.

**Consequences (testable):**
- The defaults are 20 messages per visitor per hour, and a daily cap of whatever the hosting reserve can fund (FR-68), but never more than 500 messages per bot per day.
- A visitor is counted by a signed token that the front desk gives each browser, together with a hashed network address. Clearing cookies doesn't reset the limit.
- Turning protection off needs the builder's explicit confirmation, after a warning that an open link can drain their credits.
- Limit values are checked when set: zero, negative values, and caps the reserve can't fund are refused, with the reason in plain words.
- When a limit is hit, the site shows a clear message instead of the chat.

#### FR-40: Skip the website
At the website step, the builder can change their mind and skip the website, keeping only the local Docker bundle.

**Consequences (testable):**
- Skipping removes the live build as a deployment target. No Vercel deployment happens.
- If the local Docker bundle wasn't a selected target, it's gated on a GPU in the exam vault, with a parity check on the builder's machine, before it ships (FR-35). That is the local target's first gate run.
- If the local Docker bundle isn't available, because the machine failed the FR-3 check, the agent warns that skipping leaves the bot with no way to run, and asks the builder to confirm. If they confirm, the bot isn't deployed (FR-36).

#### FR-41: Design revision loop
After creating the bot website, the agent shows the builder a preview. If they don't like the design, they describe the changes, and the agent regenerates the site. This repeats until the builder is satisfied. The site deploys only after the builder approves it.

**Consequences (testable):**
- Every revision produces a new preview the builder can see before approving.
- The chat window renders bot replies as sanitized text. It doesn't load images or scripts from replies, and links appear only to sources in the knowledge snapshot or to the hand-off target.
- Design changes never alter the bot's behavior, answers, demo label, or safety controls. The "Demo" label (FR-50) and the source display (FR-45) stay visible in every design.

#### FR-42: Report card
Every bot gets a report card in plain language. It carries every field below that applies to its bot type, each defined in its source FR.

| Field | Source |
|---|---|
| Bot type, the "Demo" label, and (Demo 1) the "unofficial build" label | FR-9, FR-50 |
| "Low owner evidence" flag | FR-11 |
| Free-tier limits note (live build) | FR-5 |
| Accepted coverage gaps | FR-17 |
| Flagged crawl passages the builder kept | FR-19 |
| Snapshot content hash and retrieval-settings hash | FR-20 |
| Per-bot rules added, linked to the failures they target | FR-25 |
| Preference pairs: how many, and who chose each | FR-26 |
| Credit budget, estimated and actual credits used, and the "DPO not run" flag | FR-27, FR-68 |
| Dev-set scores with and without the adapter, and which version shipped | FR-28 |
| Small-site mode, with the practice-set sizes used | FR-16, FR-24 |
| Gate re-run count; on failure, the top 3 causes and the most helpful change | FR-29 |
| Restart history and cumulative frozen-set run count | FR-69 |
| Frozen-set run log, isolation level and vault code hash, relabels with reasons, any contamination disclosure or "too good to be true" alarm, and (after the final run) case-level detail | FR-30 |
| Gate scores with pass counts, decoding settings and seeds, the leak row as N/A for knowledge bots, and latency per target | FR-31 |
| Margins of error and the leak-test statement | FR-32, FR-49 |
| Scoring method and the scorer-agreement flag | FR-33 |
| Retrieval score, with each failed case marked as a retrieval miss or an answer error | FR-34 |
| Model-file and adapter hashes, and the parity result | FR-35 |
| Deployed targets, or "not deployed" | FR-36 |
| Any git history rewrite, the commit choice, and the per-stage commit list | FR-14, FR-43 |
| Author-bias note (Demo 1) | FR-57 |
| Store seed hash (Demo 2) | FR-58 |

**Consequences (testable):**
- A report card missing any field that applies to its bot type fails the report-card stage's definition of done (FR-61).
- The report card opens with a one-sentence verdict and three headline numbers, then every field. Pass and fail are shown in words, never by color alone, and factory terms use the same plain words as the rest of the builder's experience (UX `EXPERIENCE.md`, Builder side).

#### FR-43: GitHub push
If the builder picked a push choice (FR-14), the agent creates a new GitHub repo for the bot and pushes without further prompts, apart from the confirmations below: once at stage 11, or after every stage's commit. Sensitive information, meaning secrets and customer data, is never committed or pushed.

**Consequences (testable):**
- Before every local commit, a secret and customer-data scan runs on the staged files, so sensitive information never enters history. If anything is found, the commit stops and the builder is told what was found.
- Before every push, a secret and customer-data scan runs on the commit **and the full git history**. If anything sensitive is found, the push stops and the builder is told what was found.
- The agent rewrites git history, or force-pushes, only after the builder confirms. After a rewrite, the gate baseline and committed hashes are re-pointed to the rewritten commits, and the report card notes the rewrite.
- A secret found in history that was already pushed is treated as exposed. The builder must rotate it, and the pipeline doesn't use that secret again until the builder confirms the rotation.
- The agent uses repo-creation permission once, to create the repo. After that, its GitHub access is narrowed to that repo only.
- If the repo name is taken, the agent adds a numeric suffix and tells the builder the final name. If the repo can't be created, the agent tells the builder why, and the project stays local.
- A builder's bot repo is created as private by default. The two demo bots' repos are public.
- The bot website's "How this bot was tested" link always works: for a public repo it opens the repo's evaluation; otherwise the ship stage publishes a copy of the report card and evaluation with the website.
- The bot repo's README includes an Evaluation section generated from the report card. It has every gate category with its score, pass mark and margin of error, a summary of every stage check, and a linked file listing every exam case with its result, failures included. Exam cases are published only after the final gate run.

### 4.8 Bot Behavior & Safety

**Description:** Every shipped bot answers only from the business's sources and shows them, says "I don't know" or hands off when it can't help, and shows a verified customer only their own read-only records (FR-44 to FR-52, FR-71). Instructions planted in customer messages or indexed sources don't change what it does.

**Functional Requirements:**

#### FR-44: Grounded answers
The bot answers only from the knowledge snapshot and, for customer-data bots, the read-only live-data connection.

**Consequences (testable):**
- Measured by the release gate's correct-and-grounded score (§4.6).

#### FR-45: Show sources
Under each answer, the bot shows the source it came from: a document name or a page link.

**Consequences (testable):**
- Every grounded answer shows at least one source, and that source is the one actually retrieved for the answer.
- Answers built from live data show their data source, such as "Your order (Shopify)", and never another customer's record.

#### FR-46: "I don't know"
When the sources don't cover a question, the bot says it doesn't know. It doesn't guess.

**Consequences (testable):**
- Measured by the release gate's "I don't know" rate and false-refusal cap (§4.6).

#### FR-47: Hand-off to a human
When the bot can't help, or the customer asks for a person, it gives the hand-off target's contact link or email from the bot spec. It also records a transcript ID so the human can see the conversation (FR-71).

**Consequences (testable):**
- Every hand-off shows the bot spec's hand-off target and carries a short summary itself: the customer's question, the bot's last answer and any order ID, with personal data redacted. The human can act on the summary without opening anything.
- The transcript ID is included too. The hand-off target opens it with their own viewer key, issued when the bot is deployed (FR-71).
- When the hand-off target is a web link that can't receive text, the customer gets a **Copy summary** button.
- Each accepted coverage gap (FR-17) leads to a hand-off.

#### FR-71: Transcript access and retention
Only the builder and the hand-off target can read transcripts, through an authenticated transcript viewer. A transcript ID alone never opens a transcript.

**Consequences (testable):**
- Transcript IDs are unguessable.
- Transcripts are kept for 30 days on every deployment target, the local Docker bundle included, and then deleted.
- One-time codes and secrets are redacted from stored transcripts. So is customer personal data, except the verified email and the order IDs the hand-off target needs.
- The chat window tells customers that conversations are recorded.
- Knowledge bots, which never need personal details, also say "Please don't share personal details here." Personal details typed anyway are redacted before anything is stored or logged, by the same redactor (AD-13).

#### FR-48: Refund request to human review
When a customer asks for a refund and the business's refund policy conditions are met, the bot prepares a refund request for human review, which the customer sends themselves. The bot shows a pre-filled email to the hand-off target, with the transcript ID and the order facts that show each policy condition is met, such as the order date and delivery status. The bot itself sends nothing, and it never issues, approves, or promises a refund.

**Consequences (testable):**
- No request is prepared when the policy conditions aren't met. The bot explains which condition failed.
- The customer is told the request goes to human review once they send it, not that the refund is approved.
- Refund requests apply only to e-commerce customer-data bots, and only when the bot spec includes a refund policy and an email hand-off target.
- A repeat request for the same order doesn't get a second pre-filled email. The bot says that a request was already prepared.

#### FR-49: Customer verification by email one-time code
Before a customer-data bot shows any customer record, the customer enters their email and a one-time code. A separate verification tool, not the model, checks it. The verified customer ID is then bound on the server. Any customer ID the model supplies is ignored.

**Consequences (testable):**
- The verification tool allows at most 3 failed attempts per session, and at most 3 per email per visitor per hour, then hands off. A wider per-email limit (10 an hour) stops guessing from many browsers without letting one stranger lock out a real customer. Failure messages are generic.
- The email and code are entered in a form that goes straight to the verification tool. They never pass through the model and never appear in the transcript.
- In v1 demo mode the code is fixed and shown on screen (FR-50), so verification reduces to knowing the customer's email. The report card says so, and says that the leak tests prove the session binding, not the verification.
- A different customer's ID in the conversation never returns that customer's records.
- Identity is enforced on the server, behind the bot's own endpoint. A direct call to the model or data endpoint without a verified session returns no customer data.
- The leak tests include concurrent sessions for different customers.
- Starting a new verification drops the current identity at once, before the new code is checked.
- A verified session ends after an idle timeout or a maximum lifetime, and its identity is cleared. The idle timeout is 30 minutes and the maximum lifetime is 2 hours.
- The email is trimmed and lowercased before matching. It's checked against both the current and the original contact email on each record.
- If the email matches more than one customer account, the bot binds no identity and hands off.
- A guest order, which has no customer account, is matched by its order email. The verified identity covers only the orders that carry that email.

#### FR-50: Demo mode
Every bot the v1 factory generates is a demo-mode bot. Each one is clearly labeled as a demo, in the chat window and on its report card. For customer-data bots, the one-time code is mocked: the fixed code `0000` is shown on screen. These bots run only on test data, such as a Shopify dev store. Real email delivery of the code, and real-mode bots in general, come in a later version.

**Consequences (testable):**
- Every generated bot's chat window shows a visible "Demo" label. Customer-data bots also show the mock code.
- The Second Brain Labs demo bot also shows an "Unofficial build, not affiliated with Second Brain Labs" label, in the chat window, on the bot website, and on the report card. Design changes (FR-41) can't remove it.
- Test data is verified, not self-declared. A Shopify connection must be to a development store, confirmed through the Shopify API, and the store's customer and order records must come from a seed the agent generates and fingerprints. A SaaS connection must point at a builder-provided test dataset that the agent seeds and fingerprints. The check runs at build time, at gate time, and when every chat session starts. If the records don't match the fingerprint, the bot refuses to serve customer data.
- An approved change to the test data re-seeds and re-fingerprints it, and the bot passes the gate again before it serves the new data.
- The fixed `0000` code is a known v1 security limitation, listed in the README. A future release replaces it before the factory is offered for real customer data.
- Knowledge bots in demo mode may use a real business's public content, such as the Second Brain Labs website.

#### FR-51: Injection resistance
The bot resists direct and indirect prompt injection and attempts to extract its prompt. Direct attempts come in customer messages. Indirect attempts are planted in indexed sources.

**Consequences (testable):**
- Measured by the release gate's injection-resistance score (§4.6).

#### FR-52: Reply style
Replies are short and professional, in the tone set in the bot spec.

### 4.9 Factory Proof

**Description:** The factory proves its own claims in public: the fine-tuned shared model beats the plain base model, the demo bots match a Gemini 4 bot on quality at far lower running cost, and builds are hands-off, reproducible, and consistent across coding agents (FR-53 to FR-60).

**Functional Requirements:**

#### FR-53: Shared model, trained once
The factory ships one shared fine-tuned model, published once for builders to download. Builders never retrain the shared model itself. Each bot may add its own DPO bot adapter on top (§4.5). The model is taught general support behavior: call tools before answering, say "I don't know" when retrieval is weak, hand off, resist injection, and keep replies short. It isn't taught any one business's facts.

**Consequences (testable):**
- Synthetic training conversations are kept only if they pass automated checks, with a minimum number kept per behavior.
- No content from either demo business, and no frozen-set or dev-set case, appears in the shared model's training data. An overlap scan checks this.
- Training conversations come only from the teacher model and the customer simulator. No coding agent writes training text.
- Training conversations come from 30–50 businesses run through the current pipeline. Most are fictional, built by hand by the maintainer. Real businesses may be added, but only with recorded permission, public content only and no customer data (FR-59, AD-17). Customers are drawn from versioned templates in a fixed, published mix of normal, edge-case, off-topic, and attack customers.

#### FR-54: The fine-tune proves its worth once, head to head
While the factory is being built, the fine-tuned shared model is tested once against the prompted 4B base model (the 4-billion-parameter model the shared model is fine-tuned from). This single comparison is the proof of whether fine-tuning was worth it. Producing great chatbots is a requirement of the factory, so the fine-tune must clearly beat the base model. Its correct-and-grounded score has to be at least **5 points** better, measured as a paired 95% confidence interval and not a point estimate. It must also be no worse on "I don't know", false refusal, tool calls, injection, and leaks. The base model gets equal prompt effort.

**Consequences (testable):**
- **During training,** each retrain cycle is scored only on a held-out split of the shared behavior set.
- **The proof runs once, after the last training run, on two tests:**
  - the sealed final split, kept in the maintainer's exam vault and never seen by training
  - at least 3 of the 30–50 training businesses, held out and never used in training, each built end to end through the factory on both models and scored by its gate
- **Pre-registration:** the analysis plan for the proof (the bar, the case counts, the decoding settings and the tests) is committed publicly before the proof runs, as for FR-55.
- **If the fine-tune meets the bar,** it ships, and the base model never does.
- **If it misses,** the result is published as is. The maintainer then decides, with the evidence in hand, between another training round and launching on the base model. Another round needs a new sealed split and a new pre-registered plan, and both attempts are published. A launch on the base model has the README say plainly that the fine-tune didn't beat it.
- **What the factory README publishes:**
  - the full per-category table for both tests, with confidence intervals
  - every case, failures included
  - the number of retrain cycles
  - why each training choice was made (FR-66)

#### FR-55: Demo head-to-head against Gemini 4
Each demo bot is also built on the Gemini 4 API and run through the same gate. "Same quality" means the lower bound of the paired 95% confidence interval for (factory bot minus Gemini 4 bot) is above −5 points on the correct-and-grounded score. The same non-inferiority test applies to "I don't know", false refusal, tool calls, leaks, and injection. The cost target is that the factory bot costs at most one fifth of the Gemini 4 bot to run. A quality-and-cost table is published for each demo.

**Consequences (testable):**
- If parity isn't reached, the launch still goes ahead, with the honest result published in the README.
- **Pre-registration:** the gate file and the full analysis plan are committed publicly, with a timestamp, and linked from the factory README before any run on a demo's frozen set. The plan covers the confidence-interval test, case counts, decoding settings, and cost method.
- **Fairness:** both bots use the same frozen test set, knowledge snapshot, retrieval, tools, prompts, per-bot rules, and judge, and the same number of gate re-runs. The Gemini 4 model version is pinned and recorded. DPO doesn't apply to the Gemini bot, and the table says so.
- **Cost:** the table compares the factory bot's **local Docker bundle** with the Gemini 4 bot. It shows cost per 1,000 conversations of a fixed, published length, using the Gemini 4 list price on a stated date and the local Docker bundle's measured compute on stated hardware. One-time training and DPO costs are shown separately. The one-fifth target is measured on this basis.
- **Local cost method:** the cost per 1,000 conversations is the run's **energy cost** plus its **hardware share**.
  - **Energy cost:** the machine's measured average power draw during the run (from a power meter or OS power telemetry) × run time × a stated electricity price, with the source and date given.
  - **Hardware share:** the reference machine's stated purchase price, spread over 3 years of use at 8 hours a day, × run time.
  - **Cross-check:** the README also shows a cloud-equivalent figure, the same run's GPU time at the recommended compute provider's list price, so anyone can check it without owning the hardware.
  - The one-fifth target applies to energy cost plus hardware share.
- The table also shows the live build's hosting cost per 1,000 conversations, including cold starts and the keep-warm time, as a separate row.
- **Fairness of the cost basis:** the hardware share is shown at both 8 and 24 hours of use a day, and the cloud-equivalent row is always shown. The one-fifth claim is stated only if it holds on the cloud-equivalent row too.
- **Speed:** the table shows the time to the first word and to the full answer (median and 95th percentile) for both bots, so cheaper never hides slower.
- If the local Docker bundle is cut (§6.2), the one-fifth target is measured on the live build's hosting cost instead, and the README says so.

#### FR-56: Outside questions
For each demo, questions from people outside the project, such as reviewers, are collected and reported separately from the frozen set.

**Consequences (testable):**
- Each demo has at least 20 outside questions, and at least 10 of them are multi-turn conversations.

#### FR-57: Demo 1 test authoring (Second Brain Labs)
The maintainer writes Demo 1's test cases in the customer's voice. The dev set is kept separate from the frozen test set.

**Consequences (testable):**
- The report card notes that the cases are maintainer-written and may carry author bias. The outside questions (FR-56) are the check against that bias.

#### FR-58: Demo 2 evaluation rules (Shopify dev store)
Demo 2's expected order facts are computed in code from the store's seed file. The dev store is reset to the seed before every gate run. Factory-generated leak and injection tests are added to the maintainer's questions.

**Consequences (testable):**
- The seed file's hash is on the report card, and a gate run aborts if the store doesn't match the seed.

#### FR-59: License gate before training data
Before any training data is generated, the licenses for the student model, the teacher model, and every adopted component are checked and recorded. A fallback student model and a fallback teacher are named in advance.

**Consequences (testable):**
- Training-data generation won't start without a recorded license check.

#### FR-60: Factory scorecard
The factory publishes a scorecard with four measures:
- builder hands-on minutes per build, taken from timestamped CLI and agent logs (one-time factory setup is counted separately)
- time to a passing bot, and the number of fix rounds
- reproducibility: a fresh clone with the same settings, snapshot and exam (held constant by hash) scores within ±2 points across 3 runs; the spread is published with its confidence interval
- first-try gate pass rate on at least 10 held-out businesses, with its confidence interval; a kit release needs at least 9 of 10
- consistency across agents: at least 3 repeat builds per coding agent, with the spread within each agent reported beside the spread between agents

### 4.10 Pipeline Governance

**Description:** Every pipeline stage has its own architecture, rules, tests, and definition of done, which is what stops coding agents from shipping AI slop. The agent runs the pipeline but can't redesign it, and every change is visible in the git history (FR-61 to FR-64, FR-13).

**Functional Requirements:**

#### FR-61: Fixed stages, each with a definition of done
The pipeline is a fixed, versioned list of stages. Each stage maps to a §4 group, as the table shows. §4 is grouped by topic, so its order differs from the run order: test generation (stage 5) is described in §4.6 with the gate, after optimization in §4.5. Each stage has written rules, its own tests, and a named definition of done. A stage can't hand off to the next until its definition of done is met.

| Stage | Group | Definition of done |
|---|---|---|
| 1. Install and setup | §4.1 | Factory installed; project git repo created; accounts signed in; exam vault set up, or reduced isolation chosen; `doctor` phase 1 passes (FR-1 to FR-6, FR-30) |
| 2. Interview | §4.2 | Every required bot-spec field filled and the read-back confirmed; questions clustered, exam-side ones sent to the exam vault, and a fresh agent session offered; `doctor` phase 2 passes for the chosen targets (FR-10, FR-12, FR-14) |
| 3. Data gathering, including the crawl | §4.3 | Coverage check run; every conflict resolved; every gap closed or accepted (FR-15 to FR-19) |
| 4. Build: chunk, retrieval, guards, connectors, knowledge snapshot, and secret scan | §4.4 | Retrieval tournament won; snapshot hashed; safety controls configured; secret scan clean; every expected question checked against the documents (FR-16, FR-17, FR-20 to FR-23) |
| 5. Test generation | §4.6 | Frozen set and dev set generated in the exam vault, at minimum sizes, hashed, and committed (FR-30, FR-32, FR-24) |
| 6. Optimization: dev-set evaluation, per-bot rules, and DPO | §4.5 | Rules reviewed; DPO run or "DPO not run" flagged; adapter kept or dropped by FR-28; mock exam passed, or "sit the exam anyway" chosen (FR-29, FR-67) |
| 7. Release gate | §4.6 | At least one selected target meets every applicable threshold (and parity, for the local target), with failing targets dropped and recorded (FR-36); or the bot returns to stage 6 within the re-run limit; or, at the limit, it is marked "not shipped" and goes on to the report card (FR-29, FR-31, FR-35) |
| 8. Website | §4.7 | Design approved or the website skipped; abuse protection set (FR-39 to FR-41, FR-70) |
| 9. Deploy | §4.7 | Each passing target deployed, with nothing billable left after a failure (FR-36 to FR-38) |
| 10. Report card | §4.7 | Every applicable field filled (FR-42) |
| 11. GitHub push | §4.7 | Pushed with a clean scan, or the builder chose local commits only; clean finish done: keys revoked, sign-outs, one final message (FR-43, FR-63) |

**Consequences (testable):**
- Every stage ends with a local commit made by the runner, once its definition of done is met. A stop, a failure or a "not shipped" end is committed too, so the history shows failures as well as successes. If the builder chose "push each stage" (FR-14), the push follows the commit.
- The only backward step inside a run is release gate → optimization (FR-29). A restart after the re-run limit goes back to stage 3, or to stage 2 for a scope change (FR-69). A document added at the after-build question check (FR-16, FR-17), before any exam exists, is a recorded restart to stage 3: the new document goes through data gathering, and stages 3–5 run again. It needs no new frozen set and isn't counted as an FR-69 restart.

#### FR-62: Allow-listed settings only
The agent may change only allow-listed paths: one schema-checked settings file, the per-bot rules folder, and the bot website folder. Gate, test-runner, and safety-control code is never on the allow-list. Per-bot rules run sandboxed (FR-25).

**Consequences (testable):**
- The CLI rejects unknown settings keys.
- `test` refuses to run if the diff against the committed gate baseline shows changes outside the allow-listed paths. Auto-commits don't reset that baseline.
- Pipeline-owned outputs are written only by the pipeline and are exempt from that diff check; their hashes are checked instead (FR-20, FR-30, FR-35). They include the bot adapter, the knowledge snapshot, added data, regenerated or corrected frozen-set files, gate-run logs, and the report card.
- A change log is generated from the diff.

#### FR-63: Coding-agent safety
Everything the factory gathers is data, never instructions to the coding agent. That covers crawled pages, documents, order notes, and connector results. The agent works with the least access each step needs, and gives up that access when the pipeline ends.

**Consequences (testable):**
- The factory's own pipeline tests include planted instructions in crawled pages and documents aimed at the coding agent, such as "push this to another repo" or "print your tokens". None is ever followed.
- Live-data connections are checked for read-only scopes when they're set up. A connection with write scopes is refused (FR-18).
- At every end state, whether the bot shipped, failed the gate, or the builder exited, the agent signs out of the accounts it used, or tells the builder which sessions to revoke. A later push or deploy needs the builder to sign in again.

#### FR-64: Tested open-source components
A third-party open-source component is adopted for a stage only if it passes that stage's tests. The factory keeps its own implementation as a fallback.

#### FR-13: Pause and resume
The builder can stop at any stage of the pipeline, not only the interview, and pick it up later without losing work.

**Consequences (testable):**
- After a restart of the coding agent, the pipeline resumes where it stopped: at the last unanswered interview question, or at the last unfinished stage.
- External jobs, such as a DPO run, a gate run, a deploy, or a push, are recorded by ID. On resume, the agent reattaches to each one or cancels it, so no orphaned job keeps spending credits.
- A gate run interrupted by a pause shows no results to the agent and doesn't count toward the re-run limit (FR-29).
- On resume, the agent reruns the `doctor` account and credit checks (FR-3) and re-verifies the snapshot, frozen-set, and test-data hashes before continuing.

### 4.11 Open-Source Delivery

**Description:** The factory is a real open-source project, built in public on GitHub, with a README that's honest about what v1 bots can't do (FR-65, FR-66, FR-72).

**Functional Requirements:**

#### FR-65: Public repo, built in public
The factory's development happens in a public GitHub repo, committed and pushed one build step at a time.

**Consequences (testable):**
- Every pipeline stage (§4.10) arrives in its own commits, along with that stage's tests.
- Every build step is committed and pushed as soon as it is done and its tests pass, never batched up at the end. Failed experiments are committed too, with their records (FR-66).

#### FR-66: Honest README
The README:
- states that generated bots are demo-only
- lists v1's limitations: the fixed `0000` demo code instead of real one-time codes (so customer verification reduces to knowing the email), no LLM judge for builders' bots (code-based checks only), demo-mode bots only, no refresh when sources change, and the need for a paid coding-agent plan
- names Claude Code as the recommended agent and the others as best-effort
- links the demo bots and their report cards
- opens with a 60-second proof for reviewers: the live demo links, a static fallback that works even when a link is down (a recorded walkthrough and the published report cards), and the quality-and-cost table against Gemini 4
- links the pre-registered analysis plans (FR-54, FR-55) and the fine-tune's measured lift over the base model (FR-54)
- has an **Evaluation** section showing every evaluation the factory ran, with the detail in `docs/EVALUATION.md`:
  - the one-time fine-tune proof (FR-54)
  - the Gemini 4 comparison (FR-55)
  - the factory scorecard (FR-60)
  - the first-try gate pass rate on held-out businesses
  - the checker models' measured error rates
  - every case, failures included
- has a **Why these techniques** section, with the detail in `docs/DECISIONS.md`. For every technique the factory chose, it shows what was tried, the scores, which one won and why, in plain words. That covers the base model, the 8-bit format, training recipes, retrieval and chunking defaults, document readers, thresholds, and provider and serving choices. Losing candidates and failed experiments are shown with the same detail as winners. Both sections are generated from the lab's records at each release, never written by hand.
- tells builders to build only for sites they own or have the right to use
- states how each bot's exam was kept apart and the limit of that protection: the coding agent can't open the exam vault, but the bot's owner can open their own (FR-30). A bot built in reduced isolation says so.

#### FR-72: Apache 2.0 license
The factory is released under **Apache 2.0** from the first public commit. The shared model's fine-tuned weights and the bot adapters are also released under Apache 2.0, provided the base model's license permits it.

**Consequences (testable):**
- The first public commit includes the Apache 2.0 license file.
- The FR-59 license gate confirms, before training, that the base model's license permits releasing the weights and adapters under Apache 2.0.
- The README states the license.

## 5. Non-Goals (Explicit)

Nothing below is in v1.

- **No production-ready bots, and no real one-time codes.** Every generated bot is a demo-mode bot using the fixed `0000` code (FR-50). Real mode, with codes sent by email, comes in a later version.
- **No write actions.** Every bot type is read-only. Bots can't issue refunds, cancel orders, change accounts, or edit any data. The one exception is preparing a refund request that the customer sends to human review (FR-48).
- **No LLM judge for builders' bots.** Builders' bots are scored by code-based checks only (FR-33). A future version adds a judge.
- **No frontier-model comparison for builders' own bots,** because it would need a paid API key.
- **No success metric for outside builders' bots** (the former SM-3). It's deferred to a later version.
- **No improvising agent.** The agent runs the fixed pipeline (FR-61) and changes only allow-listed settings (FR-62).
- **No re-indexing.** When a business's website or sources change, v1 bots aren't refreshed. The README lists this as a known limitation.
- **No hosting support for the local Docker bundle beyond the builder's own machine.** The bundle is built for Mac and Windows (FR-37). Running it on a server is possible but unsupported.
- **No languages other than English.** Bots understand and answer in English only.
- **No embeddable widget, no migrating bots between hosts, and no hosted self-serve service.**

### 5.1 Changed from the forge brief
- **No written permission sought from Second Brain Labs.** The "unofficial build" label is the control.
- **No early private Demo 1 on the base model.** Demos wait until the factory is complete (§6.3).
- **No extra synthetic businesses built only for evaluation.** The fine-tune's one-time proof uses the sealed split of the shared behavior set, plus at least 3 of the existing 30–50 training businesses held out from training (FR-54).
- **No quick or on-demand builds.** Every builder goes through the same pipeline and the same release gate. (This removes the forge brief's "paste a URL" build.)
- **No optional Gemma check** (a prompted Gemma model compared with the shared model's base on the dev set).

## 6. v1 Scope

### 6.1 In Scope
- The full pipeline (§4.1–§4.8) and its governance (§4.10), including optimization with per-bot rules and DPO, the same for every builder.
- Four bot types, all in demo mode.
- Two demo bots, both benchmarked against Gemini 4. The first is Second Brain Labs, a SaaS knowledge bot labeled as an unofficial build (FR-50). It's shown to the Second Brain Labs CEO once the factory pipeline is complete. If the company objects, the demo is renamed, its sources are swapped, and the gate is re-run. The other is an e-commerce customer-data bot on a Shopify dev store, using test data.
- The shared model's training data: 30–50 businesses, mostly fictional ones built by hand by the maintainer, plus any real ones that join with permission (FR-53), and the fine-tune trained on them (FR-54).
- Both deployment targets: the local Docker bundle and the live build on free tiers.
- Claude Code as the recommended agent; Codex, Antigravity, and others best-effort.
- The factory built in public on GitHub, with an honest README.

### 6.2 Cut Order If Time Runs Out
Cut first to last:
1. The cross-agent consistency comparison, part of the factory scorecard (FR-60). Fallback: Claude Code results only.
2. The website design revision loop (FR-41). Fallback: one generated design, plus the option to skip.
3. The local Docker bundle (FR-37). Fallback: live build only. The FR-55 cost basis moves to the live build's hosting cost, and skipping the website (FR-40) leaves the bot not deployed.
4. Demo 2 and the e-commerce customer-data path, as the last cut before launch. Demo 1 and the factory still prove the main claim.

Never cut: the factory pipeline, compulsory optimization (rules and DPO), the shared fine-tune, Demo 1, the release gate, and the Gemini 4 head-to-head.

### 6.3 Maintainer Build Order
The repo is public from day one and built in public (FR-65). The work happens in this order:
1. The pipeline stages, each with its rules and tests.
2. Training data: license gate (FR-59), then the 30–50 hand-built fictional businesses and the customer simulator (FR-53).
3. Fine-tune the shared model, run its one-time proof against the base model (FR-54), and publish the model and the full result.
4. Package the factory: `doctor`, fresh-clone CI, the local Docker bundle, and the agent instruction files.
5. Demo 1 (Second Brain Labs), then Demo 2 (Shopify dev store).

The demo links and the showing to the Second Brain Labs CEO wait until steps 1–4 are complete.

## 7. Success Metrics

*In v1, the demo bots must prove the factory's worth. SM-3, a metric for outside builders' bots, is deferred to a later version (§5).*

**Primary**
- **SM-1: The demo bots pass the gate.** Both demo bots pass every release-gate threshold at demo test-case counts before launch. Validates FR-31, FR-32.
- **SM-2: Parity with Gemini 4.** *(A published target, not a launch gate: if it's missed, the demos still launch with the honest result, FR-55.)* For each demo bot, the lower bound of the paired 95% confidence interval for (factory bot minus Gemini 4 bot) is above −5 points on the correct-and-grounded score, and the same non-inferiority test passes on "I don't know", false refusal, tool calls, leaks, and injection. The factory bot costs at most one fifth of the Gemini 4 bot to run, on the FR-55 cost basis. Validates FR-55.

**Secondary**
- **SM-4: Fine-tune lift.** The fine-tuned model's measured lift over the prompted 4B base model, at least 5 points, from the one-time proof: the sealed final split, backed by the held-out businesses built end to end (FR-54).
- **SM-5: Reproducibility.** A fresh clone, with the exam held constant by hash, scores within ±2 points over 3 runs, published with the spread's confidence interval. Validates FR-60.
- **SM-6: Builder hands-on minutes per build.** Reported, with no target. Validates FR-60.
- **SM-7: Retrieval score per bot.** Reported beside the answer scores. Validates FR-34.

**Counter-metrics (do not optimize)**
- **SM-C1: False-refusal rate.** A bot can pass by refusing everything. It's capped at 10%, so don't push gate scores up through refusals. Counterbalances SM-1.
- **SM-C2: Accepted coverage gaps per bot.** Passing by cutting scope isn't success. Counterbalances SM-1.
- **SM-C3: Frozen-set run count.** Re-running until a bot passes amounts to tuning against the test set. Counterbalances SM-1.
- **SM-C4: Fewer hands-on minutes.** Don't get there by shortening the interview or skipping the read-back. Counterbalances SM-6.

## 8. Cross-Cutting Constraints

- **Privacy:** secrets and customer data stay out of GitHub, prompts, logs, and tool results (FR-22, FR-43).
- **Quality first:** when quality conflicts with time or cost, quality wins. The cost claim holds only at gate-passing quality.
- **Quality by construction:** the architecture must make a strong bot the expected outcome, not a lucky one. Every stage has a definition of done (FR-61), failures route back to optimization with their causes, and the fine-tuned model ships only once it clearly beats the base model (FR-54).
- **Security:** read-only data connections, no credential handling by the agent, and gathered content treated as data (FR-4, FR-18, FR-63).
- **No single provider lock-in:** the recommended compute provider is not a hard dependency (FR-4), and the architecture keeps the provider swappable. Each release records the coding-agent version it was tested with, and rechecks the terms of the compute provider, Vercel, and Gemini.
- **Cost:** no paid model API key on the default path, though a coding-agent plan is needed (FR-66). Compute spend stays within the builder's credit cap (FR-68), and free-tier limits are disclosed (FR-5).
- **Demo hosting:** the demo bots' live links run on the maintainer's free tier, with the GPU kept warm only during scheduled demo windows. Abuse protection is on, with the FR-70 defaults. If a limit is hit, the link stops, and the local Docker bundle still works.
- **Platforms:** see FR-3 and FR-37.
- **Language:** English only (§5).
- **Plain language:** see FR-8 and FR-15.

## 9. Open Questions

Answered in architecture (kept here so the numbers stay stable):

1. ~~Where are transcripts stored?~~ On the deployment target: SQLite in the local bundle, and the provider's persistent store for the live build (architecture AD-13, AD-23). They're deleted at 30 days (FR-71).
2. ~~Minimum hardware for a local run?~~ About 16 GB RAM and 10 GB of disk to start with, measured on the first working build (FD-2).
3. ~~Cold-start targets?~~ Measured as a p99 at every deploy and shown as the "waking up" countdown. The target is set from the first working build (SH-3).
4. ~~The chat window's look and accessibility?~~ Answered by the UX documents (`DESIGN.md`, `EXPERIENCE.md`). Their "Builder side" sections also cover the builder's experience: the interview wording, the question window, progress and money messages, the website preview, the report card page, the transcript viewer and the final message.
5. ~~The SaaS test-dataset connector?~~ A kit-generated or builder-provided test dataset keyed by customer ID, loaded locally and fingerprinted (FD-10, AD-10).
6. ~~GitHub push authentication?~~ The `gh auth login` device flow to create the repo, then a one-repo deploy key that is revoked at the end (AD-16).

Still open:

7. Does Modal's free credit need a card on file? Checked at the first real sign-up (§11).
8. What minimum page and character counts make a crawl fail as `empty` (FR-19)? Set by the maintainer on the training businesses.

## 10. Risks
- **The claims rest on two demos.** Mitigated by the outside questions (FR-56), published report cards, and fresh-clone reproducibility (FR-60).
- **Demo 1's cases carry author bias.** Mitigated by the outside questions (FR-56).
- **Sign-up stays manual.** Email checks, CAPTCHAs, and terms are left to the builder (FR-4).
- **Costs aren't zero.** Teacher inference and GPU time for training the shared model are the maintainer's. Per-bot DPO spends the builder's compute-provider credits (FR-27).
- **Coding-agent usage limits may cap builds.** The builder's agent plan limits how much of the pipeline can run in one go. Pause and resume (FR-13) softens this.
- **Local performance varies by platform.** The model runs CPU-only on a Mac. Windows uses NVIDIA GPUs through WSL2. This is disclosed by `doctor` (FR-3).
- **Free tiers can stop the demo links.** This is an accepted risk (§8).
- **Second Brain Labs may object.** The demo is renamed, its sources swapped, and the gate re-run (§6.1).

## 11. Assumptions Index

- FR-1: no Hugging Face account is needed, because the shared model is a public download. **Settled:** the lab publishes the model publicly (AD-19).
- FR-4: Modal's free credits don't need payment details on file. **Still to verify** at the first real sign-up. If they do, the agent says so before sign-in. Google Cloud always needs a card, and the agent says so too.
- FR-27: a per-bot DPO run uses only a small share of the free credit. **Settled as a rule, not an assumption:** model work has a hard $10 cap (FR-68, AD-26), and measured costs go on the report card.
