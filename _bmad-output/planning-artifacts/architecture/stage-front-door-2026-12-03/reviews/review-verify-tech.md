# Review: technical claims in the Front-door spine (2026-12-03)

Lens: verify claims against current sources. Spine not edited. Unverified items are marked.

## Findings

### 1. HIGH - FD-10 Shopify "custom-app connection" is the legacy path
- Issue: Since 2026-01-01 merchants cannot create new custom apps in store admin. New ones go through the Dev Dashboard (create app, release a version, install on store). The "plain guided steps" and the "token pasted into terminal" flow assume admin-created apps with a copied Admin API token. Dev Dashboard apps use client ID/secret (client-credentials or OAuth) to mint short-lived tokens. Community reports conflict on whether legacy creation still works on dev stores and transfer stores. Treat it as unreliable.
- Evidence: https://shopify.dev/changelog/posts/legacy-custom-apps-can-t-be-created-after-january-1-2026.md ; https://community.shopify.dev/t/legacy-custom-apps-workaround/32032
- Fix: Rewrite FD-10 around a Dev Dashboard app. The secret to protect is client ID/secret, and the token is minted by the kit. Keep "legacy custom app" only as a fallback for builders who already have one. Re-script the guided steps and the secret-store design.

### 2. HIGH - FD-10 read_customers and protected customer data is not mentioned
- Issue: Customer data is gated by protected-customer-data levels. Level 2 (name, email, phone, address) requires requesting access in the Dev Dashboard. Until then, GraphQL queries return null plus an error. On dev stores or test-only apps you can use the data after steps 1-6 of the access request, with no review submission. Level 1 for custom apps is "always available". Level 2 for admin-created custom apps "varies by plan". Orders include customer fields, so read_orders is affected too. A bot that answers "where is my order" will hit nulls, and doctor/scope probe will pass while data is silently null.
- Evidence: https://shopify.dev/docs/apps/launch/protected-customer-data
- Fix: Add a protected-data step to the guide. Make the scope probe also run a sample orders/customers query and flag null-with-error. Say whether the bot needs Level 2 fields. Note that the Level 2 path differs for a Dev Dashboard app on a real store versus a dev store.

### 3. MEDIUM - FD-10 "scope probe refuses any write scope"
- Issue: The mechanism exists: `currentAppInstallation { accessScopes { handle } }` returns the granted scopes (example shows read_all_orders, write_products). The docs page does not say which scope the query needs (not verified). The probe must also define the allow-list (read_orders, read_customers, read_products, optionally read_all_orders for orders older than 60 days, which is from general knowledge and was not confirmed by the sources fetched). Refusing everything that starts with `write_` is not enough. Some read-looking scopes are sensitive, and the token could also carry `unauthenticated_*` scopes.
- Evidence: https://shopify.dev/docs/api/admin-graphql/latest/queries/currentAppInstallation
- Fix: Specify the probe as an allow-list on accessScopes handles (fail on anything outside it), name the query, and record the result in the ledger.

### 4. HIGH - FD-1 Claude Code "one pasted line" is only partly true
- Issue: Supported and documented: `/plugin marketplace add owner/repo` for a GitHub repo, then `/plugin install name@marketplace`. Since v2.1.275 one in-session line works: `/plugin install NAME --marketplace owner/repo`. It opens the details pane and asks for confirmation of the marketplace and for a scope choice, so it is not unattended. The shell form `claude plugin install NAME --marketplace owner/repo` needs v2.1.292+, adds the marketplace without confirmation, and loads on next start or `/reload-plugins`. Auto-update is off by default for third-party marketplaces. Older Claude Code versions will not accept the one-liner. The `uv` kit install is a separate action, so "one line" must be one pasted instruction the agent executes, not one literal command.
- Evidence: https://code.claude.com/docs/en/discover-plugins
- Fix: State the minimum Claude Code version (2.1.275 in session, 2.1.292 shell). Describe the line as "paste one prompt; the agent runs the install", and document the confirm and scope clicks. Add a fallback two-line form (marketplace add, then install) for older versions. Decide on the scope (user versus project) and on auto-update.

### 5. MEDIUM - FD-1 / AD-24 other agents (Codex CLI, Antigravity)
- Codex: reads AGENTS.md (global in ~/.codex, then root down to cwd, nearer files override), with a combined cap of 32 KiB by default (`project_doc_max_bytes`), and later guidance can be silently dropped. The page I fetched mentions no question or choice tool. I did not verify the question window in Codex, so treat it as unconfirmed.
- Antigravity: loads AGENTS.md, GEMINI.md, or .agents/rules/*.md from the workspace up to the repo root. Global rules sit in ~/.gemini/. Third-party blogs date AGENTS.md support to v1.20.3 (March 2026) and say GEMINI.md wins on conflict. Neither claim is confirmed in Google's docs. No question or choice UI is documented in what I saw.
- Issue: The spine says "best-effort agents" and "choices in the question window" without a plain-text fallback for agents that have no choice UI. Also keep the instruction file under 32 KiB.
- Evidence: https://learn.chatgpt.com/docs/agent-configuration/agents-md ; https://antigravity.google/docs/rules.md
- Fix: Define the fallback: numbered options in chat, with the answer as a typed number. Keep the kit's AGENTS.md short and point it to `factory` CLI output. Mark Codex and Antigravity as best-effort in the PRD wording.

### 6. HIGH - FD-1 licences: the claim list is partly wrong
- Docling: MIT code (https://github.com/docling-project/docling). OCR support for scans and images is claimed (the page does not name the engines or TableFormer; from general knowledge they are EasyOCR, Tesseract, RapidOCR, ocrmac, not confirmed here). Docling uses PyTorch models, so the install is heavy. The page gives no install size, and the spine's "about 10 GB free disk" and background download should include the Docling models and torch (not verified, measure it).
- Marker: current code is Apache 2.0, but the model weights carry a modified AI Pubs Open RAIL-M licence (free for research, personal use, startups under $5M funding/revenue per the PyPI listing). Older marker was GPL. So "GPL, AGPL and restricted" is right in spirit, but the specific licence is "weights with revenue limits", and the add-on text must say so. https://pypi.org/project/marker-pdf/
- PyMuPDF / PyMuPDF4LLM: AGPL or commercial licence from Artifex (the fetched PyPI page did not state this, so confirm in the repo). Note: pymupdf4llm 2.2 is now an empty placeholder and the code lives in pymupdf 2.x. https://pypi.org/project/pymupdf4llm/
- MinerU: no longer AGPL. It is now the "MinerU Open Source License", Apache 2.0 plus extra conditions. A secondary source says a commercial licence is needed above 100M MAU or $20M monthly revenue. I did not see the conditions in the repo page, so read LICENSE.md. Install: `mineru[full]` adds about 5 GB, with models 0.8-3 GB, and the better engines want 16 GB RAM and a GPU. https://github.com/opendatalab/MinerU
- trafilatura: Apache 2.0 since v1.8.0, GPLv3+ before. It is NOT restricted, so it can be bundled if the version is pinned at 1.8.0 or later. https://github.com/adbar/trafilatura
- Fix: Reclassify trafilatura as bundle-able (pin >=1.8.0). Move MinerU out of the "GPL/AGPL" group. Name the exact licence per add-on. Record Docling as MIT but heavy (torch), and state the install size after measuring. Verify the PyMuPDF licence from its repo before the add-on text is written.

### 7. MEDIUM - FD-8 "fast text reader" is unnamed
- Issue: If the fast reader is PyMuPDF, it is AGPL and cannot be bundled under Apache 2.0. Candidates with permissive licences (e.g. pypdf, pdfminer.six, pdfplumber) were not checked in this review.
- Fix: Name the bundled fast reader and check its licence.

### 8. MEDIUM - FD-7 robots.txt / noindex (item d), unverified
- Not fetched for lack of budget. From general knowledge: Python stdlib `urllib.robotparser` handles robots.txt (it does not support wildcard `*`/`$` rules well, so consider `protego`, which is what Scrapy uses). `noindex` lives in the `X-Robots-Tag` header and in `<meta name="robots">`, and no library does both, so write a small check. The spine's reason code `robots` has no code for noindex.
- Fix: Add a `noindex` reason code. Pick protego or robotparser and test it on the wildcard cases.

### 9. LOW - FD-5 MX check (item e), unverified
- From general knowledge: `dnspython` `dns.resolver.resolve(domain, "MX")`. An MX record proves the domain accepts mail, not that the mailbox exists. A domain with no MX but an A record can still receive mail (RFC 5321 fallback), so treat "no MX" as a warning rather than a hard failure. Handle `NoAnswer`, `NXDOMAIN`, and timeouts distinctly (offline builders).
- Fix: Use dnspython, and say "domain accepts mail" in the plain words shown to the builder.

### 10. LOW - FD-1 download retry wording
- "Resumable partial files" needs HTTP range support from the model host. Use huggingface_hub's resume (not verified here).

## Sources
- https://code.claude.com/docs/en/discover-plugins
- https://shopify.dev/changelog/posts/legacy-custom-apps-can-t-be-created-after-january-1-2026.md
- https://shopify.dev/docs/apps/launch/protected-customer-data
- https://shopify.dev/docs/api/admin-graphql/latest/queries/currentAppInstallation
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://antigravity.google/docs/rules.md
- https://github.com/docling-project/docling
- https://pypi.org/project/marker-pdf/ , https://pypi.org/project/pymupdf4llm/
- https://github.com/opendatalab/MinerU , https://github.com/adbar/trafilatura
