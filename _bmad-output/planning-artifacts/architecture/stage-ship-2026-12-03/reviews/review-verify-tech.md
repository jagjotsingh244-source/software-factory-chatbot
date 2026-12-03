# Review: technical claims in Ship spine (verified 2026-12-03)

Budget note: about 12 tool calls. Items marked UNVERIFIED could not be confirmed from a fetched page and need a quick check.

## Findings

### 1. HIGH — SH-7 / AD-16: a deploy key cannot create the repo
- Issue: SH-7 says the push goes "to a new private repo ... using the one-repo deploy key". A deploy key is bound to one existing repo, so the repo must be created first with a user credential (gh login or token). This also contradicts the "creating accounts/keys" permission boundary (explicit user approval).
- Evidence: https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys (single repo, not reusable across repos; keys are per repository).
- Fix: sequence it as: user-authorised `gh repo create --private` (with suffix retry), then `gh repo deploy-key add --allow-write`, then SSH push, then remove the key and sign out. State that repo creation uses the user's gh login, and that the deploy key only covers the push.

### 2. HIGH — SH-9 / Open Question: sign-out order and deploy-key removal
- Issue: the gh manual says keys added by gh are tied to the token, and that de-authorising the GitHub CLI app or token removes those keys. The pages don't say whether `gh auth logout` revokes the token or only deletes it locally. So the answer is "possibly yes". If the key is removed at sign-out, a later retry or resume push fails. If it survives, a write-capable key lingers in the repo (deploy keys have no expiry).
- Evidence: https://cli.github.com/manual/gh_repo_deploy-key_add ; https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys (keys have no expiry; stay active if creator loses access).
- Fix: do not rely on logout behaviour. Explicitly `gh repo deploy-key delete` after the final push (or make it read-only), then log out, then verify with `gh repo deploy-key list` before logout. Keep the throwaway-repo test but state the expected outcomes for both cases. Add "key deleted" to the final message.

### 3. HIGH — SH-3: Modal idle time IS billed; "scale-to-zero" cost model and the "paused" meter are wrong if idle is ignored
- Issue: Modal bills the keep-alive window after the last input ("By default, we keep containers alive for 60 seconds ... which we also bill for"). The spine's "awake seconds" meter must count container-alive time (including the `scaledown_window`), not just request time, or the reserve is under-counted. T4 is $0.000150/s (about $0.54/h); Starter has $30/month free compute credit (shared across the whole workspace, not per bot).
- Evidence: https://modal.com/pricing ; https://modal.com/docs/guide/scale (scaledown_window = max idle seconds; docs don't state the billing, pricing page does).
- Fix: define "awake" as container-alive time and set `scaledown_window` explicitly (short, e.g. 30-60 s) in the spec. Prefer a metered source of truth (Modal billing/usage CLI, UNVERIFIED as official) over self-counting alone. Note the $30 credit is per workspace and shared with the lab's own use, so the reserve must be allocated against it.

### 4. MEDIUM — SH-3: T4 availability not verified
- Issue: pricing page lists T4, but availability under load, region and the free-plan GPU concurrency cap are workspace-plan dependent and weren't shown. A deploy that waits indefinitely for a T4 would hit the cold-start p99 and smoke-test timeout.
- Evidence: https://modal.com/pricing ; https://modal.com/docs/guide/scale ("limits depend on your workspace's plan").
- Fix: add a deploy-time timeout and a clear failure ("no T4 capacity") that triggers rollback, and a fallback GPU option (L4) in the decision list.

### 5. MEDIUM — SH-3: max_containers=1 with scale-to-zero
- Issue: supported (default scales to zero; `max_containers` caps). But with one container, concurrent visitors queue behind a single llama.cpp process; cold start also means a 20 per hour visitor limit can still stack requests. Not a correctness bug, a latency one.
- Evidence: https://modal.com/docs/guide/scale
- Fix: set the runtime's own request queue/timeout and show the waking-up countdown on the queue length too; state expected throughput.

### 6. HIGH — SH-3: Modal Dict is not a durable store; 7-day inactivity expiry
- Issue: spine lists "Modal Dict and Volume" next to `SessionStore`. Current Dict entries expire after 7 days of inactivity (legacy Dicts: 30 days after add, and in-memory). The awake-hours meter and session counters in a Dict would silently reset after a week idle, so the reserve would refill and the abuse limits would reset.
- Evidence: https://modal.com/docs/reference/modal.Dict
- Fix: keep the meter/counters/transcripts on a Volume (or a SQLite file on it), and use Dict only as a cache. If Dict is used, document the 7-day expiry and treat expiry as "reserve unknown, pause".

### 7. MEDIUM — SH-3 / SH-2: Volume single-writer semantics
- Issue: with max 1 container there is effectively one writer, which is what Modal recommends (v2: one container per file). But writes are visible elsewhere only after commit (background every few seconds, plus on shutdown), and a hard kill or crash can lose the last seconds. Also `.reload()` fails with "volume busy" if files are open, and during reload the volume appears empty. SQLite on a Volume needs explicit `commit()` after writes and WAL files must be committed together.
- Evidence: https://modal.com/docs/guide/volumes
- Fix: state "one writer, explicit commit after each session write batch, use v2 Volume", and that the transcript viewer (a separate function or the same container) must not read the SQLite file from another container without reload. Prefer routing the viewer through the same single container.

### 8. MEDIUM — SH-3: "nothing billable left" check
- Issue: feasible. CLI has `modal app list` (running, deployed, recently stopped; `--json`), `modal app stop <app> -y` (terminates running containers) and `modal container list`. But "stopped" apps, Volumes, Dicts and Secrets remain (storage may be billed or limited); the spine only checks apps/containers. Official docs don't link stopped apps to billing, so a "nothing billable" claim is stronger than the evidence.
- Evidence: https://modal.com/docs/reference/cli/app ; https://modal.com/docs/cli/latest/container
- Fix: define the check as: no running app, no running containers (`modal container list --json` empty), and list remaining Volumes/Dicts/Secrets with an instruction to delete them. Reword the success message to "no compute running", not "nothing billable".

### 9. LOW/UNVERIFIED — SH-3: llama.cpp CUDA serving a GGUF on Modal
- Issue: not verified from a fetched source in this review. It is a widely used pattern (a CUDA image with llama.cpp built with `GGML_CUDA`, GGUF on a Volume, `llama-server` on a web endpoint), but it needs a CUDA devel image for the build and a T4 (compute capability 7.5) build target. Q8_0 of small models fits in T4's 16 GB.
- Evidence: UNVERIFIED; check https://modal.com/docs/examples (llama.cpp example) and the llama.cpp CUDA build docs.
- Fix: add a story spike building the image on T4 and recording cold-start with the model on Volume.

### 10. HIGH — SH-3 / FR scope: Vercel Hobby plan and commercial use
- Issue: the Hobby plan is free, but Vercel's Hobby tier has historically been for personal, non-commercial use only. The fair-use and Hobby doc pages fetched did not show the exact wording (the "Examples of fair use / Never fair use" bodies were empty in the fetch), so UNVERIFIED here. If it holds, a builder deploying a business support bot (the stated use of this factory) on a Hobby account violates the terms. Hobby also has 100 deployments per day and 1M CDN requests/month (fine for this).
- Evidence: https://vercel.com/docs/limits/fair-use-guidelines ; https://vercel.com/docs/plans/hobby ; terms: https://vercel.com/legal/terms#fair-use (check the commercial clause).
- Fix: add a one-line notice in the deploy question window: "Vercel's free plan is for non-commercial use; for a business bot use Pro or a different static host" and offer an alternative static host (Cloudflare Pages, Netlify, GitHub Pages) behind the same adapter. Resolve the exact wording before launch.

### 11. MEDIUM — SH-3: Vercel CLI deploy with token, and rollback
- Issue: token deploy works (`vercel --token ... --prod --yes`, `--scope` if multiple teams; non-interactive mode returns JSON). Caveats: a Vite project with a framework preset or `package.json` takes the build flow, not the fast static path, so the build runs on Vercel (use `vercel build` + `--prebuilt` to keep the tuple hash). The first deployment is always production. `--temporary` is not usable in CI or linked dirs. Deleting a deployment: `vercel remove` (not shown in the fetched page; UNVERIFIED), and removing the project is needed to remove the production alias/domain, otherwise the alias may keep pointing to the previous deployment (rollback target).
- Evidence: https://vercel.com/docs/cli/deploy ; https://vercel.com/docs/cli/global-options#token
- Fix: pin the flow: `vercel build` then `vercel deploy --prebuilt --prod --yes --token`; for rollback remove the project (or deployment plus alias) and confirm via `vercel ls`. Store the token in the builder's secret store and revoke at sign-out (add to the SH-9 list).

### 12. HIGH — SH-2: Compose secrets are file-based; "keychain" is not a Compose feature
- Issue: Compose runtime secrets come from a `file:` path (build secrets may use `environment:`) and mount at `/run/secrets/<name>` in Linux containers. There is no keychain source. So "stores it as a Docker secret or in the OS keychain" means the secret must exist as a plaintext file on the host (or be injected by a wrapper that reads the keychain and writes a temp file / tmpfs). That file must be outside the bundle directory and `.gitignore`d/`.dockerignore`d, or the "no credentials in the bundle" rule fails. Docker Desktop on Mac/Windows runs Linux containers in a VM, so file secrets work, but Windows containers are not supported.
- Evidence: https://docs.docker.com/compose/how-tos/use-secrets/
- Fix: reword: "the credential is stored in the OS keychain (macOS Keychain, Windows Credential Manager) and a launcher script writes it to a per-user 0600 file outside the bundle directory, referenced by Compose `secrets: file:`". Or accept a plaintext file with 0600 perms and say so honestly. The scan must also check the `compose.yaml` for inline values and `environment:` entries.

### 13. MEDIUM — SH-2: transcript deletion job
- Issue: Compose has no scheduler; "a scheduled job inside the bundle" needs a sidecar (cron container or in-process timer). Retention also fails if the bundle is stopped for 30+ days (delete on next start).
- Evidence: general; no source needed.
- Fix: run deletion on runtime startup and daily timer in the runtime process; log the last-run time in the report.

### 14. HIGH — SH-1: reply sanitisation and CSP are asserted but not specified
- Issue: "sanitised plain text" is right, and React escapes text children by default so avoiding `dangerouslySetInnerHTML` is sufficient for scripts and raw HTML. Gaps: (a) "links only to snapshot sources or hand-off target" requires the component to parse links itself (not Markdown rendering by a library that emits `<a href>` with `javascript:` URLs). Allow only `https:`/`mailto:` schemes, add `rel="noopener noreferrer"`, and compare against an allow-list. (b) A CSP is not mentioned. Vercel serves static headers from `vercel.json` `headers`; set `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self' <modal-endpoint>; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'`. Vite's production build emits external scripts, so no `'unsafe-inline'` is needed (fonts/style injection by the design step may need a hash or `'self'` files only). The agent-edited design tokens/fonts in `site/` must not add third-party origins (a CSP fixes this). (c) `connect-src` must name the exact Modal origin, which is known only after step 1, so the CSP is generated at deploy time from `deploy.json`.
- Evidence: React docs https://react.dev/reference/react-dom/components/common#dangerously-setting-the-inner-html ; MDN CSP https://developer.mozilla.org/en-US/docs/Web/HTTP/CSP ; Vercel headers https://vercel.com/docs/project-configuration#headers (not fetched; UNVERIFIED wording).
- Fix: add to SH-1: link scheme allow-list, CSP header set generated in `site/locked/`, and a website-stage test that fetches the deployed site headers and asserts the CSP, no inline script, and no `dangerouslySetInnerHTML` in `site/` (lint rule). Also require CORS on the Modal endpoint to allow only the site origin.

### 15. MEDIUM — SH-8: transcript viewer key
- Issue: Vercel static site cannot hold the viewer key safely; the key must not be placed in the site bundle. A query-string key leaks into logs/history.
- Fix: send as an `Authorization` header, enter in a viewer page (not baked in), compare in constant time, and rate-limit failures.

## Summary of verified-correct claims
- Modal: T4 at $0.000150/s, scale to zero by default, `max_containers` and `scaledown_window` exist, `modal app list/stop` exist.
- GitHub: deploy keys are per-repo, can be write-enabled (`gh repo deploy-key add --allow-write`), no expiry, survive the creator losing access (key is tied to the repo).
- Docker: `/run/secrets/<name>`, file-based runtime secrets.
- Vercel: CLI token deploy, `--prod`, `--yes`; Hobby limits 100 deployments/day.

## Sources
- https://modal.com/pricing
- https://modal.com/docs/guide/scale
- https://modal.com/docs/guide/volumes
- https://modal.com/docs/reference/modal.Dict
- https://modal.com/docs/reference/cli/app
- https://vercel.com/docs/cli/deploy
- https://vercel.com/docs/plans/hobby
- https://vercel.com/docs/limits/fair-use-guidelines
- https://docs.docker.com/compose/how-tos/use-secrets/
- https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys
- https://cli.github.com/manual/gh_repo_deploy-key_add
