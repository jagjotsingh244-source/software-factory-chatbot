---
name: 'Stage spine — Ship (stages 8–11: website, deploy, report card, push)'
type: architecture-spine
purpose: build-substrate
altitude: epic
paradigm: 'gated release pipeline: approve design → deploy passed builds with write-ahead intents and rollback → render report and README from one facts snapshot → scanned push → clean finish'
scope: 'Stage 8 website, stage 9 deploy (local bundle and live), stage 10 report card and bot README evaluation section, stage 11 GitHub push, end-of-run cleanup and the transcript viewer'
status: final
created: '2026-12-03'
updated: '2026-12-03'
binds: [FR-4, FR-5, FR-30, FR-35, FR-36, FR-37, FR-38, FR-39, FR-40, FR-41, FR-42, FR-43, FR-45, FR-50, FR-63, FR-66, FR-70, FR-71, AD-3, AD-5, AD-8, AD-13, AD-14, AD-15, AD-16, AD-20, AD-22, AD-23, AD-24, AD-25, AD-26, TG-5, TG-7]
sources:
  - ../architecture-dark-factory-chatbot-2026-11-30/ARCHITECTURE-SPINE.md
  - ../stage-testgen-gate-2026-11-30/ARCHITECTURE-SPINE.md
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
companions: [../explainer-notes.md]
---

# Architecture Spine — Ship (stages 8–11)

## Design Paradigm

Ship only publishes what passed. Every external action (deploy, delete, push, key creation or revocation) is a write-ahead intent in runner state (AD-3). Everything a reader sees about quality, on the report card or in the README, is rendered from one facts snapshot.

The live bot has two parts on the compute provider: a CPU-only **front desk**, which checks limits and the hosting reserve, and a GPU **model** server, which the front desk wakes only when the visitor starts typing or taps a chip, and the limits allow it. Opening the page never wakes it. The website is a static site on Vercel.

```mermaid
flowchart LR
  A[gate-passed builds + local parity] --> B{live passed?}
  B -->|yes| C[website: builder's design + limits] --> D[preview → revise → approve]
  D --> E[provider: front desk + GPU model] --> F[Vercel static site] --> G[canary smoke test]
  G -->|fail| R[rollback → verify nothing running]
  B -->|local passed| H[Docker bundle by digest + scan]
  B -->|nothing passed| I
  G -->|ok| I[one facts snapshot → report card + README]
  R --> I
  H --> I
  I --> J{push choice?}
  J -->|yes| K[full-history scan → push → footers match]
  J -->|no| L[clean finish: revoke keys, sign out, one summary]
  K --> L
```

## Inherited Invariants

| Inherited | From parent | Binds here |
| --- | --- | --- |
| AD-3 | initiative spine | Every external action is a write-ahead intent. Resume re-verifies the build hash and the builder's approval first. |
| AD-5 | initiative spine | The agent edits only the schema-checked style file in `site/`. |
| AD-8, TG-7 | initiative and gate spines | Only gate-passed builds ship. The local build also needs its parity pass. |
| AD-13, AD-14, AD-23 | initiative spine | Transcripts stay on the target. Limits are checked by the front desk before the GPU wakes. State lives in SQLite with a single writer (AD-23 amended). |
| AD-16 | initiative spine | The repo is created with the builder's GitHub login. Pushes during the run use the one-repo key, which is revoked at the end unless the builder keeps it (AD-16 amended). |
| AD-20, AD-25, AD-26 | initiative spine | Report facts come per stage. Tokens are counted per stage. The hosting reserve is metered in awake time as billed. |
| AD-22, AD-24 | initiative spine | The Demo label and fingerprints are kept. Every choice goes through the question window. |
| TG-5 | gate spine | Exam cases are published only from the shipped run, after the exam is retired. |

## Invariants & Rules

### SH-1 — Website: full design freedom, required elements always visible

- **Binds:** FR-39, FR-40, FR-41, FR-45, FR-50, FR-70, FR-71
- **Prevents:** a design change hiding the safety and honesty elements; third-party trackers; unsafe reply rendering
- **Rule:**
  - **Design freedom:** the builder has full control of the website's design (layout, colors, light or dark theme, fonts, imagery, the whole page), described in their own words and revised until they approve it (FR-39, FR-41). The agent may edit anything in `site/` except `site/locked/`.
  - **The locked chat behavior** (`site/locked/`) is the only part the agent can't edit. It renders replies as React text, never raw HTML. Links must be `https` or `mailto`, and must point to snapshot sources or the hand-off target. The builder restyles its look freely through its style hooks, but these always stay present:
    - the Demo label, and for Demo 1 the "unofficial build" label (FR-50)
    - the sources under each answer
    - the "conversations are recorded" notice
    - the limit, "Demo paused" and retry messages
    - the waking-up status
  - **The release check, whatever the design:** a real-browser test at phone, tablet and desktop sizes checks that every required element is visible, unobscured and readable. That includes 4.5:1 contrast for text and 3:1 for the status dots, against the builder's own colors. A content security policy allows only the site itself and the bot's front desk, and a network test fails if the page contacts any other host. Fonts and images are self-hosted. A design that fails is sent back with the reason in plain words.
  - **Suggestion chips:** the ship stage fills them only from probe-side questions in `spec/`, never from exam-side ones, which exist only in the exam vault (AD-7). The release check fails if a chip's text matches an exam-side salted hash.
  - **Approval:** every revision gets a preview, and the site deploys only after the builder approves it.
  - **Limits are set in the same step.** The defaults and the awake-hours reserve are shown. Turning protection off needs a warning and an explicit confirmation.
  - **Vercel's terms:** the free plan is for personal and non-commercial use. The agent tells the builder this plainly, including that commercial use needs a paid Vercel plan.
  - **Skipping the website** removes the live target (FR-40).

### SH-2 — Local Docker bundle

- **Binds:** FR-35, FR-37, FR-40, FR-71, AD-8, AD-13
- **Prevents:** shipping an untested local build; credentials inside the bundle or visible in `docker inspect`
- **Rule:**
  - **Contents:** a Docker Compose bundle with the llama.cpp server (the gated `Q8_0` file), the runtime, the static site, and SQLite volumes for the index, sessions and transcripts.
  - **Manifest:** records both the gate tuple and this build's image digest, architecture and backend.
  - **Parity:** the parity check runs through this exact bundle, bound to its digest. The bundle ships only if the parity check passes.
  - **Credentials:** a launcher prompts in the terminal with echo off. It writes the credential to an owner-only file in the builder's config folder, outside the bundle, mounted read-only. The entrypoint refuses to start without it, and this is tested on Mac, Windows and Linux.
  - **Excluded and scanned:** `.env*` files are excluded, and the image passes the secret scan.
  - **Transcripts:** deleted after 30 days, both on start-up and on a schedule. The local viewer listens only on `127.0.0.1`, and an explicit export step hands a transcript to the hand-off target.

### SH-3 — Live deploy, in order, with full rollback

- **Binds:** FR-38, FR-63, FR-70, AD-3, AD-14, AD-15, AD-23, AD-26
- **Prevents:** half-deployed bots; spam waking the GPU; a meter that undercounts billing; sign-out before cleanup
- **Rule:**
  - **The front desk:** a CPU-only function with at most one container. It checks the rate limits, the daily cap and the hosting reserve before it wakes the GPU model server (scale-to-zero, at most one container: a T4 on Modal, an L4 on Google Cloud). Counters and the meter live in the provider's persistent store (AD-23: SQLite on a Modal Volume, or Firestore on Google Cloud), written only by the front desk. A charge is written before the wake starts, so a crash can't lose it.
  - **Credit expiry:** on a one-time credit (AD-26), the front desk also pauses the bot on the credit's expiry date unless the builder chose paid hosting.
  - **When the model wakes:** page loads and status polls reach only the front desk. The website asks for a wake when the visitor starts typing or taps a chip. The front desk allows at most one wake per visitor every 10 minutes, checked against the limits and the reserve, and charges it to the meter even if no message follows.
  - **The meter:** each wake is charged conservatively: cold start plus request time plus the provider's billed idle window. If a worst-case wake no longer fits the reserve, the bot shows "Demo paused — limit reached" and doesn't wake.
  - **Deploy order:**
    1. Reserve the Vercel project URL.
    2. Deploy the provider app with that origin allow-listed.
    3. Measure the cold-start p99 by direct wakes.
    4. Deploy the site, with its timeout set above that p99.
    5. Run a canary smoke test on the public URL.
  - **The canary:** a fixed question outside the exam, holdout and dev sets. It checks the answer, sources, Demo label and limit headers. Its transcript and counters are then removed with a one-time token, and its cost is charged to the meter.
  - **Rollback:** any failure removes the site and stops the app. The kit then confirms that no compute is left running, and lists any remaining stored items with their cost. Only after that does sign-out happen.
  - **Re-ships:** these go blue/green. The new version is deployed and smoke-tested, then traffic is switched, so a failed re-ship never takes down a working bot.

### SH-4 — Only what passed ships

- **Binds:** FR-35, FR-36, TG-7
- **Prevents:** deploying a build the gate or the parity check never covered
- **Rule:**
  - **Live:** deploys only the gated image digest and tuple.
  - **Local:** ships only with a gate pass plus a parity pass bound to its bundle digest.
  - **At start-up:** the runtime refuses service if its tuple doesn't match its manifest.
  - **Failed targets:** not deployed. With no targets left, the bot is marked "not deployed".

### SH-5 — Report card from one facts snapshot

- **Binds:** FR-42, AD-20, AD-25, AD-26
- **Prevents:** report cards written from memory; missing fields; the report card and README disagreeing
- **Rule:**
  - **Order:** deploy → scan → append the final facts (deploy records) → freeze `facts.json` → render the report card and README → publish the static copy (SH-6). With a push choice, stage 11 then appends the repo facts (repo name, any rewrite) as a new facts version and re-renders both before the push; footers are re-matched.
  - **Footers:** both carry the same `facts.json` hash, and the push step checks that they match.
  - **Definition of done:** the per-bot-type field list lives in `contract/`, and the stage fails if any applicable FR-42 field is missing.
  - **Layout:** a plain summary sits on top, then every field, including credits, tokens per stage and the honest limits. The page order (verdict, final exam, how it was built with commits, what it can't do, money and tokens, technical details, facts footer) and its print version are set in the UX documents (Builder side: Report card, and `mockups/builder-report-card.html`).

### SH-6 — The bot's README shows its whole evaluation

- **Binds:** FR-30, FR-42, FR-43, FR-66, TG-5
- **Prevents:** a README that overstates quality, cherry-picks passes, or drifts from the report card
- **Rule:**
  - **What's in the README:** an **Evaluation** section rendered from the frozen facts. It holds:
    - a per-target gate table with each category's score, pass mark, pass count, margin of error, and pass or fail
    - every stage check
    - the demo-only statement
    - the honest limits
    - the build mode: full size, or small-site mode with the smaller practice-set sizes (FR-24). The exam is full size either way.
    - the per-stage commit list, so a reader can follow how the bot was built, failures included (FR-61)
  - **`EVALUATION.md`:** lists **every** case of the shipped gate run, identified by its fixed run ID. Each entry shows the question (the whole conversation for multi-turn cases), the expected behavior, the result over 3 seeds and the failure type, with failures marked. Failed injection cases are published in full, by the user's choice. This is acceptable because v1 bots are read-only demos on test data.
  - **Privacy:** personal data is redacted rather than whole cases dropped, and fingerprinted demo test data is exempt.
  - **When:** cases are released only for an exam that has been retired: after the final gate run, or when the bot ends "not shipped" or the builder exits. `EVALUATION.md` is committed only after the staged-file scan and pushed only after the push scan (FR-43). The cases and their results come from the exam vault's `release` endpoint, which answers only for a retired exam (AD-7).
  - **Where the evaluation lives:** a public repo (the two demo bots) serves the README and `EVALUATION.md` directly. For a private repo or no repo, stage 10 publishes a static copy of the report card and evaluation: uploaded to the live site as static files (no runtime redeploy), and written to the local bundle's `report/` folder, which the bundle's site serves from outside the parity-bound image. "How this bot was tested" then works on every shipped target.
  - **The lab never trains on published bot exams.** Publishing is safe for later bots because shared-pattern questions are freshly worded for every bot (TG-1).

### SH-7 — GitHub push and key lifecycle

- **Binds:** FR-14, FR-43, FR-63, AD-16
- **Prevents:** orphan repos; keys that outlive the run; secrets in history
- **Rule:**
  - **Creating the repo:** done with the builder's GitHub login, as a private repo tagged with the bot ID. A numeric suffix is added if the name is taken. On resume, the runner finds the repo by its tag, never by creating a second one.
  - **Adding the key:** the one-repo write deploy key is added and verified with a dry push. The broad login is then signed out at once, before the push itself, so it exists for only a few minutes: at stage 11 for "push once at the end", or at the end of stage 2 for "push each stage" (AD-16).
  - **Stage 11 with "push each stage":** the earlier stages are already on GitHub, so stage 11 pushes only the last stages' commits, then checks that the remote matches the local history.
  - **Before every commit and every push:** a scan of the staged files runs before each local commit, and a full-history secret and customer-data scan runs before every push. Either stops on any finding.
  - **History rewrites and force-pushes:** need the builder's confirmation, and the report card notes them.
  - **Exposed secrets:** a secret found in already-pushed history counts as exposed and must be rotated by the builder.

### SH-8 — Transcript viewer access

- **Binds:** FR-71, AD-13
- **Prevents:** a transcript ID alone opening a transcript; shared, unrevocable keys; stored-script attacks
- **Rule:**
  - **Keys:** each viewer holder (the builder, the hand-off target) gets their own key. Keys are stored as hashes, sent in request headers only, and can be rotated or revoked without a redeploy.
  - **The live viewer** is served by the CPU front desk. It shows transcripts as plain text, is rate-limited, and compares keys in constant time.
  - **Transcript IDs** are random 128-bit values. Viewer keys are added to the scan patterns.
  - **The viewer page:** the key is typed into a password field, kept in the page's memory only and never put in the address. The list, the redaction marks and the states are set in the UX documents (Builder side: Transcript viewer, and `mockups/builder-transcript-viewer.html`).

### SH-9 — Clean finish

- **Binds:** FR-63, AD-7, AD-16, AD-24
- **Prevents:** lingering access; cleanup out of order; the builder not knowing where things are or how to stop costs
- **Rule:**
  - **At every end state (shipped, failed or exited), in order:**
    1. finish any rollback. If a rollback can't confirm that something stopped, the agent lists it with the link to stop it by hand, and the cleanup carries on.
    2. confirm nothing is running unintentionally, in the main workspace and in the exam vault
    3. delete scratch files on the provider: DPO checkpoints, losing tournament indexes and temporary volumes, keeping only the shipped artifacts. Provider secrets the live bot doesn't need are deleted too.
    4. revoke the deploy key and delete its local private key, unless the builder explicitly keeps them for later pushes
    5. sign out of the CLI tools, and tell the builder which app authorizations to revoke on each provider's site, because CLI sign-out doesn't revoke tokens
    6. leave the exam vault's doorbell key in the keychain for the next bot, and tell the builder how to remove it (`factory vault disconnect`, then revoke the token in the vault dashboard) when they stop building. Retired exams stay in the vault so later exams can be checked against them.
  - **Final message:** one message holds:
    - the link
    - the bundle path
    - the report card
    - the repo
    - the awake hours left
    - how to stop the live bot

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Report outputs | `ship/report/report-card.html` and `.md`, `README.md` Evaluation section, `EVALUATION.md`, all with a `facts.json` hash footer |
| Deploy record | `ship/deploy.json`: `{target, tuple_hash, image_digest, arch, backend, provider_ids, deployed_at, cold_start_p99, link}` |
| Site folder | `site/` is the builder's to redesign; `site/locked/` (chat behavior and required elements) is never on the allow-list |

## Deferred

| Item | Why it can wait |
| --- | --- |
| Example website styles and style-token schema | `bmad-ux` (PRD Open Question 5) |
| Factory repo README content (FR-66: demo-only statement, limits, 60-second proof, cost table) | Owned by the lab and release work, not the per-bot ship stage |
| Medium and low reviewer findings not folded in | `reviews/`; story-level |
