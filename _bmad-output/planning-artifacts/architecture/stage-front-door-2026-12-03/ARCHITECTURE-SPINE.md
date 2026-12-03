---
name: 'Stage spine — Front door (stages 1–3: setup, interview, gather)'
type: architecture-spine
purpose: build-substrate
altitude: epic
paradigm: 'kit-held checklists and runner-owned state driving an agent conversation; untrusted text handled by kit code only'
scope: 'Stage 1 install and doctor, stage 2 interview and opt-ins, stage 3 data intake, crawl, document reading, coverage, conflicts and live-data connection'
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-47, FR-48, FR-50, FR-63, FR-72, AD-1, AD-2, AD-3, AD-12, AD-13, AD-15, AD-16, AD-20, AD-22, AD-24, AD-25, AD-26, BD-1, BD-4, BD-6, BD-11, TG-4, TG-5]
sources:
  - ../architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - ../stage-build-2026-11-30/ARCHITECTURE-SPINE.md
  - ../stage-testgen-gate-2026-11-30/ARCHITECTURE-SPINE.md
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
companions: [../explainer-notes.md]
---

# Architecture Spine — Front door (stages 1–3)

## Design Paradigm

The kit holds the checklists: the bot-spec schema, the interview playbook and the capability-to-data templates. The runner holds all answers and progress. The agent holds only the conversation. The agent asks the kit what is still missing and asks only that, through the question window (AD-24).

**Untrusted text** (crawled pages, documents, connector results) is handled by kit code only. The agent never opens raw `data/` files.

```mermaid
flowchart LR
  A[one-line install] --> B[background model download] & C[doctor, phase 1]
  C --> V[exam-vault setup, builder only] --> D[FDE interview: kit says what's missing, agent asks]
  D --> E[read-back confirmed + opt-ins]
  E --> F[clusters sealed; frozen side to exam vault; fresh session]
  F --> C2[doctor, phase 2 for chosen targets]
  C2 --> G[intake: redact first, classify in code]
  G --> H[crawl + reading tournament + screen]
  H --> I[coverage and conflicts]
  I -->|resolved| J[Build]
```

## Inherited Invariants

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-2, AD-3 | initiative spine | `spec/` is written by interview and `data/` by gather. The runner owns state, answers, intents and the budget ledger. |
| AD-12, AD-13, AD-22 | initiative spine | Read-only connections with a scope probe. Public crawl only. Demo test data is fingerprinted. |
| AD-15, AD-26 | initiative spine | The provider is behind a port, and one reservation function decides what credit is needed. |
| AD-16, AD-20, AD-24, AD-25 | initiative spine | The commit choice is collected here. Every choice goes in the ledger. Every question uses the question window. Each stage runs in a fresh session. |
| BD-1, BD-4, BD-6 | Build spine | Redaction runs before any model sees text. The `data_class` classifier comes from `contract/`. The pinned detector is used here too. |
| BD-11, TG-4, TG-5 | Build and gate spines | Questions are clustered at interview close, frozen-side text goes to the exam vault, and TG-4 asks only about items not already accepted. |

## Invariants & Rules

### FD-1 — Install, with honest steps per agent

- **Binds:** FR-1, FR-2, FR-72
- **Prevents:** install paths drifting apart per agent; unverified bootstrap code; large downloads without consent
- **Rule:**
  - **The builder pastes one line into their agent.** It runs a pinned, hash-verified bootstrap that installs the kit with `uv`.
  - **Both agent packs are generated from one source:**
    - **Claude Code** (v2.1.275 or later) installs the factory plugin from its own marketplace in one command. The builder confirms Claude Code's install prompt, and a two-command fallback exists for older versions.
    - **Best-effort agents** get an instruction file and the numbered-choice fallback.
  - **What is disclosed:** every builder approval step is stated, and the sizes of all downloads, including the model and the Docling and OCR models. The disk is checked for size plus a 20% margin. Downloads are resumable, with 3 retries and backoff.
  - **Bundled readers:** only permissively licensed readers are bundled (Docling, trafilatura). Restricted ones (Marker weights, PyMuPDF, MinerU's extra terms) are optional add-ons the builder installs.

### FD-2 — `doctor` runs in two phases, provider-agnostic

- **Binds:** FR-3, FR-4, FR-5, FR-6, AD-7, AD-15, AD-26
- **Prevents:** checking credit before targets are known; Modal hard-coded; a build that can't finish
- **Rule:**
  - **Phase 1, at install:**
    - the compute-provider choice and sign-in. Modal is recommended, and Google Cloud is the second supported provider. Before the sign-in, the agent states each one's credit terms in plain words (AD-15): Modal's $30 every month, or Google Cloud's $300 once for 90 days with a card on file and a possible paid upgrade for GPUs. A provider is accepted only if it has an adapter that passes the AD-15 checklist.
    - the exam-vault setup (AD-7): the builder creates the second workspace (or, on Google Cloud, project), installs the vault, connects the doorbell key and locks the vault, in their own browser and terminal. The agent explains each step with an everyday example (*"like a bike shop handing the final test to an outside examiner, who only ever hands back the score"*). If a second workspace or project can't be created, the builder chooses fix or **reduced isolation** in the question window.
    - the machine facts, shown pass or fail but never failing phase 1: they only decide whether the local target can be picked (phase 2, FR-6)
    - the prerequisite list (Docker, WSL2, drivers, Docker Desktop license note)
    - git: installed, with a name and email set. If either is missing, the builder sets them in their own terminal, or picks a project-only identity in the question window. The project folder becomes its own fresh git repo, even if it sits inside another repo, and the first commit is made when stage 1 is done (AD-3).
  - **Phase 2, after the interview opt-ins and again at the stage 4 and 5 boundaries:**
    - credit, checked with the `contract/` reservation function. The hosting reserve counts only when the live target is chosen.
    - local-target hardware: 16 GB RAM and about 10 GB of disk
    - Vercel, for the live target only
    - the FR-5 free-tier disclosure, for the live target only
  - **Target selection:** the build cannot start without at least one runnable target. If none is possible, the agent explains why and offers pause or exit.
  - **Sign-ins:** done by the builder in the agent's browser. The agent never handles passwords or payment.

### FD-3 — Runner-owned interview state

- **Binds:** FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14
- **Prevents:** agents skipping fields; answers lost or duplicated on resume; a transcript acting as state
- **Rule:**
  - **What's missing:** the bot-spec schema lives in `contract/`. `factory interview next` returns the missing fields and the next playbook move.
  - **Answers:** every answer is sent through the CLI into runner-owned state, idempotent by `answer_id`. Draft answers stay in the runner state until the read-back is confirmed. Resume uses a state cursor, never a transcript.
  - **Reformulations:** after 3 per field, the agent offers a suggested answer or a pause.
  - **Suggested questions:** marked `agent_suggested` and never counted toward the 10 real questions. Questions that depend on sources are suggested only after gather. Because the exam side is sealed at interview close (FD-6), questions approved after that point always go to the probe side, never the exam. They're clustered and hashed the same way, and the report card counts them.
  - **Opt-ins:** the targets and the commit choice are collected here (FR-14): commit each stage and push once at the end (recommended), commit and push each stage, or local commits only. The prompt lists what is never committed or pushed. With "push each stage", the repo and its key are set up as soon as the interview closes (AD-16).

### FD-4 — Forward-deployed-engineer interview playbook

- **Binds:** FR-7, FR-8, FR-9
- **Prevents:** form-like, jargon-heavy interviews a non-technical owner can't answer well
- **Rule:**
  - **The playbook:** `kit/ladders/interview.yaml`, maintainer-curated and frozen per release.
  - **The opening is fixed:** business and real customer questions come first (FR-7), and company and bot type come early (FR-9).
  - **After that, the order adapts:** today's reality, walk-throughs, hard cases, their people (FD-5), how they sound, what good looks like.
  - **How the agent asks:** no technical terms, examples before rules, reflect back what it heard, choices in the question window, stories as free text. The open-question, read-back and health-check patterns are in the UX `EXPERIENCE.md` (Builder side).
  - **Scope:** proposed from the builder's examples and confirmed by the builder.

### FD-5 — Human in the loop is specified

- **Binds:** FR-10, FR-47, FR-48
- **Prevents:** a bot with a contact address but no rules for when to use it
- **Rule:** the bot spec records:
  - **the hand-off contact:** an email whose domain has an MX record (with an A-record fallback; a lookup timeout warns rather than fails), or a link that loads
  - **hand-off triggers:**
    - fixed: an explicit request for a person, and refund requests
    - on by default: two failed attempts in a row, damaged or missing order complaints, and legal, medical or safety topics
    - off by default, with a warning when turned on: "seems upset"
  - **availability hours and timezone**, with the out-of-hours wording
  - **what the human receives:** a summary and a transcript link
  - **the promises the bot may make**

  Every trigger becomes a hand-off case in testgen.

### FD-6 — Interview close seals the questions and retires the context

- **Binds:** FR-30, AD-25, BD-11, TG-5
- **Prevents:** frozen-side questions surviving in a long-lived coordinator session or moving sides on a reopened interview
- **Rule:**
  - **Sealing:** at read-back confirmation, questions are clustered. Each question's side (frozen or probe) is fixed by salted hash, is sticky, and never changes on a reopened interview. Frozen-side text is sent through the doorbell key to the exam vault (AD-7) and then deleted from the machine. Only salted hashes stay in `spec/`.
  - **Fresh session:** the builder is then asked, through the question window, to continue in a fresh agent session. The run resumes from runner state, and no interview transcript is carried into later stages.
  - **Agents without fresh sessions:** the exam is marked `interview_context_tainted`, and this is disclosed on the report card.

### FD-7 — Untrusted text never reaches the agent or a model unscreened

- **Binds:** FR-19, FR-22, FR-63, AD-13, BD-1, BD-6
- **Prevents:** crawled or uploaded text instructing the coding agent; secrets or PII reaching a model or the provider
- **Rule:**
  - **Kit code only:** all fetching, reading, classification and screening runs in kit code.
  - **Order of work:**
    1. The shared redactor (secrets and PII) runs first.
    2. `data_class` comes from the `contract/` classifier. It is code-only, and its version is recorded.
    3. The pinned BD-6 detector screens the text.
  - **Model steps:** these are fact extraction and coverage judging. They run only on redacted text, in a main-workspace provider job costed under AD-26. This job never touches the exam vault.
  - **What the agent sees:** only summaries. Flagged passages are shown inside an escaped, length-capped data envelope.
  - **Suspicious passages:** the builder may **remove (Recommended)** or **keep** each one.
    - A kept passage survives only as an escaped quotation, exempt from BD-6 by its exact fingerprint.
    - It is counted outside BD-6's 2% cap and listed on the report card.
  - **Crawling:**
    - public pages only, with no cookies
    - private-range redirects blocked
    - robots.txt and noindex respected
    - 500 pages and 30 minutes of active time, continuing only if at least 80% of attempted pages succeed
    - reason codes `robots`, `auth`, `js_render` and `empty`
    - polite request pacing
  - **Uploaded documents:** follow the same rules.

### FD-8 — Reading tournament, frozen per source

- **Binds:** FR-15, BD-2, BD-4
- **Prevents:** different machines producing different text for the same source, which changes `content_hash`
- **Rule:**
  - **Readers:** reader versions are pinned, with a fixed tie-break order.
  - **Scoring:** each document is scored in code on text coverage, table row and column consistency, and reading order.
  - **Freezing the result:** the winning text is frozen per (source hash, reader-set hash) and passed through one shared normalizer before `content_hash`.
  - **Scans:** OCR is tried. If nothing succeeds, the builder is asked for a better copy.

### FD-9 — Coverage and conflicts, with one gap ledger

- **Binds:** FR-16, FR-17, FR-32, TG-4
- **Prevents:** gaps asked about twice with compounding caps; invented or missed conflicts
- **Rule:**
  - **Coverage at gather:** at capability level. A gap offers **add data** or **accept**.
  - **One gap ledger:** accepted gaps go into one ledger keyed by capability or question. A single 30% cap and the FR-32 minimums apply to all of it. The cap is measured by one `contract/` function: the share of expected customer questions accepted as gaps, where a capability gap counts every question it covers, and expected questions are the builder's, the approved suggestions and the scope-generated ones. TG-4 later asks only about questions not already in the ledger.
  - **Facts:** facts must carry verbatim quotes, which code string-matches against the source.
  - **What counts as a conflict:** two verified quotes on the same normalized subject and scope, or one quote against the spec.
  - **Resolving a conflict:** every conflict must be resolved by fixing or removing a source, or by revising the spec, which reopens the interview without moving any question's side. The builder may dismiss a false pair with a recorded reason.
  - **Measuring the conflict check:** its recall is measured on lab fixtures.
  - **Early content check (FR-16):** a `contract/` function counts the distinct answerable topics in the gathered content and compares them with what the exam and the practice sets need. It runs here, at stage 3, so a small site is never blocked late:
    - **enough:** full size.
    - **enough for the exam only:** the builder picks add content, **small-site mode** (FR-24, TG-3), or pause.
    - **not enough for the exam:** the builder picks add content, pause, or "not shipped". The FR-32 minimums never shrink.
    - The count looks only at the content, never at the exam, so it runs safely outside the vault. TG-3 checks it again when it writes the sets.

### FD-10 — Live data: development store, read-only, never real customers

- **Binds:** FR-18, FR-50, AD-12, AD-22
- **Prevents:** a production store in a demo bot; write access; real personal data; credentials in chat
- **Rule:**
  - **Shopify setup:** the connection is a Dev Dashboard app, set up through plain guided steps. Its credentials go only into the builder's terminal or secret store. The kit's secret reader returns pass or fail only.
  - **Checks before acceptance:**
    - The API must confirm a **development store**.
    - A scope probe and a sample query must show read-only access, including the protected-customer-data fields the bot needs.
    - The probe re-runs at build, gate and session start.
  - **Test data:** generated by the kit as files the builder imports into the development store, then fingerprinted.
  - **SaaS:** a kit-generated or builder-provided **test** dataset keyed by customer ID, loaded locally and fingerprinted.
  - **Real customer files:** never imported or routed anywhere.
  - **Blocking:** a customer-data bot's missing connection is never offered as "accept". Gather can't close until the connection passes.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Bot spec | `spec/bot_spec.yaml`, schema in `contract/`; drafts in runner state |
| Source record | `{source_id, origin, hash, data_class, classifier_version, reader, reader_set_hash, reading_score}` in `data/sources.json` |
| Gap ledger | `spec/gaps.json`: `{key, kind: capability\|question, accepted_at, reason}` |
| Playbook and templates | `kit/ladders/interview.yaml`, `kit/ladders/gather.yaml` |

## Deferred

| Item | Why it can wait |
| --- | --- |
| Exact playbook wording, capability templates, reader score weights | Curated and tuned by the maintainer in the lab |
| FR-63 end-state sign-out details | Ship stage spine |
| Medium and low reviewer findings not folded in | `reviews/`; story-level |
