# Adversarial review — Ship stage spine (SH-1..SH-9)

Reviewed: `stage-ship-2026-12-03/ARCHITECTURE-SPINE.md` against the initiative spine (AD-*), gate spine (TG-*) and PRD FR-36..43, 63, 66, 70, 71. Spines not edited.

**Verdict:** the spine states the right intent but most rules are checkable only by presence or by the happy path. Several pairs of units can each obey every SH rule and still hide safety elements, drain the hosting reserve, ship a build the gate never tested, or strand billable resources.

Severity: C = critical, H = high, M = medium, L = low.

---

## Part 1 — Holes (pair/scenario, why rules pass, tightened rule)

### C-1 Locked chat elements hidden or bypassed while "present" (SH-1)
- **Attack:** the agent may change "design tokens, layout variants, fonts and logo". A layout variant or CSS token sets `display:none`, `opacity:0`, `font-size:0`, colour = background, `clip`, off-screen position, or overlays a banner on the Demo label. The "test fails if any locked element is missing" passes because the node is in the DOM. A site script (nothing forbids JS in `site/`) can also wrap `fetch`, strip sources from replies, or send visitor messages elsewhere. `site/locked/` "never on the allow-list" is a path rule: a modified copy under `site/` that the page imports instead passes it.
- **Fonts/trackers:** a custom font from Google Fonts or a CDN, a logo URL, or Vercel Analytics/Speed Insights leaks visitor IPs to third parties. The spine is silent, and the transcript notice says nothing about it.
- **Tightened SH-1:**
  1. The agent writes **no JS and no free CSS**. It supplies only a schema-validated token file (colours, spacing scale, font choice from a vendored list, logo file) with range limits: minimum font size, and contrast of at least 4.5:1 for every locked element against its actual background.
  2. The build assembles `site/locked/` from the pinned pristine copy by hash at build time, never from the working tree. The deploy refuses on a hash mismatch or if any file outside the allow-list differs.
  3. Locked elements live in an isolated subtree (shadow DOM, `all: initial`, `!important` on locked styles).
  4. The approval test runs in a real browser at 3 viewports. For each locked element it checks computed visibility, a non-zero bounding box, not occluded (`elementFromPoint`), contrast, and an OCR/screenshot match of the Demo label text.
  5. Fonts and logo are **self-hosted and vendored** (no `@import`, no CDN). Strict CSP: `default-src 'self'`, `connect-src` only the bot endpoint, scripts only the locked bundle with SRI. The test records all network requests and fails on any non-same-origin host. Vercel analytics is off.
  6. A behaviour-diff test: fixed canary Q&A through the site gives identical answers, sources and headers before and after each design revision (FR-41 "never alter behaviour").
  7. Logo: accepted as a raster image or sanitised SVG only (no script), never fetched from a URL found in crawled content.

### C-2 Limits inside the GPU container, and an awake meter that cannot see billing (SH-3, AD-14, AD-23, AD-26)
- **Attack 1 (wake-to-reject):** limits are enforced by the runtime server (AD-14), which runs in the GPU container. Every rejected request still wakes and bills a T4 through the cold start and the scaledown tail. A flood from rotating IPs, or one visitor looping, keeps the GPU awake without ever being "answered". Per-visitor identity is also undefined: behind Vercel all visitors share one egress IP, and `X-Forwarded-For` is spoofable.
- **Attack 2 (meter blind spots):** "the runtime counts awake seconds" in-container. It cannot see image pull and model load before the runtime starts, the idle scaledown window after the last request, a crash or kill with no final write, or the cold-start p99 measurement runs and the smoke test. Counters in Modal Dict are read-modify-write, so with concurrent requests inside the one container they race. The meter is per bot but the Modal credits are per workspace, so a second bot or a failed rollback eats the same credit.
- **Tightened SH-3 / new SH-3b:**
  1. A cheap CPU-only front function (same app, same "endpoint") does visitor identity, per-visitor and daily limits, the reserve check and the "Demo paused" reply **before** it wakes the GPU class. Visitor identity comes from a signed cookie plus the platform-verified client IP, not a client header.
  2. Counter updates are atomic (single-writer front function, or compare-and-set).
  3. The meter charges each wake conservatively: `cold_start_measured + request_duration + scaledown_window`. It pauses **before** a wake if the remaining reserve is below one worst-case wake.
  4. It is reconciled against the provider's billing/usage for the app at each wake and on deploy. If the reconciled number and the meter differ by more than 10%, the reconciled number wins.
  5. Deploy-time measurements (p99 cold starts, smoke) are charged to the meter.
  6. Set a provider workspace spend cap where available, and record the price per hour used.
  7. Deploy pins `max_containers=1`, `min_containers=0`, a short `scaledown_window`, and a request timeout. Hitting the reserve stops the app, not only the message.

### C-3 Deploy order, rollback and resume can strand billable resources or ship the wrong thing (SH-3, AD-3, SH-9)
- **Pair: order vs CORS.** The site needs the app URL, and the app needs the site origin. With the stated order the app either allows `*` (any site can drive the GPU) or gets redeployed after the site (second container, breaking AD-23's single transcript writer and the tuple check).
- **Pair: cold-start p99 vs site timeout.** The timeout must exceed a p99 that is measured at deploy, but the site is already deployed and smoke-tested. Setting the timeout afterwards means redeploying a site the smoke test did not test.
- **Pair: rollback vs sign-out.** SH-9 signs out "at every end state, failed included". Rollback and the nothing-billable check need provider credentials. If sign-out comes first, or a crash happens mid-rollback, the resource stays billable and nothing can stop it.
- **Pair: resume vs approvals.** On resume AD-3 "reattaches or cancels". Reattaching to a half-built deploy after the builder changed the design or tuple, or after approval was withdrawn, continues a deploy nobody approved. "Any failure removes the site and stops the app" also kills a previously good live bot on a re-ship.
- **Pair: write-ahead vs `deploy.json`.** `deploy.json` is written after the fact. A crash between provider action and file write leaves an orphan. Vercel has no idempotency key, so "lookup by tag" needs a defined tag carrier.
- **Pair: smoke test vs Vercel protection.** Preview or SSO-protected URLs return 401 to the public but pass for a signed-in runner.
- **Tightened SH-3:**
  1. Order: reserve the Vercel project and domain (no deploy) → deploy the app with that exact origin allow-listed → measure cold-start p99 directly against the app (N forced cold starts, N stated) → deploy the site with the timeout above p99 → smoke through the **public production URL** from a clean unauthenticated client.
  2. Every step, and every rollback delete, is a write-ahead intent. The tag is the app name and Vercel project name plus deployment meta. `deploy.json` is derived from the intent ledger and never the source of truth.
  3. On resume, re-verify the tuple hash, the approved-site hash and the builder's approval before reattaching. If any differs, roll back instead.
  4. Rollback order: stop app → delete site → verify nothing billable → only then sign out. An incomplete rollback is a persisted intent that blocks sign-out of that provider (SH-9) and appears in the final message with the hourly cost and the stop command.
  5. A re-ship deploys to a new app and project name and flips the alias only after smoke passes (blue/green). Rollback of a re-ship restores the previous one.
  6. Transient smoke failures get a bounded retry before rollback.

### C-4 Local bundle is not the build the gate tested (SH-2, SH-4, TG-7)
- **Pair:** TG-7 gates the local target on a CUDA, amd64 image on a provider GPU. The bundle runs on Docker Desktop on Mac (arm64 Linux VM, CPU only, no Metal) or Windows (WSL2). SH-2 says the manifest "repeats the passed tuple hashes" while the bundle's llama.cpp build, architecture and backend differ. The manifest claims equality that is false.
- TG-7's parity check runs on the "native build", not on the Docker bundle that ships.
- SH-4 checks only "tuple hash equals a gate-passed tuple for that target". **Neither SH-2 nor SH-4 mentions parity (>= 20 holdout cases, >= 95%) at all**, though the spine binds TG-7. Parity can go stale after a rebuild (for example after a secret-scan fix).
- The AD-8 tuple omits the runtime source hash, image digest, snapshot or index hash and decoding settings. The live image "rebuilt at deploy" may pull newer dependencies than the gated image.
- **Tightened SH-2/SH-4:**
  1. The manifest records two blocks: the gate tuple, and the bundle build (image digest, arch, backend, llama.cpp commit, the runtime source hash, snapshot/index hash, decoding settings).
  2. Local parity runs **through the Compose bundle itself** (same image digest as shipped, on the builder's machine), with the result bound to that digest. Any bundle rebuild invalidates it and forces a new parity run.
  3. SH-4 requires for local: gate pass + parity pass for the same digest. A parity breach drops local and keeps live.
  4. Live deploys by the gated image digest, not a rebuild. At container start and at smoke, the runtime reports its tuple hash and refuses service on mismatch (like AD-22 fingerprints).
  5. Pre-check Docker memory and disk before first run, since the Docker VM default can fail to load Q8_0.

### H-1 Exam publication timing and content (SH-6, TG-5, TG-12)
- **"Final gate run" is undefined.** Publication is at stage 10, after deploy. A later restart (FR-69), a re-ship that needs a re-gate, or the FR-40 case where the local target gets its first gate run during ship (website skipped) all happen after "the exam is retired" and published. The retired exam is public, so a new gate run on a near-duplicate exam is contaminated unless the near-duplicate check covers it (TG-5 covers future exams, but nothing says which exam each gate result belongs to).
- **Builder questions and demo data go public.** The exam comes from the builder's interview and, for non-demo bots, real customer wording and order IDs. The "same PII scan as the push" has an undefined failure mode: stop the push, redact, or drop the case. FR-43 says "every exam case", so dropping breaks FR-43. "Fingerprinted test data is exempt" is exempt by what? A file whose fingerprint matches, or any file claiming to be demo data?
- **Injection cases and failures become a public attack list.** The README names which injection payloads the bot fails.
- **Published payloads are instructions to future coding agents** that read the repo (FR-63).
- **Tightened SH-6:**
  1. Publish only the case detail of the specific gate run whose tuple hash is the shipped one. Define "final" as the run recorded in `facts.gate.final_run_id`. After ship succeeds, any further gate run on that bot is a new bot version, blocked unless a new exam is generated and near-duplicate-checked against all retired and published exams.
  2. Publish only after deploy and push scans are green. If a re-gate is possible later, hold publication until the end-state step.
  3. PII failure mode: redact the PII span and mark the case "redacted", never silently drop. Redaction requires the builder's confirmation (an exact count of redacted cases is on the report card).
  4. The exemption is by dataset fingerprint match plus the bot's demo flag, per file, logged in `decisions.jsonl`.
  5. Injection cases: publish with the payload in a fenced block marked as data. For failed injection cases only, publish category, count and failure type, and withhold the exact payload until the builder confirms or the failure is fixed. This deviates from FR-43's "every exam case"; it needs a PRD ruling (see 2.1).
  6. The lab never trains on published bot exams, and the lab's contamination check includes published exams from every bot.

### H-2 Smoke test touches real limits and transcripts (SH-3)
- It sends real chat messages through the public site. It consumes the visitor and daily counters (the runner shares one egress), writes a transcript that stays 30 days and shows in the viewer, and wakes the GPU. A question borrowed from the exam or holdout breaks TG-12. A header that bypasses limits for the smoke runner is itself an attack surface.
- **Tightened:** the smoke uses a runner-fixed canary question that is not in the exam, holdout or dev set. It goes through the normal path as a real visitor with one message. The runner afterwards deletes that transcript and resets only that visitor's counters through an admin call authenticated by a per-deploy token that is destroyed after use. The daily cap counts it (1 of 500) and is documented, or the counters are restored. A separate limit-header check is read-only. The result goes in `facts.deploy` with its cost charged to the meter.

### H-3 Report card, README and push do not close (SH-5, SH-6, SH-7, SH-9)
- **Drift pair:** the report card and README Evaluation are both "from the same facts", but nothing binds them to one snapshot. Facts can be appended after rendering (ship's own cost, deploy hours, parity, a history rewrite found during push).
- **Circularity:** the report card needs the repo name and the live link. The repo name is only final at push (numeric suffix). A history rewrite at push time must appear on the report card (FR-42), but the report is built before the push. Re-pointing hashes after a rewrite changes the facts the already-rendered README quotes.
- **Tightened:** render report card and README from one `facts.json` with a content hash printed in both footers. Order: deploy → push scan → (if a rewrite or suffix occurs, append facts) → render once → push → verify the pushed README footer equals the report footer. If the push step appends facts, re-render and re-scan. Add an "unfinished costs" line that is filled at finish.

### H-4 GitHub push vs deploy key vs sign-out (SH-7, SH-9, AD-16, FR-63)
- **Conflict:** AD-16 says "all later pushes use the deploy key", while FR-63 says a later push or deploy needs the builder to sign in again. The deploy key's private half persists on disk after sign-out with write access. No rule revokes it.
- **`gh auth logout`** removes the local token only. The OAuth token with repo-creation scope remains valid on GitHub until revoked. The spine's open question ("does sign-out remove the deploy key") has the wrong shape. The real risks are the token that stays valid and the key that stays valid.
- **Resume:** a crash between repo create and key add, then a retry, finds the name taken and creates `name-2`, leaving an orphan private repo.
- **Tightened SH-7/SH-9:**
  1. Order: create repo (tag in description) → add deploy key → verify key works with a dry push → revoke the broad token (listed as a builder revoke step if it cannot be done by API) → scan → push. Resume finds the repo by tag.
  2. The private key is generated per bot, stored outside the project dir with 0600 or an equivalent Windows ACL, and covered by the scan.
  3. At every end state, delete the key from the repo (or list it as a builder revoke step) and delete the local private key, unless the builder explicitly keeps it for later pushes. This resolves AD-16 vs FR-63 in favour of FR-63.
  4. Run the throwaway-repo test from the open question now, and add: confirm that `gh auth logout` leaves the deploy key intact and the server-side token alive.

### H-5 Transcript viewer key (SH-8)
- One long-lived key for the builder and the hand-off target. It is not tied to a person, so revoking one means rotating all. The spine has no rotation, revocation or brute-force limit. The key might be placed in query strings (leaks via Referer, logs and history). The viewer shows visitor-controlled text, so stored XSS can steal the key if the viewer shares an origin with the chat page. The key travels through the coding agent session (AD-24), which stores it in session history. Stored in "the builder's secret store", which is the Modal secret, readable by anyone with workspace access. On a local bundle the hand-off target cannot reach the viewer at all. Viewing on live wakes the GPU container (wake-DoS). ULIDs in monotonic mode are sequential.
- **Tightened SH-8:**
  1. Separate keys per holder (builder, hand-off target), stored only as hashes server-side, with a revoke and rotate command that needs no redeploy (hash in `SessionStore`).
  2. The key goes in a header or POST body, never a URL.
  3. The viewer is a separate origin with CSP, renders plain text only, and has attempt limits and constant-time comparison. Failed attempts are rate limited (AD-14).
  4. The viewer is a CPU function that reads the Volume and never wakes the GPU.
  5. The key is shown to the builder once, out of the agent transcript where possible (a local file the builder opens), and is added to the secret-scan patterns, so `deploy.json`, report card and README can never hold it.
  6. Transcript IDs use random 128-bit values, not monotonic ULIDs (or a ULID plus a random token).
  7. Local bundle: viewer bound to 127.0.0.1, with an explicit export step for the hand-off target. State this in the report card.

### H-6 Docker secret on Mac and Windows (SH-2, FR-37)
- Compose "secrets" are a host file bind-mounted into the container (`docker secret create` is Swarm-only). The file must live somewhere. If it is in the bundle dir, FR-37 ("outside the bundle's files") is broken and it can be zipped, shared or pushed. The OS keychain cannot feed Compose directly, so a launcher must read it and export an env var, visible via `docker inspect` and process lists. Windows has no `chmod`, and CRLF or a trailing newline corrupts the value. A builder who runs `docker compose up` directly skips the prompt. The agent's shell is not a TTY, so the prompt must be a separate kit launcher. The agent must not see the typed value.
- **Tightened SH-2:** the credential file lives under a per-user config path outside the bundle (Mac `~/Library/Application Support/<bot>/`, Windows `%LOCALAPPDATA%\<bot>\`) with owner-only permissions (`icacls` on Windows), mounted read-only by absolute path. The prompt is a TTY launcher with echo off, trimming whitespace. The container entrypoint exits non-zero if the file is empty or missing, so a direct `compose up` still refuses. The bundle scan also covers the config path pattern and `docker inspect` output must not contain the value (no env var route). Windows and Mac are each a tested path in the stage's definition of done.

### M-1 Local retention job (SH-2, FR-71)
The "scheduled job inside the bundle" only runs while Docker is up. A laptop off for 40 days keeps old transcripts. Add: sweep on every start before serving, a periodic job while up, and document that `compose down -v` and backups are outside the guarantee. Live: SH-3 does not list the 30-day deletion job at all (see 2.2).

### M-2 Resume of ship stage after crash across README/push (SH-6, SH-7)
Published cases include the stage-10 render. A crash between render and push resumes with possibly regenerated facts. Covered by H-3's single-render rule plus an intent for the render.

### M-3 Max one container and multi-writer (AD-23, SH-3)
Redeploys, smoke tests and the viewer can briefly create a second container. Single-writer SQLite on a Volume then corrupts or loses commits. Add: the app has `max_containers=1` on the GPU class only, the viewer is read-only with a Volume reload, and a re-ship uses blue/green with a data-volume hand-over step (stop the old app writer first).

### M-4 Limits visibility and queueing
The site's timeout is above cold-start p99, but with one container and queued requests the wait is cold start plus queue. Define a queue bound and a "busy" message and count it in the limits UX.

### L-1 Report outputs path convention
`EVALUATION.md` sits in the bot repo root while report outputs are under `ship/report/`. Two copies of generated evaluation data should come from the one render (see H-3).

### L-2 Sign-out coverage list
SH-9 "every account it used" needs a runner-kept list of accounts used (intent ledger), or the coverage depends on the agent's memory.

---

## Part 2 — Contradictions with inherited rules or the PRD, and dropped ship requirements

### 2.1 Contradictions
| # | Contradiction | Rank |
| --- | --- | --- |
| X-1 | SH-2 manifest "repeats the passed tuple hashes" vs TG-7: the gate ran CUDA amd64, the bundle runs CPU (arm64 on Mac). The shipped artifact is not the gated one. | C |
| X-2 | AD-16 "all later pushes use the deploy key" vs FR-63 "a later push or deploy needs the builder to sign in again". The spine keeps both without choosing. | H |
| X-3 | SH-6 publishes every exam case including failed injection payloads, while FR-63 treats gathered and test text as data not instructions and AD-13 forbids PII in Git. FR-43's "every exam case" and the safety rules conflict; the spine silently resolves it by publishing all. Needs a PRD ruling. | H |
| X-4 | AD-14 "limits at the bot endpoint, never in the website" vs AD-26 / FR-70 cost promise: enforcement inside the GPU container means rejected requests cost GPU time. | C |
| X-5 | SH-8 says the viewer key is "stored in the builder's secret store", but FR-71 requires the hand-off target to access it, and for local bundles there is no reachable viewer. | M |
| X-6 | FR-38 says "If either deploy fails, roll back the other". SH-3's order has the Vercel site pointed at the app, but a failed smoke test is neither deploy failing. Define it: smoke failure is a deploy failure (it is, per the diagram, but the text says "any failure"). Keep consistent. | L |
| X-7 | SH-3 says "Modal Dict" for counters while AD-23 requires single-writer for transcripts only. Counters need atomicity, which AD-23 does not give. | M |

### 2.2 PRD ship requirements dropped or unowned
| Item | PRD | Status in spine | Rank |
| --- | --- | --- | --- |
| Local parity result and the breach rule | FR-35, TG-7, FR-42 | Not mentioned anywhere in SH-2/SH-4 | C |
| README content beyond Evaluation (demo-only statement, v1 limits list, `0000` code, Claude Code recommended, links to demo bots and report cards, 60-second proof, quality-and-cost table, FR-54/55 links, "build only for sites you own") | FR-66 | Deferred as "README layout"; no SH rule owns any of it, so no stage produces or tests it | H |
| FR-40: if the local bundle was not a selected target, it is gated on the provider GPU with parity before shipping; FR-3 machine-fail warning and builder confirmation | FR-40 | Skipping the website is covered only as "removes the live target" | H |
| Waking-up retry message when start-up fails (the countdown is listed, retry is not) | FR-38 | Missing from SH-1 locked list | M |
| 30-day transcript deletion on the live target, redaction of OTPs/secrets/PII in stored transcripts, chat notice (notice is present) | FR-71 | SH-2 covers local only; SH-8 covers access only | M |
| Repo permission used once then narrowed; final repo name told to the builder; if repo creation fails the project stays local | FR-43 | SH-7 has the numeric suffix only; failure path and "tell the builder the final name" absent | M |
| Report fields: free-tier limits note, any git history rewrite (timing problem), parity result, deployed targets or "not deployed" | FR-42 | SH-5 gives an "including" list that omits them; the per-type contract list covers them only if it exists | M |
| Planted-instruction tests aimed at the coding agent, applied to ship inputs (README, EVALUATION.md, snapshot text flowing into site and README) | FR-63 | Not in any SH rule | M |
| Hands-on minutes, human-decision ledger entries for ship approvals (site approval, push opt-in, history-rewrite confirm) | AD-20 | Not stated for ship decisions | L |

---

## Rank summary
- **Critical:** C-1 locked elements hidden or bypassed and third-party loads; C-2 limits inside the GPU container and the awake meter blind to billing; C-3 deploy order, rollback, resume and sign-out; C-4 local bundle is not the gated build (and parity dropped).
- **High:** H-1 exam publication timing, PII and injection cases; H-2 smoke test touches real limits and transcripts; H-3 report card, README and push do not close; H-4 deploy key, token and sign-out order; H-5 viewer key; H-6 Docker secret on Mac and Windows; dropped FR-66 README and FR-40 local gate.
- **Medium:** M-1 to M-4, X-5, X-7, dropped FR-38 retry, FR-71 live retention, FR-43 repo details, FR-42 fields, FR-63 planted tests.
- **Low:** L-1, L-2, X-6.
