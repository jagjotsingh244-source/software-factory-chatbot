# Addendum: SLM Support-Bot Factory PRD

Technical detail for the architecture step that sits outside the PRD body. The PRD (`prd.md`) states what each part must achieve; this addendum records how-to decisions already made and the items architecture still has to settle. Where the two differ, the PRD wins. The decision history is in `.memlog.md`.

## Open items for architecture

Owned by this addendum (details in the sections below):

- GitHub push: browser OAuth or `gh auth login` device flow? (PRD Open Question 6)
- CLI: does the optimization stage get its own verb, or run as a sub-step of `test`?
- Training data: do the teacher's runs include the optimization and coverage-gap stages?
- Retrieval: every design choice listed under Retrieval.
- Licenses and terms: every item listed under Licenses and terms to verify.
- Every mechanism listed under Notes for architecture.

Also deferred to architecture, tracked in the PRD: transcript storage, local hardware minimums, live-build cold-start targets, and SaaS connector shape (Open Questions 1, 2, 3, and 5); and the assumptions in PRD §11, including that no Hugging Face account is needed, that Modal credits need no card, and that a per-bot DPO run is cheap (Open Question 7).

## GitHub push mechanism

- The agent opens a browser in its own window, and the builder signs in to GitHub there. This is the builder's only manual step for the push. The agent never handles credentials.
- The builder opts in once, during the interview (FR-14). After that, the agent creates the repo, commits, and pushes without asking again, except before a history rewrite or force-push (FR-43).
- Each chatbot gets a new repo, created private by default. The agent never pushes into an existing repo. It uses repo-creation permission once, then its access is narrowed to the new repo (FR-43).
- The whole bot project is pushed except secrets, `.env*` files, and customer data. Before every push, a scan of the commit and the full git history stops the push if it finds anything sensitive. The builder is told what was kept out (FR-22, FR-43).
- **Open:** is the auth method browser OAuth or the `gh auth login` device flow?

## Customer-data access

- Every live-data connection uses read-only permissions (FR-18).
- Data model: a lookup groups every order or record under its customer ID, so the verified customer's ID retrieves only their own records. Shopify's API already links orders to customers. A SaaS customer-data bot uses the same structure: a read-only test dataset keyed by customer ID, provided by the builder, which the agent seeds and fingerprints (FR-50). The exact connector shape is PRD Open Question 5.
- Verification is by email one-time code (FR-49). Guest orders are matched by order email, and the verified identity covers only orders that carry that email.

## Retrieval

The PRD states what retrieval must achieve. Architecture decides how:

- chunking strategy
- embedding model
- keyword plus vector (hybrid) search
- reranking
- the score threshold for weak retrieval
- how the index is stored in the Docker bundle and on the compute provider

The forge's pipeline stages already name chunk, retrieval, and guards. The forge also named Enthusiast as a retrieval candidate, adopted only if it passes stage tests, with an in-house implementation as the fallback.

## Training data for the shared model

- A large open Qwen3.5 teacher runs 30–50 fictional businesses, built by hand by the maintainer, through the real pipeline. Each business has a static site and, for commerce, a seeded store.
- The teacher plays the owner in a simulated interview, then plays the bot.
- A separate customer simulator draws normal, edge-case, off-topic, and attack customers from versioned templates in a fixed mix. A minimum number of conversations is kept per behavior (FR-53).
- Rejected alternative: a teacher that imagines whole conversations.
- **Open:** do the teacher's runs include the optimization and coverage-gap stages?

## Model, serving, and kit decisions

Carried from the forge brief (`extract-forged-idea.md` §5):

- **Student model:** one shared fine-tuned Qwen3.5-4B.
- **Teacher:** a large open Qwen3.5 model that generates the synthetic conversations.
- **Serving:** one 8-bit GGUF (`Q8_0`) on llama.cpp, the same file locally and live (PRD FR-35, architecture AD-8). *The forge brief's 4-bit GGUF was superseded on 2026-11-30.*
- **Hosting:** Modal (the recommended compute provider; alternatives such as Google Cloud are supported, FR-4) and Vercel.
- **Local bundle:** Docker Compose.

The forge's "no per-business fine-tuning" no longer holds: each bot may add its own DPO adapter on top of the shared model, run on the builder's compute-provider credits (FR-27, FR-53).

**CLI surface:** `interview`, `gather`, `build`, `test`, `ship`, plus `doctor`, with one instruction file per coding agent. **Open:** does the optimization stage get its own verb, or run as a sub-step of `test`?

## Licenses and terms to verify

- The student model (Qwen3.5-4B) and the teacher, with a fallback named for each (FR-59).
- Any adopted open-source component, such as Enthusiast.
- Modal, Vercel, and Gemini API terms, especially for a published benchmark.

The license is decided: Apache 2.0 for the factory from the first public commit, and for the fine-tuned weights and adapters if the base model's license permits (FR-72).

## Demo hosting

The demo bots' live links run on the maintainer's free tier (PRD §8), with abuse protection on at the FR-70 defaults. Keep the GPU warm only during scheduled demo windows. Outside them, the front end shows the "waking up" countdown.

## Architecture directives from the reviewer gate

- **Quality by construction (user directive):** design the pipeline so a strong bot is the expected outcome. That means stage-level definitions of done, failure routing by cause, and retrieval and guard designs that are robust before optimization. The FR-54 outcome headlines are only the safety net.
- **Frozen-set isolation:** a separate generation step, storage the optimizing agent can't read (for example, encrypted and decrypted only by the test runner), and a file-access log. *Settled 2026-12-03 by architecture AD-7: the exam lives in a separate exam-vault workspace that only the builder administers; the agent holds only a key that returns scores.*
- **Code-based scoring for builders' bots (no LLM judge in v1):** key-fact matching against expected answers, citation-source matching, refusal detection, and tool-call assertions.
- **Cost measurement:** the local build's measured compute on stated hardware, compared with the dated Gemini 4 list price, per 1,000 conversations of a fixed length (FR-55).
- **Full reviews:** `review-rubric.md`, `review-security.md`, `review-ml-eval.md`, and `review-outsider.md`, consolidated in `review-triage.md`. Their medium and low findings are inputs for architecture. The later `review-bmad-review.md` findings are folded into the PRD; see `review-fold-changelog.md`.

## Notes for architecture

Mechanism detail behind the PRD requirements added from `review-bmad-review.md`. The PRD states the outcome; these notes suggest how, and architecture may choose differently as long as the PRD consequence still holds.

- **Frozen-set generator isolation (FR-30):** run the generator as its own agent process with a fresh context, its own working directory, and no shared memory or files with the optimizing session. Its inputs are the bot spec and the snapshot content hash only. The isolation record on the report card can hold the process identity, start and end times, the input hashes, and the output hash. *Superseded by AD-7: the generator runs in the exam vault, and the report card records the isolation level and vault code hash.*
- **Contamination handling (FR-30):** on a frozen-set read in the access log, mark the set invalid in the gate file, regenerate through the isolated generator, and commit the new hash with a disclosure entry. *Superseded by AD-7: contamination is caught by the vault's scan of pairs, rules and settings and by the "too good to be true" alarm.*
- **Per-bot rules sandbox (FR-25, FR-62):** run rules in a separate process with no network and read-only access to the snapshot, enforced at the OS or container level, plus a static check that rejects file, network, process, and environment APIs. The rules process runs with the same identity and environment in gate runs as in serving, so it can't tell them apart, and the frozen set lives where that process can't read it.
- **Seeds and decoding (FR-31):** pin 3 seeds per case in the gate file. For an API model without seed support (Gemini 4), record that, and run 3 calls at the pinned temperature.
- **Per-case timeouts (FR-31):** measure the median latency on a short warm-up subset for each target before the gate run, and derive the timeout from it.
- **Snapshot hashing (FR-20):** hash the normalized source content and chunks for the content hash, and the retrieval settings (chunking, embedding, search, and reranking parameters) separately for the settings hash.
- **Download preflight and retries (FR-2):** check free disk space against the download size plus a margin (for example 20%) before starting; retry with exponential backoff; keep partial files for a resumable download.
- **Pause and resume (FR-13):** persist pipeline state, including every external job ID (DPO job, gate run, deploy, and push), in a state file. On resume, query each provider for the job's status, then reattach or cancel; rerun `doctor` and the hash checks before continuing.
- **Credit budget (FR-68):** estimate DPO from the pair count and a measured per-pair cost; gate runs as (case count × 3 seeds × measured per-case cost) × up to 4 runs; parity runs; and hosting from the default abuse-protection limits. Reserve the gate and hosting share before DPO, and cap the DPO job's spend at its approved estimate where the provider allows a spend or time limit.
- **Live deploy rollback (FR-38):** deploy the compute-provider app first and Vercel second; on a Vercel failure, stop or delete the compute-provider app (or scale it to zero). Then list running resources through the provider's API to confirm nothing billable is left.
- **Local bundle credentials (FR-37):** a first-run prompt in the builder's terminal writes the live-data credential to a Docker secret or the OS keychain, never into the bundle's files. The bundle's start script refuses to start customer-data features if it's missing.
- **Transcript viewer (FR-71):** an authenticated view for the builder and the hand-off target on each deployment target, a redaction pass before storage (emails other than the verified one, names, addresses, and phone numbers), and a scheduled deletion job at 30 days per target, including the local bundle. Storage location is PRD Open Question 1.
- **Hand-off target validation (FR-10):** check email syntax and that the domain has a mail (MX) record; for a link, check that it returns a success or redirect status.
- **Refund request (FR-48):** a `mailto:` link to the hand-off email, with the transcript ID, order ID, and policy facts pre-filled in the subject and body. Deduplicate by order ID across that customer's sessions, within the 30-day transcript window.
- **Verified sessions (FR-49):** keep the bound identity in a server-side session with an idle timeout and a maximum lifetime; clear the identity when a new verification starts and when the session expires.
- **Test-data fingerprints (FR-50):** fingerprint the seeded customer and order records (for example, a hash over normalized record IDs and contents) and compare it at build time, at gate time, and at the start of every chat session.
- **Abuse protection (FR-70):** enforce the per-visitor rate limit and the daily cap at the bot's own endpoint, not only in the website, so a direct call can't bypass them.
- **GitHub history rewrite (FR-43):** after a confirmed rewrite, update the gate baseline reference and committed hash references to the rewritten commit IDs, and log the mapping from old to new commits.
- **GitHub repo creation (FR-43):** request creation permission once, create the repo, then switch to a credential scoped to that repo only (for example a fine-grained token). On a name collision, append `-2`, `-3`, and so on.
- **Crawl caps (FR-19):** enforce the page and time caps, and record a reason code for each failed page so the success ratio can be computed.
- **Fine-tune evaluation splits (FR-54):** carve the held-out split and a sealed final split from the shared behavior set before the first training run, and store the sealed split where training code can't read it (AD-17: the maintainer's exam vault); draw a fresh sealed split after each use.
