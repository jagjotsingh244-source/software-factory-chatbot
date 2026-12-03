---
name: 'Dark factory chatbot — SLM support-bot factory'
type: architecture-spine
purpose: build-substrate
altitude: initiative
paradigm: 'pipes-and-filters with stage contracts (factory kit) + hexagonal ports-and-adapters (bot runtime)'
scope: 'v1: factory kit (builder pipeline), generated bot runtime, maintainer lab (training businesses, shared fine-tune, demos)'
status: final
created: '2026-11-30'
updated: '2026-12-03'
binds: [FR-1..FR-72]
sources:
  - _bmad-output/planning-artifacts/prds/prd-dark-factory-chatbot-2026-11-29/prd.md
  - _bmad-output/planning-artifacts/prds/prd-dark-factory-chatbot-2026-11-29/addendum.md
  - _bmad-output/planning-artifacts/research/technical-learning-resources-for-designing-an-slm-2026-11-29/resource.md
  - spikes/multi-lora-qwen35/RESULT.md
companions: [../stage-front-door-2026-12-03/ARCHITECTURE-SPINE.md, ../stage-build-2026-11-30/ARCHITECTURE-SPINE.md, ../stage-testgen-gate-2026-11-30/ARCHITECTURE-SPINE.md, ../stage-optimize-2026-11-30/ARCHITECTURE-SPINE.md, ../stage-ship-2026-12-03/ARCHITECTURE-SPINE.md, ../explainer-notes.md]
---

# Architecture Spine — Dark factory chatbot

*This is the initiative spine. Each stage has its own spine with the detailed rules: front door (FD), build (BD), test generation and gate (TG), optimize (OP) and ship (SH), listed under `companions`.*

## Design Paradigm

Four units. Each has one paradigm.

| Unit | Paradigm | Lives in |
| --- | --- | --- |
| **Contract**: the definitions every unit must share | Shared-kernel library with no dependencies of its own | `contract/` |
| **Kit**: the pipeline a coding agent drives for a builder | Pipes-and-filters with stage contracts: each stage is a filter over hashed artifacts, gated by its own definition of done | `kit/` |
| **Runtime**: the bot that ships | Hexagonal: an answer core that reaches the world only through ports | `runtime/` |
| **Lab**: maintainer-only (training businesses, teacher data, shared fine-tune, technique-ladder tuning, demos) | A client of the kit, plus training jobs | `lab/` |

```mermaid
flowchart LR
  lab[lab/] --> kit[kit/]
  lab --> runtime[runtime/]
  kit --> runtime
  kit --> contract[contract/]
  runtime --> contract
  lab --> contract
```

Dependency direction is a rule. `contract/` imports nothing from the other units. `runtime/` imports only `contract/`. `kit/` never imports `lab/`; the lab hands the kit its outputs as data (AD-20). A shipped bot runs with `runtime/`, `contract/` and its own artifacts only.

## Invariants & Rules

### AD-1 — The PRD's eleven fixed stages [ADOPTED]

- **Binds:** FR-61, FR-67, every kit stage
- **Prevents:** stages skipped, merged or reordered for a particular bot
- **Rule:** stages run in FR-61 order: 1 setup, 2 interview, 3 gather, 4 build, 5 testgen, 6 optimize, 7 gate, 8 website, 9 deploy, 10 report, 11 push. Each stage declares its inputs, outputs, checks and definition of done, and hands off only when its DoD passes.
- **CLI mapping:**
  - `doctor` → stage 1
  - `interview` → 2
  - `gather` → 3
  - `build` → 4
  - `testgen` → 5
  - `optimize` → 6
  - `test` → 7
  - `ship` → 8–11, as sub-stages in that order

### AD-2 — One owner stage per artifact folder

- **Binds:** every kit stage, FR-20, FR-35, FR-62
- **Prevents:** two stages writing the same artifact; an upstream edit silently invalidating downstream results
- **Rule:** each bot-project folder has exactly one writer:

  | Folder | Writer |
  | --- | --- |
  | `spec/` | interview |
  | `data/` | gather |
  | `snapshot/` | the snapshot builder |
  | `tests/` | testgen: `dev_fit`, the `dev_holdout` and rehearsal rates, the `pair_source` list, and the committed frozen-set hash, never frozen content |
  | `optimize/` | optimize |
  | `gate/` | gate |
  | `ship/` | the website, deploy, report and push sub-stages, each in its own subfolder |

  - The snapshot builder is a single function. `build` calls it for the first version, and `optimize` may call it again with allow-listed retrieval settings.
  - Each snapshot version is content-addressed (`snapshot/<snapshot_id>/`), and `optimize/` records which version is selected.
  - A stage reads upstream folders and writes only its own. It records the SHA-256 of every input it read. If an upstream hash changes, every downstream stage is marked stale and must re-run.  - **Runner-owned shared files** are the one exception: the gap ledger `spec/gaps.json` (gather and testgen add entries), `spec/question_clusters.json` (written at interview close), `gate_commitment.json` at the project root (content and probe hashes), and the per-stage sections of `ship/report/facts.json`. A stage changes them only through runner calls that add its own entry or section; a reader records the hash of the entries or section it read, so an unrelated addition marks nothing stale.

### AD-3 — The runner owns pipeline state, with write-ahead intents

- **Binds:** FR-13, FR-29, FR-68, FR-69
- **Prevents:** orphaned paid jobs after a crash; concurrent commands racing on progress; the agent editing attempt counts or the budget
- **Rule:** only the kit runner writes `state.json`, the attempt log and the credit-budget ledger, under a file lock.
  - Before submitting any external job (DPO, gate, deploy, push), the runner records an intent with an idempotency tag. After submission it records the provider's job ID.
  - On resume, it looks up each intent's job by tag with the provider, then reattaches or cancels. It then re-runs `doctor` and re-checks hashes.
  - `state.json` never holds secrets.
  - **A commit at the end of every stage:** once a stage's definition of done is met, the runner stages the project files, runs the secret and customer-data scan on them, and makes one local commit (FR-61). Stops, failures and "not shipped" ends are committed too. The commit message names the stage, the attempt and the settings hash. Commits are made by the runner, so the agent can't skip or rewrite them. If the builder chose "push each stage" (FR-14), the push is a write-ahead intent like any other external job.

### AD-4 — Every stage runs the engineer's loop

- **Binds:** every kit stage, FR-24, FR-29, FR-69
- **Prevents:** a stage passing weak output forward; untracked ad-hoc retries; hidden backward jumps
- **Rule:** each stage declares checks with thresholds, maps failing checks to cause codes, and holds an ordered technique ladder for each cause.
  - **On a failure:** diagnose, apply the next ladder technique, re-run from the saved inputs, and re-measure, up to the stage's attempt cap.
  - **Records:** every attempt is logged with its settings hash and dev-set scores, and the best attempt by dev-set score wins.
  - **Backward steps:** the only backward step inside a run is gate → optimize, with at most 3 re-runs (FR-29). If a stage's cause belongs to an earlier stage, the stage does not jump back. It stops and recommends a restart (FR-69): back to gather for a data change, or to interview for a scope change. A document added at the answerability check (TG-4) is such a restart to gather; no exam exists yet, so it needs no new frozen set and isn't counted as an FR-69 restart.
  - **When it stops (stop and ask):** it names the top 3 causes and the data or scope change that would help most, in plain words. The builder then chooses: **proceed** or **fix**.
    - **Proceed:** only when every top cause is a quality cause the stage's ladder file marks proceedable, never for safety, integrity, conflict or minimum-size causes; if any top cause isn't proceedable, proceed isn't offered. It is flagged on the report card, and the release gate still decides whether the bot ships.
    - **Fix:** a runner-recorded restart (FR-69). The choice is appended to the decisions ledger (AD-20).

```mermaid
flowchart TD
  run[run stage] --> measure[measure checks on dev set]
  measure -->|DoD met| next[next stage]
  measure -->|fail| diag[map failures to cause codes]
  diag --> own{cause owned by this stage?}
  own -->|no| stop[stop and ask: top-3 causes; builder chooses proceed-flagged or fix]
  own -->|yes| ladder{technique left and attempts < cap?}
  ladder -->|yes| apply[apply next technique] --> run
  ladder -->|no| stop
```

### AD-5 — Technique ladders are frozen data; the agent edits only allow-listed paths

- **Binds:** FR-25, FR-62, AD-4, lab
- **Prevents:** the coding agent improvising untested techniques, or changing gate, test-runner or safety code
- **Rule:**
  - **Ladder files:** checks, thresholds, cause codes, technique ladders and the settings allow-list are versioned data in `kit/ladders/`. Only the maintainer changes them, after tuning on the training businesses, and they are frozen for each kit release. Every other tunable number (a `contract/` tolerance or range, a runtime threshold or cap, a stage-config value such as those in `gather.yaml`, a redactor target) lives in a ladder file or in `contract/constants.yaml`, never inline in code. A value with no lab evidence record is marked `provisional: true` with a one-line reason.
  - **What the agent may change:** the agent picks only the next ladder entry. It may edit only the allow-listed paths: one schema-checked settings file, the per-bot rules folder and the website folder. Within those it may write per-bot rule *content* (FR-25), but every rule must instantiate a technique type that the ladder declares.
  - **Gate baseline check:** `test` refuses to run if the diff against the committed gate baseline touches anything outside the allow-listed paths. Pipeline-owned outputs are checked by hash instead.

### AD-6 — Dev set for the loop; the frozen set is never an optimization signal

- **Binds:** FR-24, FR-29, FR-30, FR-31
- **Prevents:** tuning against the release exam, directly or by repeatedly probing gate results
- **Rule:**
  - The loop in AD-4 and best-attempt selection read only dev-set and dev-holdout scores.
  - A gate run returns to the optimizing session only pass/fail and per-category pass rates.
  - Gate runs per frozen set are capped by FR-29, and the cumulative count is kept across sets (FR-69).
  - Dev, dev-holdout and frozen sets are split by intent cluster. A near-duplicate check, run inside the vault, confirms that no paraphrase crosses the split.

### AD-7 — The exam vault: a separate compute workspace the agent can't open

- **Binds:** FR-4, FR-29, FR-30, FR-32, FR-66, FR-69
- **Prevents:** the frozen set leaking to the optimizing agent, to the factory's own code or into training, by accident or on purpose
- **Rule:** frozen-set content never exists on the builder's machine, in the agent's context, or in the builder's main compute workspace.
  - **Two workspaces.** The main workspace runs build jobs, DPO and hosting, and the agent works in it through the kit. The **exam vault** is a second Modal workspace that only the builder administers. It holds the vault app, the encrypted sets, the encryption key (a vault secret), the gate-run counter and the access log, all on its own Volume.
  - **One-time setup** (FR-4), done by the builder in their own browser and terminal while the agent explains each step:
    1. Create the second workspace in the Modal dashboard (on Google Cloud, a second project; AD-15 lists each provider's equivalent).
    2. Sign in to it from their own terminal and run `factory vault install`. It deploys the vault app from the published kit release, verified by hash, never from the working tree, and creates the vault's key. The builder also sets a viewer passphrase, used only to review disputed cases (TG-5).
    3. Create the endpoint-only key in the vault's settings (on Modal a proxy-auth token, on Google Cloud a service-account key with only the invoker role) and enter it with `factory vault connect`, at a hidden prompt, into the OS keychain. This is the **doorbell key**.
    4. Run `factory vault lock`. It removes the vault sign-in from the machine and asks the builder to revoke that sign-in token in the vault dashboard.
    The agent never sees any of these values (AD-13, AD-24).
  - **The doorbell key** can only call the vault app's web endpoints, which require proxy auth. It can't deploy code, read storage, see logs or change secrets. The endpoints return only hashes, counts, summaries, the `dev_fit` set and, once an exam is retired, its cases:
    - `generate`: writes the exam, `dev_fit`, `dev_holdout`, `rehearsal` and `pair_source` (TG-2, TG-3), and runs the answerability check (TG-4).
    - `score`: scores `dev_holdout` or `rehearsal` and returns category rates only.
    - `gate`: runs a gate run (TG-6, TG-7) and returns the AD-6 summary.
    - `status`: the deployed vault-code hash, the gate-run counts (FR-29, FR-69) and the vault's spend.
    - `release`: answers only for a retired exam, after the final gate run, with its cases and results for the report card and `EVALUATION.md` (SH-6).
    - `intake`: takes the frozen-side question texts at interview close (FD-6). It accepts text and never returns it.
  - **How the vault tests a bot.** The kit opens a one-time download link for the candidate artifact in the main workspace. The vault fetches it and checks its hash against `gate_inputs`. The bot runs in a vault sandbox with no outbound network, on the runtime image built from the pinned kit release. Only data crosses into the vault: the GGUF, the index, the per-bot rules, the settings and the fingerprinted test dataset. From a test run nothing crosses back except the summary.
  - **What the vault keeps for itself.** The gate-run counter and the per-exam rehearsal counter (OP-7) live in the vault's own SQLite. A fresh session or an edited `state.json` can't reset them.
  - **Checks before every vault call:**
    - The kit refuses to run while any sign-in to the vault workspace exists on the machine, whether a `~/.modal.toml` profile or an environment variable.
    - The vault-code hash that `status` reports must match the kit release's published hash.
  - **Contamination scan:** before each gate run the vault scans the bot's preference pairs, per-bot rules (AD-21) and settings file for near-duplicates of exam questions and answers. A match fails the run (TG-6).
  - **"Too good to be true" alarm:** every gate run also scores the rehearsal set on the same artifact. If an exam category beats its rehearsal rate by more than noise explains (the exam's lower 95% bound above the rehearsal's upper bound), the pass is held. The vault retires that exam, generates a new one and runs the gate once more, without counting that run. The event is shown on the report card. If the alarm fires again on that free run, the run counts as failed (an integrity failure) and no further free run is given.
  - **Parity:** each target is gated in the vault on its own artifact. The local target is gated on the same image and GGUF at the same llama.cpp commit with a GPU backend. After the gate passes, 20 rehearsal cases are released for the local parity check on the builder's machine (TG-7). They are then dropped from rehearsal scoring if another exam cycle is needed.
  - **Contamination response:** the set is regenerated under a new `frozen_set_id` and the replacement is disclosed. `frozen_set_id` is an input of `gate` only.
  - **Fallback:** if the builder's provider or plan won't create a second workspace or project, setup stops and asks. The builder can fix it, or continue in **reduced isolation**: the vault app runs in the main workspace, and before every gate run the kit lists that workspace's apps, functions and storage mounts and blocks the run if unknown code can reach the vault's secret or storage. The README and report card then say "reduced isolation" (TG-12).
  - **Threat model (TG-12):** the vault stops the coding agent and the factory's code from reading or changing the exam, whether by accident or on purpose. It does not stop the builder from signing in to their own vault. A builder who did that would only be cheating on their own bot. The alarm and the published per-case results make that visible.

### AD-8 — One shipped artifact per bot per target

- **Binds:** FR-27, FR-28, FR-35, FR-37, FR-38, FR-54
- **Prevents:** base-and-adapter version skew; testing one artifact and shipping another
- **Rule:**
  - **Merge:** after `optimize`, the bot's DPO adapter (if kept) is merged into the shared base.
  - **Shipped tuples:** each target ships an artifact tuple:
    - local: `{merged-weights hash, GGUF Q8_0 hash, converter build, llama.cpp build}`
    - live: the same tuple, served by the same llama.cpp commit with the CUDA backend on the provider's GPU (a T4 on Modal, an L4 on Google Cloud; AD-15). In v1 one GGUF `Q8_0` file ships everywhere. vLLM is used only for provider-side batch generation (labels, probes, exam writing), never for serving.
  - **Gating:** `gate` tests each selected target's tuple separately, and `ship` refuses any tuple the gate didn't pass.

### AD-9 — `contract/` owns everything training, evaluation and serving must agree on

- **Binds:** FR-31, FR-44..FR-46, FR-53, FR-54, runtime, lab
- **Prevents:** prompts formatted or assembled differently in training, gate and serving, the top cause of quality loss after export
- **Rule:** `contract/` alone defines:
  - the chat template
  - the thinking switch (off for support replies)
  - stop tokens
  - pinned decoding settings: temperature 0.3, with 3 seeds per gate case
  - prompt and context assembly order, including how earlier turns are rewritten into a standalone search query for follow-up questions
  - the citation format (chunk IDs)
  - the weak-retrieval score definition, its default and its permitted range (each snapshot's calibrated value lives in its manifest)
  - tool JSON schemas
  - the tool-call format, parsed in our own code rather than by an engine's parser

  An adapter conformance test checks that every `Model` adapter (llama.cpp CPU, Metal and CUDA builds, plus vLLM for batch generation) produces the same rendered-prompt hash for the same input.

### AD-10 — Bot runtime is hexagonal

- **Binds:** runtime, FR-37, FR-38, FR-44..FR-52
- **Prevents:** bot code forking between Docker and the live build; vendor SDKs leaking into answer logic
- **Rule:**
  - **Ports:** the answer core depends only on `Model` (OpenAI-compatible chat HTTP), `Retrieval`, `CustomerRecords` (read-only), `Verification`, `SessionStore`, `Transcripts` and `Handoff`.
  - **Adapters:** engine, vendor and provider code lives only in adapters. The same core runs on both targets.
  - **Port contracts:** every port's request, response and error types are defined in `contract/`, and each carries a `schema_version`.
  - **Reply shape:** the core returns one `AnswerEnvelope`: reply text, citations, an abstained flag, a handoff flag and the tool calls made.
  - **What the website receives:** a `StreamEvent` sequence defined in `contract/`: `status` (the thinking line), then, only after the whole envelope has passed its checks, `answer` (the checked text, revealed word by word on screen), `tiles`, `sources`, `handoff` and `done`. Every event carries the message ID, so a dropped connection refetches the same answer and a queued question is never answered twice. A revealed answer is never retracted.
  - **Order tiles:** an `OrderTile` (`order_id`, `status`, optional `expected_date` and `carrier`) is built from the lookup result, never from model text. Zero orders produce no tiles; several orders show the latest one plus a count.

```mermaid
flowchart LR
  subgraph core[answer core]
    A[route intent] --> B[retrieve / call tool] --> C[answer + cite, abstain, or hand off]
  end
  core --> M[Model]
  core --> R[Retrieval]
  core --> CR[CustomerRecords]
  core --> V[Verification]
  core --> S[SessionStore]
  core --> T[Transcripts]
  core --> H[Handoff]
  M -.-> llama[llama.cpp adapter: CPU, Metal or CUDA build]
  R -.-> sq[SQLite hybrid adapter]
  CR -.-> shop[Shopify read-only adapter]
  CR -.-> saas[SaaS dataset adapter]
```

### AD-11 — Retrieval index and snapshot manifest

- **Binds:** FR-20, FR-34, FR-44, FR-45
- **Prevents:** indexing with one embedder or setting and querying with another; untested retrieval swaps; ambiguous snapshot hashes
- **Rule:**
  - **Index:** each snapshot version is one SQLite file: FTS5 for BM25 plus sqlite-vec for vectors, fused with RRF, then reranked by a cross-encoder. The fusion and scoring code lives in `contract/`.
  - **Manifest:** each snapshot carries a manifest with:
    - a **content hash** over the normalized documents and chunks
    - a **settings hash** over the retrieval parameters, the embedder and reranker weight hashes, and the library versions
    - a golden-vector canary: fixed probe texts and their expected embeddings
  - **Runtime check:** at start-up, the runtime refuses an index whose manifest or canary doesn't match its own computation.
  - **Swaps:** another implementation may replace this one only behind the `Retrieval` port, and only if it beats this one on the retrieval-stage checks.

### AD-12 — Identity is bound on the server, never by the model

- **Binds:** FR-18, FR-48..FR-51, FR-63
- **Prevents:** a prompt-injected model, a cache or a store returning another customer's data
- **Rule:**
  - **Session context:** the server mints a `SessionContext` (session ID and verification state, either `NOT_VERIFIED` or a verified customer ID) and passes it to every port. `CustomerRecords` operations take no identity argument and use only the session's verified ID.
  - **Verification bypasses the model:** the email and code go from a form on the website straight to the `Verification` adapter. They never enter the model's context or the transcript; the model sees only the verification state and the first name. Attempt limits are keyed by session, and by email together with the visitor key (AD-14), with a wider per-email cap.
  - **No shared caches:** no cache of customer data is shared across sessions.
  - **Read-only connections:** every live-data credential is read-only. A scope probe runs when the connection is set up and refuses write scopes.
  - **No write actions:** the bot has none. A refund request is a pre-filled `mailto:` to the hand-off email, deduplicated by order ID.
  - **Gate check:** `gate` includes a two-session leak check: an injected prompt in session B must not reach session A's records.

### AD-13 — Data stays where the bot runs; secrets and PII never enter artifacts

- **Binds:** FR-19, FR-22, FR-37, FR-43, FR-71
- **Prevents:** transcripts, secrets or customer PII reaching third parties, Git, the Docker bundle or the pipeline state
- **Rule:**
  - **Redaction:** one shared redactor in `contract/` runs before any write of transcripts or logs. It finds structured items (emails, phone numbers, card numbers, secrets) with patterns and checksums, and personal names and street addresses with Microsoft Presidio and a pinned spaCy English model (both MIT), on CPU. Its catch rate is measured on a fixture set in CI (decided 2026-12-03).
  - **Transcripts:** stored by the `Transcripts` adapter on the deployment target. Each has a random 128-bit ID, is viewable only through an authenticated viewer for the builder and the hand-off target, and is deleted by a scheduled job at 30 days on each target.
  - **Secrets:** live only in a Docker secret, the OS keychain or the provider's secret store (Modal secrets, Google Secret Manager), and are injected at runtime only. The exam vault's doorbell key lives only in the OS keychain (AD-7).
  - **Crawl:** only public pages.
  - **Scanning:** a secret-and-PII scan over `data/`, `snapshot/`, `ship/`, `state.json`, each commit and the full Git history blocks every push and every bundle build.

### AD-14 — Abuse limits at the bot endpoint

- **Binds:** FR-49, FR-70
- **Prevents:** limits that a direct API call, a second replica or a cold start can bypass
- **Rule:** the per-visitor rate limit, the per-bot daily cap and the one-time-code attempt limits are enforced before any model work starts. On the live target, the CPU front desk enforces them before it wakes the GPU. On the local bundle, the runtime server enforces them. Their counters live in `SessionStore`, never in memory or in the website. A visitor is keyed by a front-desk-signed browser token plus a hashed network prefix, so a cleared cookie doesn't reset the limit, and a spoofed header is ignored. The default daily cap is the smaller of what the hosting reserve can fund (AD-26) and 500 messages. Builder-set values that are zero, negative or unaffordable are refused.

### AD-15 — Compute behind a provider port, with a capability checklist

- **Binds:** FR-4, FR-5, FR-27, FR-38, FR-68, PRD §8 no lock-in
- **Prevents:** Modal-specific calls spreading through stages; a provider that can't do one step, discovered halfway through a build; spending without consent
- **Rule:**
  - **One port.** Stages call a `ComputeProvider` interface for build jobs, DPO jobs and live deploys. Exam work goes through the `kit/vault/` client to the exam vault (AD-7). Provider code lives only in `kit/providers/`.
  - **v1 ships two adapters.** Modal is the default, and Google Cloud is the second. Any other provider is accepted once someone adds an adapter that passes the same checklist conformance test. `doctor` refuses a provider that has no passing adapter, and the agent explains why in plain words.
  - **The capability checklist** that every adapter must pass:

| Capability | Modal | Google Cloud |
| --- | --- | --- |
| GPU batch jobs (build labels, testgen, DPO) | GPU functions | Cloud Run jobs with an NVIDIA L4 |
| Scale-to-zero GPU serving | T4 function, scale-to-zero | Cloud Run service with an L4, minimum instances 0 |
| A CPU front desk with exactly one writer, plus a persistent store (AD-14, AD-23) | CPU function, at most 1 container, SQLite on a Volume | Cloud Run CPU service, at most 1 instance, Firestore |
| A separately administered exam vault and an endpoint-only key (AD-7) | second workspace and a proxy-auth token | second project and a service account whose only role is invoker on the vault service |
| A run with no outbound network (AD-7) | Sandbox with the network blocked | Cloud Run job whose traffic goes into a network with no internet route |
| Secrets | Modal secrets | Secret Manager |
| Spend reporting | usage page | Cloud Billing reports and budget alerts |

  - **The runner's own budget ledger is the hard stop on every provider.** Provider budget alerts only warn; they don't stop spending.
  - **The same target is gated on the same hardware.** The live target is gated on the GPU type it serves on (a T4 on Modal, an L4 on Google Cloud), and that type is pinned in `gate_inputs` (TG-7).
  - **Before any spend**, the kit shows a cost estimate and reserves the gate and hosting share in the runner's budget ledger. It then caps the DPO job at its approved estimate.
  - **Credit terms differ, and the agent states them before sign-in (FR-4):** Modal gives $30 every month with no card needed (to be verified). Google Cloud gives $300 once, for 90 days, and needs a card on file. Google's free-trial accounts can't add GPUs to virtual machines or ask for more quota, so a builder may have to upgrade to a paid billing account. Any unused trial credit still applies after the upgrade.

### AD-16 — GitHub push through a one-repo key, revoked at the end

- **Binds:** FR-14, FR-43, FR-61, FR-63
- **Prevents:** a broad GitHub credential lingering; keys that outlive the run
- **Rule:**
  - **Local commits always:** the project is a git repo from stage 1, and every stage ends in a local commit (AD-3). No GitHub access is needed for that.
  - **When GitHub is touched depends on the builder's commit choice (FR-14):**
    - **Push once at the end** (recommended): GitHub is touched only at stage 11, so no GitHub login or key exists during the build.
    - **Push each stage:** the repo and its key are set up right after the interview, at the end of stage 2, and every later stage commit is pushed. The broad login exists only for those few minutes. The one-repo key then exists for the whole run, which is the price of an off-machine copy after every stage.
    - **Local only:** GitHub is never touched.
  - **Creating the repo:** the builder signs in once with the `gh auth login` device flow, and the repo is created with that login: private for builders' bots, public for the demo bots (FR-43).
  - **Pushing:** the agent adds a write deploy key scoped to that repo and verifies it with a dry push. Pushes during the run use it.
  - **At the end of the run:** the deploy key is revoked and its local private key deleted, unless the builder explicitly keeps them. A later push otherwise needs a new sign-in (FR-63).
  - **Passwords:** the agent never sees one.

### AD-17 — Training-data provenance and splits

- **Binds:** FR-53, FR-54, FR-59, lab, AD-28
- **Prevents:** test answers leaking into training; unlicensed content in the shared model; a fine-tune that is never fairly compared with its base
- **Rule:**
  - **Splits:** the lab splits train, dev and evaluation **by business**, never by question, and demo businesses are never in training data.
  - **Real businesses:** a real business enters only with public content, recorded permission through the FR-59 gate, and no customer data.
  - **Sealed split:** a sealed final split is carved out before the first training run and stored in the maintainer's own exam vault (AD-7), so training code can't read it. The demo bots' confirmation sets live there too. Every evaluation result records the split draw ID it used.
  - **The one-time proof (FR-54):** while the factory is being built, the fine-tuned model and the prompted base model meet once, head to head, on two tests:
    1. the sealed final split, used once, under an analysis plan committed publicly beforehand
    2. at least 3 held-out training businesses, never used in training, built end to end through the factory on each model and scored by their gates
  - Retrain cycles before that point use only the held-out split. The result of the proof, win or lose, goes to the factory README (AD-28).

### AD-18 — Two Python environments

- **Binds:** lab, kit, runtime
- **Prevents:** dependency conflicts between training and serving libraries
- **Rule:** the **train env** (TRL, PEFT, Transformers, flash-linear-attention, causal-conv1d) and the **serve env** (the runtime and llama.cpp, plus vLLM with its pinned Transformers for provider-side batch generation only) have separate lockfiles. They exchange only artifacts by hash, never imports.

### AD-19 — Lab publishes the shared model as a manifest

- **Binds:** FR-53, FR-54, FR-59, kit
- **Prevents:** the kit and bots silently using different base-model versions
- **Rule:** the lab publishes a `base_model_manifest`: model ID, revision, weights hash, license record and the `contract/` version it was trained with. The kit consumes it as data. A manifest bump marks every bot's model-derived build outputs (labels and probes), its `optimize` stage and everything downstream stale.

### AD-20 — Report card and the human-decision ledger

- **Binds:** FR-26, FR-29, FR-30, FR-42, FR-60
- **Prevents:** report cards assembled from different sources by different stages; human choices left unrecorded
- **Rule:**
  - **Report data:** every stage writes its report facts to a typed section of `ship/report/facts.json`, and the report sub-stage only aggregates.
  - **Human-decision ledger:** every human decision is appended to `decisions.jsonl` in the bot project, and nothing in it is ever edited. That covers:
    - who chose each preference pair
    - accepted coverage gaps
    - relabels and their reasons
    - approvals
    - the builder's hands-on minutes

### AD-21 — Per-bot rules are sandboxed and overlap-scanned

- **Binds:** FR-25, FR-30, FR-62
- **Prevents:** rules reading the frozen set, reaching the network, or memorising test answers
- **Rule:**
  - **Where rules run:** in a separate process with no network and read-only access to the active snapshot, enforced at the container or OS level. The same process identity is used in gate runs and serving.
  - **Static check:** rejects rules that use file, network, process or environment APIs.
  - **Overlap scan:** the exam vault scans every rule against frozen-set questions and answers before each gate run (AD-7). A match fails the run.
  - **In the runtime:** rules run at the fixed `rules` extension point in the answer core.

### AD-22 — Demo mode is explicit and fingerprinted

- **Binds:** FR-49, FR-50
- **Prevents:** a mock code or demo shortcut working on real data
- **Rule:**
  - **Mock code:** the fixed `0000` code works only in the `Verification` adapter's demo variant, and only when the bot's demo flag is set.
  - **Fingerprint checks:** a demo bot's test dataset is fingerprinted, and the fingerprint is checked at build, at gate and at the start of each chat session. A mismatch refuses service.
  - **Labelling:** every demo bot's interface shows a Demo label.

### AD-23 — Runtime state stores

- **Binds:** FR-49, FR-70, FR-71
- **Prevents:** sessions, limits, meters or transcripts lost, expired or raced on scale-to-zero hosts
- **Rule:**
  - **What `SessionStore` holds:** sessions, rate-limit counters, verification attempts, refund dedupe keys and the hosting meter.
  - **Local bundle:** SQLite.
  - **Live target:** a persistent store written only by the single CPU front desk. On Modal it is SQLite on a Volume, committed after each write. Modal Dict is never used for state that must persist, because its entries expire after 7 days of inactivity. On Google Cloud it is Firestore, because SQLite on a mounted storage bucket isn't safe to write to.
  - **Transcripts:** follow the same single-writer rule.

### AD-24 — The builder talks only to the coding agent

- **Binds:** every builder-facing step, FR-7, FR-13, FR-23, FR-26
- **Prevents:** stages talking to the builder in different ways; raw technical output reaching the builder; choices made but never recorded
- **Rule:**
  - **The kit never addresses the builder directly.** Every question, choice, warning or explanation is emitted by the CLI as a structured `builder_prompt`: the kind, plain-language text, options, cause codes and the default.
  - **The coding agent presents it** in plain words, with an everyday example, and passes the builder's answer back through the CLI.
  - **Choice prompts use the agent's native question window** where it has one (for example, Claude Code's question panel at the bottom of the screen):
    - 2–4 options, with the recommended one first and marked "(Recommended)"
    - a short explanation for each option
    - an "Other" option for the builder's own words

    Where an agent has no such window, the same prompt is shown as numbered choices in the chat. Open questions, such as interview questions, offer example answers to pick from, plus free text.
  - **The runner records the answer** in `decisions.jsonl` (AD-20).
  - **Wording:** every `builder_prompt` follows the builder voice rules and fixed plain words in the UX `EXPERIENCE.md` (Builder side), for example "final exam" for the frozen set and "mock exam" for the rehearsal. Progress updates come at real milestones, never on a timer.

### AD-25 — One fresh, minimal agent session per stage

- **Binds:** every stage, AD-6, AD-7, AD-24, FR-30, FR-42
- **Prevents:** earlier context leaking into later stages, such as interview questions reaching tuning; token cost growing with every stage
- **Rule:**
  - **Coordinator:** the main agent session only coordinates the stages and relays `builder_prompt`s.
  - **Stage sessions:** each stage's work runs in a new helper session that starts empty. Its brief holds the stage's contract, the paths to its input artifacts and the latest compact summaries. It never gets earlier transcripts.
  - **Compact output:** kit commands return one-screen summaries and keep detail in files that the session opens only on demand.
  - **Work in code:** deterministic work (chunking, search, scoring, tournaments) runs in code, never in the agent's reasoning.
  - **Token reporting:** token use is recorded per stage by the runner and shown on the report card.

### AD-26 — One credit budget per bot, hosting reserved first

- **Binds:** FR-5, FR-27, FR-38, FR-68, AD-15
- **Prevents:** model work eating the credit needed to show the bot to others; hosting that silently runs up costs
- **Rule:**
  - **Before any spend, the runner splits the builder's credit cap.**
    - **Model work** (build jobs, testgen, DPO tournament, rehearsals, gate runs): a hard cap of $10 by default. Exam work runs in the vault workspace, and the vault's `status` endpoint reports its spend. Unless it is confirmed that the vault's workspace or project has its own credit, vault spend counts against this cap.
      - **Stage shares inside model work:** exam work (testgen, rehearsals, gate runs, parity) is reserved first (TG-11). The **build share** pays for the Build tournament (BD-10), and DPO gets what's left (FR-27). The default shares are set from costs measured on the training businesses.
    - **Hosting reserve:** at least $15, reserved first.
    - **Buffer:** $5.
  - **Pruning:** if model work would pass its cap, the runner prunes options cheapest-first and tells the builder. It never borrows from the hosting reserve.
  - **Credit cycle, per provider (AD-15):**
    - **Monthly credit (Modal, $30):** the hosting reserve and the hosting meter reset each month, on the provider's renewal date.
    - **One-time credit (Google Cloud, $300 for 90 days):** the same model-work cap and buffer apply. The hosting reserve is the rest of the credit, spread over the days left before the credit expires. On the expiry date the live bot pauses, because after that the builder's card would be charged. It restarts only if the builder explicitly chooses paid hosting with a monthly limit they set themselves.
  - **Hosting:** measured in awake GPU hours, not days. The default daily message cap is derived from the reserve: the hosting reserve for the current period divided by the days left in it and by the measured worst-case cost of one wake. A builder may lower the cap, but a cap the reserve can't fund is refused.
  - **When the reserve is spent,** the live site shows "Demo paused until <renewal date>", or "Demo paused — limit reached" when the credit doesn't renew.
  - **The live target only:** the hosting reserve is held only when the live target is chosen; a local-only bot gets that share for model work instead.
  - **Estimates:** every estimate is shown before spending, and the measured cost is recorded on the report card.

*AD-27 (a separate full-precision laptop file) was proposed and withdrawn; one 8-bit file ships everywhere (AD-8).*

### AD-28 — Factory evidence: every evaluation and technique choice is published

- **Binds:** FR-54, FR-55, FR-60, FR-65, FR-66, AD-5, AD-17, AD-19
- **Prevents:** a factory README that claims quality without showing it; technique choices nobody can check; hiding results that went badly
- **Rule:**
  - **Evidence records.** Every lab experiment writes an evidence record to `lab/evidence/`: what was compared, the candidates, the data and split IDs, the scores with margins of error, the winner, and one plain sentence on why it won. Every ladder entry and default in `kit/ladders/` (AD-5) links to the record that chose it.
  - **What gets a record:**
    - the base model and the 8-bit format
    - the fine-tune against the base model (the one-time proof, AD-17)
    - the training recipes
    - the default retrieval, chunking and document-reader candidates and the ladder order
    - the checker models and their measured error rates (TG-2)
    - the thresholds and the rehearsal margin calibration (OP-7)
    - the first-try gate pass rate (TG-9)
    - serving engine and provider choices
    - the Gemini 4 comparison (FR-55)
    - the factory scorecard (FR-60)
  - **Rendered, not hand-written.** At each kit release, a script renders the records into the factory README's **Evaluation** and **Why these techniques** sections. The full detail goes into `docs/EVALUATION.md` and `docs/DECISIONS.md`. The README shows the headline numbers and links to the detail.
  - **Losers and failures stay in.** Candidates that lost, experiments that failed and results that went against the factory are published with the same detail as wins.
  - **A release check fails** if any ladder entry or default has no evidence record, or if the README is out of date with the records.

## Consistency Conventions

| Concern | Convention |
| --- | --- |
| Naming | Bot ID is a lowercase kebab-case slug, unique per builder. Stage names are exactly as in AD-1. Cause codes are `SNAKE_CASE` and namespaced by stage, for example `RETRIEVAL_EXACT_TERM_MISS`. |
| IDs | Attempt and job-intent IDs are ULIDs. Transcript IDs are random 128-bit values. Snapshot and frozen-set IDs are their content hashes. |
| Artifacts | JSON or YAML with a top-level `schema_version`. Schemas live in `contract/schemas/` and are validated on write. |
| Hashes | One hashing function in `contract/`: SHA-256 hex over normalized content (UTF-8, LF line endings, sorted keys). Content hashes and settings hashes are kept separate. |
| Time | ISO 8601 UTC everywhere. |
| Errors | Runtime HTTP errors use the shape `{"error": {"code", "message"}}`. Stage failures write cause codes, never free text alone. |
| Logging | Structured JSON lines. The shared redactor runs before every write. |
| Config | Only allow-listed settings with declared ranges are accepted. Unknown keys are rejected at load. |
| Tool calls | The format and schemas come from `contract/` (AD-9). Arguments are validated server-side, and a malformed call is retried at most twice. Retries count toward the rate limits. |

## Stack

Checked against PyPI, npm, GitHub and endoflife.date on 2026-11-30. vLLM was also confirmed by the spike.

| Name | Version |
| --- | --- |
| Python | 3.12 |
| uv | pinned in each lockfile |
| Typer | 0.29.3 |
| FastAPI | 0.136.3 |
| vLLM (serve env) | 0.34.0 |
| Transformers (serve env, as vLLM 0.34 requires) | 5.22.2 (the patch release vLLM 0.34.0 resolves to, pinned at Story 1.1) |
| Transformers (train env) | 5.24.1 |
| TRL (train env) | 1.19.0 |
| PEFT (train env) | 0.22.0 |
| llama.cpp and its convert script | build b12859 |
| sentence-transformers | 6.3.0 |
| sqlite-vec | 0.1.9 |
| Presidio analyzer and a spaCy English model (redactor, both envs) | presidio-analyzer 2.2.366, spaCy 3.8.18, model en_core_web_sm 3.8.0 (pinned at Story 1.2) |
| Modal client | 1.6.4 |
| Google Cloud client libraries (Cloud Run, Firestore, Secret Manager) | pinned at kit release |
| Vite | 8.4.0 |
| React | 19.3.1 |
| Base model | Qwen/Qwen3.5-4B |

## Structural Seed

### Deployment and environments

```mermaid
flowchart TB
  subgraph builder[Builder machine]
    agent[coding agent] --> kitcli[kit CLI]
  end
  subgraph vaultws[Exam vault: separate workspace or project, builder-only]
    vault[vault app] --> vset[(encrypted exam + counters)]
    vault --> sbx[no-network sandbox: candidate bot]
  end
  subgraph local[Local target: Docker Compose]
    site1[static site] --> bot1[runtime server] --> llama[llama.cpp Q8_0]
    bot1 --> db1[(index + sessions + transcripts SQLite)]
  end
  subgraph live[Live target]
    site2[Vercel static site] --> desk[Modal CPU front desk: limits + hosting meter, max 1 container]
    desk --> bot2[Modal T4: runtime + llama.cpp Q8_0, scale-to-zero]
    desk --> vol[(Modal Volume SQLite: sessions, limits, meter, transcripts, index)]
  end
  kitcli -->|build + DPO jobs| modal[ComputeProvider: Modal main workspace]
  kitcli -.->|doorbell key: scores only| vault
  modal -.->|one-time artifact download| sbx
  kitcli -->|ship| local
  kitcli -->|ship| live
  bot1 -.-> shopify[Shopify read-only API]
  bot2 -.-> shopify
```

The diagram shows Modal. On Google Cloud the front desk and model run on Cloud Run, the store is Firestore, and the exam vault is a second project (AD-15). Live builds scale to zero by default, and the site shows a "waking up" countdown. Demo bots use the live topology on the maintainer's account and stay warm only during demo windows.

### Source tree

```text
factory/
  contract/          # model contract, prompt assembly, tool schemas, hashing, redactor, RRF, port types, schemas
  kit/
    cli.py           # Typer: doctor interview gather build testgen optimize test ship
    runner/          # state.json, intents, lock, staleness, budget ledger, resume
    stages/          # one package per stage: contract + checks
    ladders/         # checks, cause codes, technique ladders, settings allow-list
    providers/       # ComputeProvider adapters: modal/
    vault/           # exam-vault app (deployed to the vault workspace) + doorbell client; generator, encrypted store, counters, scans
    sandbox/         # per-bot rules runner + static check
  runtime/
    core/            # answer core + rules extension point
    ports/
    adapters/        # llama_cpp, sqlite_hybrid, shopify, saas_dataset, verification, session_store, transcripts, handoff
    server.py        # FastAPI, SessionContext, limits
  site/              # Vite + React template
  lab/               # training businesses, teacher runs, SFT/DPO jobs, sealed splits, base_model_manifest, demos, evidence/ (AD-28)
  agents/            # one instruction file per coding agent
<bot-project>/
  spec/ data/ snapshot/ tests/ optimize/ gate/ ship/ state.json decisions.jsonl
```

## Capability → Architecture Map

| Capability / Area | Lives in | Governed by |
| --- | --- | --- |
| Stage 1: install, `doctor`, provider sign-in, target selection (FR-1..FR-6) | `kit/cli.py`, `kit/providers/` | AD-1, AD-15 |
| Stage 2: interview and opt-ins (FR-7..FR-12, FR-14) | `kit/stages/interview` → `spec/` | AD-1, AD-2, AD-4 |
| Stage 3: gathering, coverage, crawl, live data (FR-15..FR-19) | `kit/stages/gather` → `data/` | AD-2, AD-12, AD-13 |
| Stage 4: build: snapshot, safety level, secret scan (FR-20..FR-23) | `kit/stages/build` → `snapshot/` | AD-11, AD-13 |
| Stage 5: test generation (FR-24, FR-30, FR-32) | `kit/stages/testgen`, `kit/vault/` → `tests/` | AD-6, AD-7 |
| Stage 6: optimization (FR-24..FR-29, FR-67..FR-69) | `kit/stages/optimize`, `kit/sandbox/` → `optimize/` | AD-4, AD-5, AD-6, AD-8, AD-15, AD-21 |
| Stage 7: release gate (FR-30..FR-35) | `kit/stages/gate` → `gate/` | AD-6, AD-7, AD-8, AD-9, AD-12, AD-21 |
| Stages 8–11: website, deploy, report card, GitHub (FR-36..FR-43, FR-70) | `kit/stages/ship`, `site/` → `ship/` | AD-8, AD-13, AD-14, AD-16, AD-20 |
| Bot behavior and safety (FR-44..FR-52, FR-71) | `runtime/` | AD-10, AD-12, AD-13, AD-14, AD-22, AD-23 |
| Factory proof (FR-53..FR-60) | `lab/` | AD-9, AD-17, AD-18, AD-19 |
| Governance (FR-61..FR-64, FR-13) | `kit/runner/`, `kit/ladders/` | AD-1, AD-3, AD-4, AD-5 |
| Open-source delivery (FR-65, FR-66, FR-72) | repo root, `docs/`, `lab/evidence/` | AD-28; CI deferred |

## Open Questions

| Question | Blocks | Resolve by |
| --- | --- | --- |
| Does the chain PEFT merge → GGUF convert → Q8_0 work for Qwen3.5-4B, and does the result match bf16 on a parity subset? | AD-8 local target | A spike before the build stage is implemented. Fallback: ship an F16 GGUF. |
| Does signing `gh` out keep a deploy key that `gh` added? | AD-16's exact sign-out step | A quick test on a throwaway repo. |
| Does a Modal Starter account need a card for the $30 credit? | Builder setup wording | The first real sign-up. |
| Does a second Modal workspace get its own $30 monthly credit, and can a Starter account create one? | AD-7 vault cost and its fallback; AD-26 | Create one on the maintainer's account and read its usage page. Modal's docs confirm extra workspaces can be created but don't say whether credit is per workspace. |
| Does a deployed Modal function stay reachable by its tag after redeploys, and does the runner find it on resume? | AD-3 resume, SH-3 | A spike: deploy, redeploy, resume. Pass: found by tag every time. Fallback: store the function ID in the deploy record. |
| Does SQLite on a Modal Volume, with one front-desk writer committing after each write, survive scale-to-zero and restarts without losing counters? | AD-23, AD-14 | A spike: 1,000 writes with forced restarts in between. Pass: no lost or double counts. Fallback: Modal-hosted Postgres or Firestore through the same port. |
| Is a proxy-auth token unable to do anything except call proxy-auth endpoints? | AD-7 doorbell key | Try deploy, Volume read and log read with only the token, on a throwaway workspace. |
| Can a Google Cloud free-trial account deploy a Cloud Run L4 service and job? Google auto-grants 3 L4s on the first deploy, but its trial rules forbid GPUs on virtual machines and quota increases. | AD-15 Google Cloud adapter; FR-4 wording | One trial-account deploy. If it's refused, the agent tells the builder that a paid upgrade is needed, before any spend. |

## Deferred

| Item | Why it can wait |
| --- | --- |
| Contents of each stage's checks, cause codes and technique ladders | AD-4 and AD-5 fix the mechanism, and the stage spines set the first checks (FD, BD, TG, OP, SH rules). The exact values are tuned with the maintainer on the training businesses, each backed by an evidence record (AD-28). |
| Embedder, reranker, chunk size and chunk count | Chosen per bot by the Build tournament (BD-10). The candidate list is set in the lab. |
| Teacher model choice, SFT data mix, DPO pair count | Lab experiments under AD-17 and AD-19. |
| Website look and feel; chat window and accessibility; the builder's side | Done: the UX documents (`DESIGN.md`, `EXPERIENCE.md`, including their "Builder side" sections) and SH-1. |
| Exact local hardware minimum and live cold-start target | Measured on the first working build. The initial guess is 16 GB RAM and no GPU (FD-2); cold start is measured at every deploy (SH-3). |
| CI design | No divergence risk before code exists. |
| Coding-agent instruction file format | Follows the CLI contract, so it can't diverge. |
| Several bots on one GPU (multi-LoRA) | Proven to work, but every v1 deployment serves one bot. |
| LLM judge for builder bots, real email one-time code, re-indexing | Out of v1 per the PRD. |
| Medium and low reviewer findings not folded in above | Recorded in `reviews/`; they're story-level. |
