# Tools / live-data / hand-off stage — round 2 digest (tools-r2-1)

Scope: gaps left after round 1 (courses, canonical papers, human hand-off design, Shopify official MCP docs, small-model tool use). Accessed 2026-11-29. Each entry says whether it was read in full or seen only via snippet. Budget limited this dimension to about 7 sources.

## Resources

1. **"Small agents should know what their tools do" (arXiv 2610.35981)**
   - URL: https://arxiv.org/abs/2610.35981
   - Type: preprint (cs.SE, no venue). Level: advanced. Cost: free.
   - Publisher/author: Alexander Kovalenko, Artem Redchych.
   - Dates: v1 2026-10-26. Accessed 2026-11-29.
   - What it teaches:
     - Small open models call tools without reasoning about effects. They delete without asking, repeat writes and re-read known state.
     - The paper proposes effect-typed tool declarations (effects, idempotency, resource reads/writes) and the EffectWorld benchmark.
     - It adds a replay verifier for effect safety and an optimiser that turns wasteful traces into SFT data.
     - Base model: Qwen3-4B with LoRA.
   - Why it matters: this is the closest match to the factory's exact setup: a shared 4B Qwen with LoRA, calling live tools. Effect annotations ("read-only" vs "writes", idempotent) are a cheap schema addition for Shopify-style tools. The refusal-template pitfall below is a direct warning for building the training mix.
   - Confidence: medium. The abstract was read via fetch. It is a recent single-group preprint, not replicated, and the numbers come from the abstract only.

2. **Shopify Storefront MCP page (now a deprecation/migration notice)**
   - URL: https://shopify.dev/docs/apps/build/storefront-mcp
   - Type: official docs. Level: practitioner. Cost: free.
   - Publisher/author: Shopify.
   - Dates: no date shown; it links a changelog deprecation post. Accessed 2026-11-29.
   - What it teaches:
     - Storefront MCP (`https://{shop}/api/mcp`) has had its catalog and cart tools removed. Shopify points to Shop MCP or the Universal Commerce Protocol (UCP) at `https://{shop}/api/ucp/mcp`.
     - Storefront Catalog MCP: `search_catalog`, `lookup_catalog`, `get_product`.
     - Cart MCP: `create_cart`, `get_cart`, `update_cart` (full replace), `cancel_cart`.
     - Checkout MCP: requires authenticated or signed requests.
     - Ask MCP: `ask_business`, for policy and FAQ questions.
     - Order MCP: order tracking via UCP.
     - Customer Accounts MCP: unchanged, docs moved.
     - Every UCP request needs an agent profile.
   - Why it matters: the factory's "Shopify order lookup" tool must target Order MCP / UCP or Customer Accounts MCP, not the old Storefront MCP. Tool names from 2025 tutorials (e.g. `search_shop_catalog`) are stale. Shopify's own `ask_business` also overlaps the factory's FAQ-RAG, which is worth noting for positioning.
   - Confidence: high that the page says this (read in full). Still flagged: this is a fast-moving API with no visible date, so re-check before building. The Order MCP auth and scopes were not read.

3. **OpenAI Customer Service Agents Demo (openai/openai-cs-agents-demo)**
   - URL: https://github.com/openai/openai-cs-agents-demo
   - Type: open-source reference code (MIT per mirror). Level: intermediate. Cost: free.
   - Publisher/author: OpenAI.
   - Dates: released around June 2025. It was on GitHub Trending 2026-04-27 per Trendshift. Accessed 2026-11-29.
   - What it teaches: an airline customer-service demo on the OpenAI Agents SDK. A triage agent hands off to specialist agents. It has a FastAPI Python backend and a web UI visualising the agents and their hand-offs.
   - Why it matters: it is a concrete, runnable reference for triage, routing and hand-off orchestration. The factory can copy the hand-off pattern even with a single 4B model, by treating "handoff_to_human" as a tool.
   - Confidence: medium. Seen via snippets and aggregators only; the README was not read. The demo is tied to the OpenAI SDK and models, and the hand-off there is agent-to-agent, not agent-to-human.

4. **Intercom Fin — "Manage Fin AI Agent's escalation guidance and rules" (help center)**
   - URL: https://www.intercom.com/help/en/articles/12396892-manage-fin-ai-agent-s-escalation-guidance-and-rules (also https://fin.ai/help/en/articles/13976161-manage-fin-ai-agent-s-escalation-guidance-and-rules; best practices: https://www.intercom.com/help/en/articles/10560969-fin-guidance-best-practices-and-examples)
   - Type: vendor product docs. Level: beginner to practitioner. Cost: free docs; the product is paid.
   - Publisher/author: Intercom.
   - Dates: not established. Accessed 2026-11-29.
   - What it teaches:
     - Escalation behaviours: escalate now, offer escalation, ask clarifying questions first, or avoid escalation.
     - "Escalate" guidance overrides defaults. "Don't escalate" may be ignored when a customer clearly asks for a human.
     - Keep guidance narrow. Broad rules like "escalate if upset" spike escalations and cut resolution rate.
     - A custom handover message is supported.
     - Workflows branch on which escalation rule fired.
     - At hand-off, Fin writes a conversation summary as an internal note.
   - Why it matters: this is the clearest production taxonomy found for hand-off design. Its pieces map to factory config: per-bot escalation rules, a "human requested" override, a hand-off summary payload and routing keys.
   - Confidence: medium, seen via snippets. Vendor bias: it is a product doc optimising for Fin's "resolution rate" metric and gives no independent evidence.

5. **Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of LLMs**
   - URL: https://arxiv.org/abs/2408.02442 (ACL Anthology 2024.emnlp-industry.91; code: appier-research/structure-gen)
   - Type: paper, peer-reviewed (EMNLP 2024 Industry Track). Level: intermediate. Cost: free.
   - Publisher/author: Tam et al. (Appier).
   - Dates: 2024. Accessed 2026-11-29.
   - What it teaches: three approaches are compared: format-restricting instructions (JSON/XML/YAML), NL-to-Format (answer freely, then convert) and constrained decoding. Stricter format constraints degrade reasoning, while classification can improve under strict formats.
   - Why it matters: it argues against forcing the full answer-plus-reasoning into a strict JSON schema on a 4B model. Keep strict schemas for tool-call arguments and route decisions (classification-like), and let answer prose stay freer, or use a two-step NL-to-format pass.
   - Confidence: high on venue and core finding (snippet of arXiv/Anthology). Read alongside vLLM structured-outputs advice from round 1. Later rebuttals exist (unverified belief, not searched).

6. **Hugging Face MCP Course**
   - URL: https://huggingface.co/learn/mcp-course/unit0/introduction
   - Type: free course. Level: beginner to intermediate. Cost: free, with certificate.
   - Publisher/author: Hugging Face.
   - Dates: not established. Accessed 2026-11-29.
   - What it teaches: Unit 1 covers MCP fundamentals, clients and the HF MCP Server. Unit 2 is an end-to-end use case and Unit 3 a deployed use case; both are required for the certificate. Bonus units are listed.
   - Why it matters: it is a hands-on route to building and consuming MCP servers for live-data tools.
   - Confidence: medium, from snippet. Currency against MCP spec 2026-07-28 is unverified.

7. **Hugging Face Agents Course, and the newer Context Course**
   - URLs: https://huggingface.co/agents-course and https://huggingface.co/learn/context-course/unit2/introduction
   - Type: free courses. Level: beginner to intermediate. Cost: free.
   - Publisher/author: Hugging Face.
   - Dates: not established. Accessed 2026-11-29.
   - What it teaches:
     - Agents Course: building and deploying agents, with each unit made of a live session, written material and a quiz. The final assignment is a GAIA-benchmark agent.
     - Context Course, Unit 2: MCP architecture, servers with FastMCP and Gradio, and deployment to Spaces. It notes that "skills" have absorbed some of MCP's role.
   - Why it matters: these give general agent literacy. The Context Course appears to be HF's more current material.
   - Confidence: low to medium, from snippet. The Agents Course unit list could not be confirmed.

**Top picks for a builder:**
1. arXiv 2610.35981, for small-model tool safety and the training-data pitfalls.
2. Shopify's shopify.dev MCP/UCP docs, which are mandatory reading because the API moved.
3. Intercom escalation docs together with the OpenAI CS agents demo, for hand-off design.
4. Let Me Speak Freely, for where to apply strict schemas.

## Key concepts and findings

| Claim | Source | Publisher | Date | Confidence | Class |
|---|---|---|---|---|---|
| Qwen3-4B + LoRA trained on effect-typed tool traces: EffectWorld task success 53%→99% in-distribution, 52%→81% held-out, 74%→83% unseen domain, with ~1/3 the output tokens | https://arxiv.org/abs/2610.35981 | Kovalenko & Redchych (preprint) | 2026-10-26 | medium | performance-number |
| Same work: BFCL live accuracy matches base model; BFCL multi-turn 21.9→26.6 | same | same | 2026-10-26 | medium | performance-number |
| Refusal templates in public tool-use corpora dropped BFCL non-live accuracy 88.0→31.4; filtering them restored 84.8. Training-mix hygiene matters for a model that must also say "I don't know" | same | same | 2026-10-26 | medium | best-practice |
| Suppression/preference objectives on verified negatives added nothing over SFT-only, and positive examples drive learning | same | same | 2026-10-26 | medium (single preprint) | best-practice |
| Tools should declare effects, idempotency and resource reads/writes so a verifier can check effect safety (e.g. no unconfirmed deletes, no repeated writes) | same | same | 2026-10-26 | medium | concept |
| Shopify Storefront MCP catalog/cart tools are removed; use Shop MCP or UCP at `https://{shop}/api/ucp/mcp`; order tracking is Order MCP via UCP; Customer Accounts MCP unchanged; UCP requests need an agent profile | https://shopify.dev/docs/apps/build/storefront-mcp | Shopify | undated (current at access) | high | version-compat |
| Shopify Cart MCP `update_cart` replaces the whole cart (resend all lines); Checkout MCP requests must be authenticated or signed | same | Shopify | undated | high | version-compat |
| Shopify offers `ask_business` (Ask MCP) for policy/FAQ answers, which overlaps a support bot's RAG | same | Shopify | undated | high | concept |
| Escalation modes: escalate / offer escalation / clarify first / avoid. "Don't escalate" guidance may be overridden when the customer clearly asks for a human | https://www.intercom.com/help/en/articles/12396892-manage-fin-ai-agent-s-escalation-guidance-and-rules | Intercom (vendor) | undated | medium (snippet) | best-practice |
| Broad escalation rules ("escalate if upset") sharply raise escalations and lower resolution, so keep rules narrow | same | Intercom (vendor) | undated | medium (snippet; vendor bias) | best-practice |
| On hand-off, Fin summarises the conversation into an internal note on the new helpdesk conversation | Intercom help center / developer API (escalateFinConversation) | Intercom (vendor) | undated | medium (snippet) | best-practice |
| OpenAI CS agents demo: triage agent + specialist agents with hand-offs, FastAPI backend, UI visualising orchestration | https://github.com/openai/openai-cs-agents-demo | OpenAI | 2025 | medium (snippet) | concept |
| Format restrictions (JSON/XML/YAML) significantly degrade LLM reasoning, more so with stricter constraints; classification tasks can benefit from strict formats | https://arxiv.org/abs/2408.02442 | EMNLP 2024 Industry | 2024 | high (snippet) | performance-number |
| NL-to-Format (answer freely, then convert) is the mitigation the paper studies | same | same | 2024 | high (snippet) | best-practice |

## Leads and gaps

- **Not verified this run (budget):**
  - Toolformer (2302.04761).
  - Gorilla (2305.15334).
  - Original tau-bench (2406.12045).
  - XGrammar.
  - Treat venues and claims for these as unverified beliefs until checked. Toolformer is believed NeurIPS 2023, Gorilla NeurIPS 2024, and XGrammar an MLSys 2025 paper.
- **Not searched (budget):**
  - DeepLearning.AI short courses on function calling / MCP / agents. Their currency is unknown.
  - Sierra, Zendesk and Decagon hand-off engineering posts.
  - The `openai-cs-agents-demo` README (guardrails, hand-off implementation details).
- **Qwen3-4B tool-calling numbers:** the only credible numbers found this run are from 2610.35981 (base Qwen3-4B: BFCL non-live ~88.0 in the clean setting, multi-turn 21.9). No BFCL leaderboard entry for Qwen3-4B was retrieved. Check the leaderboard directly before quoting it.
- **Shopify:** the deprecation date and the Order MCP / Customer Accounts MCP auth flows (OAuth scopes, customer identity for order lookup) were not read. This matters for "where's my order" with customer verification. Next read: shopify.dev Order MCP, Customer Accounts MCP and the UCP agent-profile docs.
- **Hand-off contradiction to note:** Intercom says "don't escalate" rules can be overridden by explicit human requests. This supports an always-honour-"human please" rule in the factory's base model rather than per-bot config.
- **Vendor bias:** both Intercom and Shopify docs serve their own platforms. No independent study of escalation thresholds (confidence-based vs rule-based) was found.
- **Lead:** HF Context Course says "skills have consumed some of MCP's functionality". That is worth checking before committing to MCP as the only tool interface.
