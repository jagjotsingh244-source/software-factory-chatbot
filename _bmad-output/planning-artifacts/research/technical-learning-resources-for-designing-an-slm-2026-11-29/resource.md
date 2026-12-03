---
title: 'technical research: Learning resources for designing each stage of an SLM support-bot factory'
type: 'technical'
topic: 'Learning resources for designing each stage of an SLM support-bot factory'
decision: 'How to design each factory stage so every generated bot is good'
source: 'native run (web fan-out, 2 rounds per stage, 2 verification passes)'
status: complete
preset: 'standard'
validation: 'normal'
created: '2026-11-29'
updated: '2026-11-29'
claims_verified: 20
claims_unverified: 5
claims_disputed: 1
claims_overturned: 1
sources: 123
---

# Learning resources for designing an SLM support-bot factory

**Decision this research serves:** how to design each stage of the factory so that every bot it generates is good. The stages are fine-tuning, retrieval, tools, evaluation, safety, serving, and conversation design.

**How to read this file**
- Each stage has the same five parts: a plain-language "what this stage is", the key ideas explained, the resources to start with, the resources to go deeper, and a design checklist for the factory.
- After the stages come the points that only show up when you look across stages, then a suggested learning order and the open questions.
- Every claim has a number like [12], which points to the source table at the end.
- Confidence is marked when it is below high. "Unverified" means only one source was found.
- All sources were accessed on 2026-11-29.

---

## Executive summary

**Learn evaluation first, then build every other stage against it.** The strongest, most consistent advice across sources:
- Read real outputs and name the failure types.
- Write one pass/fail check per failure type.
- Check every automated judge against human labels before you trust it [65][67].
- Small test sets can only catch big regressions. In the paper's worked example, about 200 cases detect drops of only about 13 points with one run per question, or about 7.5 points with 10 runs each [70].
- So each bot's release gate needs **must-pass cases**, not just an average score. *That is my inference from the paper, not the paper's own recommendation.*

**Three findings should shape your design now:**

1. **"I don't know" is one behaviour, but the stages pull it in opposite directions.**
   - Models under 10B needed fine-tuning to abstain honestly; RAG alone did not fix it [41].
   - DPO can quietly lower a model's refusal rate. In one study it fell from 74.4% to 33.4% [20].
   - Refusal-style examples in public tool-calling data cut a Qwen3-4B's BFCL non-live accuracy from 88.0 to 31.4 [60]. This is from a single preprint that has not been replicated.
   - Abstention training can also overshoot into refusing questions that do have an answer [42].
   - So your test set needs cases for **both** wrong answers and wrong refusals, and your training mix needs cleaning.

2. **Your base model has a new architecture, and the serving plan depends on it.**
   - Qwen3.5-4B mixes Gated DeltaNet and Gated Attention layers. It also has a vision encoder, and thinking is on by default [8].
   - Current stable vLLM (v0.34) serves the base model [90].
   - **No source confirmed** that per-bot LoRA adapters work on this hybrid architecture in vLLM or SGLang.
   - Check this before you commit to "one base model, many adapters".

3. **Safety comes from architecture, not filters.**
   - A support bot that can read customer data and also reads untrusted messages must never get an open way to send data out [79].
   - Filters such as Prompt Guard are one useful layer [80], but they are probabilistic [79].
   - Meta's own accuracy figure was not reproduced independently [80].
   - On the separate PINT benchmark, Prompt Guard 2 scored 78.8%, below several commercial detectors [118].

**Biggest caveat:** many tool and API facts change within months.
- Shopify's Storefront MCP catalog and cart tools have moved to UCP [61][62].
- vLLM removed its old `guided_*` structured-output fields [53][54].
- torchtune is no longer maintained [11].
- Re-check anything version-related before you build. The staleness map at the end lists dates.

---

## Stage 1 — Fine-tuning the shared small model

### What this stage is
You take a general model (Qwen3.5-4B) and keep training it on your own examples so it behaves like a support agent: right tone, right format, follows the rules, says "I don't know". There are two common steps:
- **SFT (supervised fine-tuning):** you show the model good example conversations.
- **Preference tuning (DPO and relatives):** you show pairs of a better and a worse answer, and the model learns to prefer the better one [14].

### Key ideas, explained

**LoRA**
- Instead of changing all of the model's weights, you train a small add-on, called an "adapter", and leave the base model frozen.
- In the original paper this needed 10,000x fewer trainable parameters and 3x less GPU memory than full fine-tuning of GPT-3 175B [12].
- This is what makes "one shared base, one adapter per bot" possible.

**QLoRA**
- LoRA trained on top of a 4-bit compressed base, so large models fit on one GPU [13].
- **For Qwen3.5, Unsloth recommends against 4-bit QLoRA training.** Use bf16 LoRA instead (about 10 GB VRAM for the 4B model) [7].
  - *Unverified.* Only Unsloth's own pages, and guides that copy them, say this. No head-to-head measurement was found.
  - Treat it as a sensible default to test, not a fact.

**How to set LoRA up (Thinking Machines, 2025)** [6]
- LoRA matches full fine-tuning when it is applied to **all layers, especially the MLP layers**. Attention-only LoRA underperforms.
- The best learning rate is about **10x** what you'd use for full fine-tuning.
- LoRA struggles when the dataset is larger than the adapter can absorb. It also tolerates large batch sizes worse than full fine-tuning.
- Hugging Face reproduced the 10x learning-rate rule and the "all layers" advice [119].
- One community reproduction found that lower ranks prefer lower learning rates, which partly contradicts the blog's claim that the best rate doesn't depend on rank [122]. This was seen in search results only.

**The forgetting trade-off**
- On code and math, LoRA learned less than full fine-tuning but forgot less of the base model's general skills [19].
- For a shared model that must keep general abilities, that trade is usually good.

**Data quality beats quantity**
- LIMA got strong behaviour from just 1,000 carefully chosen examples. That was at 65B, though, not 4B [16].
- A 1.3B model tuned on human preferences beat untuned 175B GPT-3 [15].

**DPO and its traps**
- DPO replaces the reward-model-plus-RL pipeline with one simple loss on preference pairs [14].
- Two known traps matter for support bots:
  - **Likelihood displacement.** DPO can lower the probability of the *good* answer too. It cut Llama-3-8B-Instruct's refusal rate from 74.4% to 33.4%. The fix is to drop pairs where the chosen and rejected answers are too similar [20].
  - **Verbosity.** DPO learns that longer answers win. Length regularisation helps [21]. Axolotl v0.21 has a `dpo_ld_alpha` option for this [10].

**Alternatives to DPO**
- **KTO** works with simple thumbs-up/thumbs-down labels instead of pairs, which suits feedback buttons [17].
- **ORPO** does SFT and preference tuning in one step [18]. It is labelled a preprint on arXiv.

**Qwen3.5-specific rules**
- **Thinking mode is on by default.** For fast support replies, turn it off per request with `chat_template_kwargs: {"enable_thinking": False}` [8].
- **Multi-turn history must contain only final answers, with no thinking text.** This matters when you build training data from transcripts [8].
- **Use exactly the same chat template at training and at serving.** A mismatched template or end-of-sequence (EOS) token is the most common cause of a model behaving worse after export [7].
- Unsloth says to keep at least 75% reasoning examples **if you want to keep thinking ability** [7]. This rule is unsourced inside Unsloth's own page. If your bots run without thinking, it may not apply (my inference, untested).
- Qwen's own LLaMA-Factory guide is SFT-only and still targets Qwen2.5 [121]. Don't treat it as Qwen3.5 guidance.

**When to fine-tune at all**
- Fine-tune for **style, format and rules**. Use RAG for **facts that change**.
- Build evals first, and try prompting before you tune [4].
- Chip Huyen's *AI Engineering*, chapter 7, gives a decision framework [5] (seen through summaries only).

**Tools**
- **Axolotl** is active: v0.21.1 (Oct 2026) supports Qwen3.5's new layers and DPO, IPO and KTO [10].
- **Unsloth** has a Qwen3.5 guide [7].
- **TRL** has the reference DPO trainer [9]. The stable version is now v1.x, and older tutorials use a different API.
- **torchtune is no longer maintained.** Don't learn it for this project [11].
- **distilabel** is a toolkit for generating synthetic SFT and preference data from a larger "teacher" model [22]. Its maintenance status is unverified.

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| Maxime Labonne, *LLM Course* [1] | repo + notebooks | beginner→advanced | free | The best single free syllabus: SFT, LoRA, DPO, synthetic data, deployment. Check that the notebooks' library versions are current. |
| Hugging Face *smol-course* v2 [2] | course | beginner–intermediate | free | Hands-on SFT → evaluation → DPO on small models, close to your scale. |
| DeepLearning.AI *Post-training of LLMs* [3] | short course | intermediate | free | About 1h15–1h25 primer on SFT, DPO and online RL (seen through snippets). |
| Thinking Machines, *LoRA Without Regret* [6] | research blog | intermediate | free | The most actionable LoRA settings. |
| Unsloth *Qwen3.5 fine-tune guide* [7] | docs | beginner | free | The exact recipe for your model, plus its pitfalls. Vendor-written. |
| Hamel Husain, *Is Fine-Tuning Still Valuable?* [4] | blog | intermediate | free | When to fine-tune versus prompt versus RAG (2024). |

### Go deeper
- **The original papers:** LoRA [12], QLoRA [13], DPO [14], InstructGPT [15], LIMA [16], KTO (ICML 2024) [17], ORPO [18].
- **Traps:** *LoRA Learns Less and Forgets Less* [19], likelihood displacement in DPO (ICLR 2025) [20], length bias in DPO [21].
- **Surveys:** *A Survey on Post-training of LLMs* (2025, preprint) [23].
- **Longer course:** DeepLearning.AI × AMD *Fine-tuning & RL for LLMs* (about 6 h, co-branded by the vendor) [24].
- **Book:** Chip Huyen, *AI Engineering*, ch. 7 "Finetuning" [5] (paid).

### Design checklist for the factory
- [ ] Use bf16 LoRA on all layers, including the MLP layers. Start the learning rate at about 10x the full-fine-tuning rate, then tune it [6][7].
- [ ] Decide per bot whether thinking mode is used. Turn it off per request when it isn't, and remove thinking text from training history [8].
- [ ] Use one chat template for training, evaluation and serving, and test it after export [7].
- [ ] Before DPO, filter out preference pairs whose chosen and rejected answers are nearly identical. Turn on length control [10][20][21].
- [ ] Add evaluation cases that check refusal rates and answer length did not drift after DPO [20][21].
- [ ] Favour a small, clean SFT set over a large, noisy one [16].

---

## Stage 2 — Retrieval and RAG

### What this stage is
The bot looks up the business's own documents (website, help pages, FAQs) and answers from what it finds, showing where each fact came from. It has three parts:
- **Ingestion:** split the documents into chunks and index them.
- **Retrieval:** find the chunks relevant to the question.
- **Generation:** answer using only those chunks, cite them, and abstain when they don't contain the answer.

### Key ideas, explained

**Chunking**
- Chunking means how you cut documents into pieces.
- In Chroma's evaluation, a simple recursive splitter at **about 200 tokens with no overlap** was consistently strong [28]. An independent write-up agrees [29].
- Popular large defaults with heavy overlap scored poorly on precision [28]. *The exact figures for OpenAI's 800/400 default could not be independently confirmed.*
- Overlap mostly wasted space, except with small-context embedders [28].

**Embeddings and leaderboards**
- An embedding model turns text into numbers so that similar meanings land close together.
- The public MTEB leaderboard is useful, but be careful with it:
  - Top models are often statistically tied [33].
  - Some models were trained on data that overlaps the benchmark [34].
- **Test candidate embedders on your own support questions** [26][33].

**Hybrid search**
- Combine **keyword search (BM25)**, which is good for exact terms like order numbers and product names, with **dense/semantic search**, which is good for meaning.
- Merge the two result lists with Reciprocal Rank Fusion (RRF) [25][38].

**Reranking**
- Retrieve a wide set of candidates, then rescore the top ones with a slower, more accurate **cross-encoder** [35].
- `bge-reranker-v2-m3` is small (0.6B), multilingual and Apache-2.0, so it can sit beside a 4B model [36].

**Contextual Retrieval**
- Before indexing, add a short explanation (50–100 tokens) of where each chunk fits in its document.
- Anthropic reported that top-20 retrieval failures fell by 35% with this. With keyword search added the drop was 49%, and with reranking added it was 67% [27].
- *These are Anthropic's own numbers on its own data. No independent replication was found* [30]. One rerun on Anthropic's dataset did confirm the direction [30].

**Lost in the middle**
- Models use information at the start and end of the context better than information in the middle [32] (peer-reviewed, TACL 2024).
- For a 4B model, pass **fewer, better-ranked chunks**, with the best ones first.
- This tension needs testing. Anthropic recommends passing 20 chunks, but it tested with a frontier model [27][32].

**Query rewriting**
- **HyDE:** have the model write a hypothetical answer, then search with that [37].
- **RAG-Fusion:** generate several versions of the query, search with each, and merge the results [38]. Its evaluation was weak, a single manual review.
- Both cost an extra model call.

**Abstaining ("I don't know")**
- Google's "sufficient context" work shows that RAG can make models *worse* at abstaining. Open models often answer or abstain wrongly even when the context is sufficient [40].
- For models under 10B, RAG alone did not make them honestly say "I don't know". Fine-tuning was needed [41] (confirmed against the abstract).
- Abstention training can overshoot into refusing answerable questions [42].

**Citations**
- ALCE is the standard way to score whether the cited sources actually support the answer. Even the best models of 2023 lacked full citation support about half the time on ELI5 [43] (EMNLP 2023).
- Claude's Citations API is a good design to copy:
  - It cites by chunk ID rather than free text.
  - Every citation pointer is checked to be valid.
- It also shows a real tension: citations don't combine with strict JSON output [44].

**Failure modes**
- *Seven Failure Points* lists where RAG systems break in practice [31].
- It argues that RAG systems only really get validated in operation, so you need a feedback loop after launch [31].

**Method**
- Jason Liu's rule: **fix retrieval before tuning the answer generation** [26].
- His loop:
  1. Generate synthetic Q&A from the knowledge base.
  2. Measure recall.
  3. Group the failing queries by type.
  4. Route each group to a fix.

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| DeepLearning.AI *Retrieval Augmented Generation* course [25] | course (~26 h) | intermediate | freemium | The most structured end-to-end course: BM25, semantic search, RRF, evaluation, production. Listings differ on details, so confirm the current version. |
| Jason Liu, *Systematically Improving RAG Applications* [26] | guide | intermediate | free | The improvement method: synthetic evals → recall → segmenting queries → routing. |
| Anthropic, *Contextual Retrieval* [27] | engineering blog | intermediate | free | A measured recipe (context, then hybrid search, then rerank). Vendor-written. |
| Chroma, *Evaluating Chunking Strategies* [28] | technical report | intermediate | free | Evidence-based chunk size and overlap defaults. |
| Sentence-Transformers cross-encoder docs [35] + bge-reranker-v2-m3 card [36] | docs | practitioner | free | How to wire in the rerank step. |

### Go deeper
- **Failure and context:** *Seven Failure Points* [31], *Lost in the Middle* [32].
- **Embedding choice:** MTEB best-practices guide [33], MTEB maintenance paper [34].
- **Abstention:** Google "sufficient context" [40], *Honest AI* [41], the over-refusal paper [42].
- **Citations:** ALCE [43], Claude Citations docs (as a design reference) [44].
- **Retrieval research:** ColBERTv2 (NAACL 2022) [39], HyDE (ACL 2023) [37], RAG-Fusion [38].
- **Survey:** a systematic review of 128 highly cited RAG studies (2025, preprint) [45].
- **Practitioner talks:** Jason Liu's RAG talk series. Chroma, LanceDB and Augment speakers cover chunking, fine-tuning rerankers and keyword fallback [46].
- **Unverified leads (not retrieved this run):** the original RAG paper (Lewis et al. 2020) and Dense Passage Retrieval (Karpukhin et al. 2020). These are canonical, but they were not checked here.

### Design checklist for the factory
- [ ] Default to about 200-token chunks with no overlap, then measure on each bot's own corpus [28].
- [ ] Use hybrid BM25 + dense retrieval with RRF, then a small cross-encoder reranker [25][35][36].
- [ ] Run a sweep on how many chunks to pass (for example 3/5/10/20) on the 4B model. Don't copy frontier-model settings [27][32].
- [ ] Pick the embedder with a test on your own support Q&A, not by leaderboard rank [33][34].
- [ ] Have the model cite by chunk ID, and score citation support with ALCE-style recall and precision [43][44].
- [ ] Use a "sufficient context" or reranker-score signal to decide when to abstain, then test abstention in both directions [40][41][42].

---

## Stage 3 — Tools, live data and hand-off

### What this stage is
Some answers need live data, like "where is my order?". The bot calls a tool (an API), gets the result back, and uses it. Sometimes the right action is to hand the conversation to a human. Designing this stage means deciding:
- which tools exist,
- how the model calls them reliably,
- what it may do without asking,
- when it escalates.

### Key ideas, explained

**Workflows versus agents**
- A *workflow* follows code paths you designed. An *agent* decides its own steps.
- Start with the simplest thing that works. Many apps need only one model call with retrieval [47].
- Anthropic's six patterns are prompt chaining, routing, parallelisation, orchestrator-workers, evaluator-optimiser, and autonomous agents [47]. Routing easy questions to a small model is one of its examples.
- For a 4B model, the low multi-turn tool scores (below) favour **routing plus fixed workflows**. That is my inference from the numbers, not a sourced recommendation.

**Tool design is interface design**
- Spend as much effort on tool names, descriptions and parameters as you would on a human UI.
- Make mistakes hard to make (Anthropic calls this "poka-yoke") [47].
- A 2026 preprint on Qwen3-4B suggests labelling each tool with its **effects**: whether it is read-only or writes, and whether it is safe to repeat (idempotent).
  - With this, task success rose from 53% to 99% in-distribution and from 52% to 81% on held-out tasks [60].
  - *This is one group's result and has not been replicated.*

**Function calling on Qwen**
- Qwen3 uses Hermes-style tool calls. Serve it with vLLM's `hermes` parser [52].
- Don't use ReAct-style stop words with reasoning models [52].
- Always validate the tool calls the model produces and handle malformed ones [52].

**Constrained decoding (structured outputs)**
- The server forces the output to match a JSON schema, regex or grammar [53].
- In current vLLM the old `guided_*` fields are gone and `structured_outputs` replaces them. **Tutorials that use `guided_json` are out of date** [53][54].
- **Disputed: does forcing JSON hurt reasoning?**
  - One paper (EMNLP 2024 Industry) found that stricter format constraints hurt reasoning [55].
  - A rebuttal re-ran the tests and found structured output matched or beat free text when the prompts were fixed (GSM8K 0.78 vs 0.77) [56].
  - A safe reading: use strict schemas for tool arguments and routing decisions, and test free-text answers both ways.

**MCP (Model Context Protocol)**
- MCP is the standard way to plug tools and data into a model app. The spec version is 2026-07-28 [51].
- Its security principles:
  - Ask for user consent before calling a tool.
  - Treat tool descriptions as untrusted unless the server is trusted.
  - Remember that tools are arbitrary code [51].
- **Tutorials from 2024–2025 may describe an older protocol.**

**Shopify specifically**
- Storefront MCP's catalog and cart tools have moved to the **Universal Commerce Protocol (UCP)** at `/api/ucp/mcp`.
  - The old catalog tools were kept until 2026-06-15 [62].
  - A later changelog entry, seen only in search results, reports that the cart tools were deprecated, with support until 2026-08-31.
- Order tracking reportedly runs through an "Order MCP" via UCP [61]. *This part was not independently confirmed.*
- Shopify also offers `ask_business` for policy and FAQ answers, which overlaps your RAG [61].
- **Re-check before you build**, because this API is moving fast.

**How hard multi-turn tool use is**
- On τ²-bench (ICML 2026), the best assistants completed only **34–49%** of support-style tasks. Performance dropped about 20% when the agent had to guide the user [58].
- BFCL V4 is the standard function-calling leaderboard [57].
- No reliable like-for-like Qwen3-4B score was found. Reported figures range from about 22% (multi-turn) to 88% (single-call) depending on setup [60].
- **Benchmark your own setup.**

**Training data for tools**
- APIGen-MT is a recipe and open dataset for synthetic multi-turn tool conversations. It trained 1B–70B models [59]. These are the authors' claims, in a preprint.
- **Warning:** refusal templates hidden in public tool-use datasets dropped Qwen3-4B's tool accuracy from 88.0 to 31.4. Filtering them out restored 84.8 [60].

**Hand-off to a human**
- OpenAI's guide names two triggers: repeated failure (for example, the bot can't understand the request) and high-risk actions [48]. That content was read through summaries only.
- Intercom's Fin documentation gives a production taxonomy [63]:
  - Escalate now, offer escalation, ask a clarifying question first, or avoid escalating.
  - **Always honour an explicit "I want a human."**
  - Keep escalation rules narrow, because "escalate if upset" spikes escalations.
  - Pass along a conversation summary at hand-off.
- These are vendor docs, so expect bias.
- OpenAI's open-source customer-service demo shows triage → specialist hand-offs in code [64].

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| Anthropic, *Building Effective Agents* [47] | blog | beginner–intermediate | free | The six patterns and the "start simple" rule. |
| Qwen docs, *Function Calling* [52] | docs | intermediate | free | Your model family's official tool format and caveats. |
| vLLM docs, *Structured Outputs* [53] | docs | intermediate | free | How to force valid JSON tool calls, with current flags. |
| Hugging Face *MCP Course* [49] | course | beginner–intermediate | free | Hands-on MCP servers and clients. Check it against the 2026 spec. |
| Shopify UCP changelog [62] + Storefront MCP page [61] | docs | practitioner | free | Required reading before writing the Shopify tool. |
| Intercom Fin escalation docs [63] | vendor docs | beginner | free | The clearest hand-off rule taxonomy found. |

### Go deeper
- **Agent guides:** OpenAI, *A Practical Guide to Building Agents* [48]. Hugging Face *Agents Course* [50].
- **Spec:** MCP specification 2026-07-28 [51].
- **Benchmarks:** τ²-bench [58], BFCL V4 [57].
- **Small-model tool use:** *Small agents should know what their tools do* (2026 preprint, Qwen3-4B) [60].
- **Training data:** APIGen-MT / xLAM [59].
- **The structured-output debate:** *Let Me Speak Freely?* [55] versus .txt's *Say What You Mean* [56].
- **Code to study:** OpenAI customer-service agents demo [64].
- **Unverified leads:** Toolformer, Gorilla, XGrammar. These are canonical, but they were not checked this run.

### Design checklist for the factory
- [ ] Use a fixed workflow with routing by default. Keep agent-style loops for a few well-tested paths [47].
- [ ] Give every tool a tight schema, a clear description, and effect labels (reads/writes, idempotent) [47][60].
- [ ] Use strict structured output for tool arguments and routing, and validate and retry malformed calls [52][53].
- [ ] Make hand-off a tool. Always honour an explicit request for a human, keep escalation rules narrow, and send a summary [48][63].
- [ ] Scan the tool-training data for refusal templates before fine-tuning [60].
- [ ] Target Shopify UCP endpoints, not the old Storefront MCP tool names [61][62].
- [ ] Run your own multi-turn tool evals at the settings you deploy with. Public scores don't transfer [57][58][60].

---

## Stage 4 — Evaluation and the release gate

### What this stage is
Before a bot ships, you check it against a fixed set of test conversations and decide pass or fail. Evaluation is also how you know whether any change to another stage helped. This stage is the factory's quality control.

### Key ideas, explained

**Error analysis comes first**
- Read real outputs (at least 30, ideally about 100 varied ones), write notes, and group them into failure types.
- The authors say they spend 60–80% of their development time on error analysis and evaluation [65].

**Binary pass/fail over 1–5 scores**
- Use one check per failure type, plus one "passes everything" headline rate. Avoid weighted composite scores [65].
- Eugene Yan's survey of about two dozen papers agrees: binary judges with precision and recall work better than Likert scales [67].
- His product-evals guide independently recommends one evaluator per criterion, aligned to human labels [120].
- Yan measures judges with fail-class recall and Cohen's kappa rather than TPR/TNR, but the method is the same [120].
- Generic metrics such as "helpfulness" or ROUGE "create false confidence" [65].

**Validating the judge (LLM-as-judge)**
- An AI judge has known biases: it favours certain positions, longer answers, and its own outputs [68].
- Measure each judge against human labels:
  - **TPR:** how many real failures it catches.
  - **TNR:** how many good answers it passes.
- Keep a held-out set that you never use to tune the judge prompt [65].
- Budget about 100–200 human-labelled examples per judge [65].

**Criteria drift**
- You discover what "good" means by grading outputs. A gate frozen from the owner interview alone will miss criteria that only appear once the bot exists [69].

**Statistics for small test sets** [70]
- Treat test questions as a sample, and report error bars.
- Cluster the standard errors when several questions come from the same article. They came out about 2–3x wider.
- Compare two versions question by question (paired differences).
- Re-run each question several times, at the **temperature you deploy with**.
- Worked numbers from the paper:
  - Detecting a 3-point difference needs about **969 questions**.
  - With about 200 questions you can only detect differences of about **13 points** (one run each) or **7.5 points** (10 runs each).
- These worked examples assume uniform score distributions. Recompute them with your own variances [70].
- **Consequence (my inference from these numbers, not the paper's advice):** a per-bot gate of a few dozen to a few hundred cases needs **must-pass critical cases** (zero tolerance), not just an average.

**RAG metrics**
- Ragas defines context precision and recall, faithfulness, response relevancy and noise sensitivity [71].
- ARES (NAACL 2024) trains small judges and uses a few human labels with a statistical correction. It reports 78% fewer annotations needed (authors' claim) [72].
- **Tension:** Husain and Shankar warn against generic metrics [65], while Ragas-style metrics are generic. A reasonable reconciliation is to use RAG metrics as a floor and add failure-specific judges after error analysis. That reconciliation is my inference.

**Multi-turn evaluation**
- τ-bench simulates a user under domain policies and grades by the final system state. It introduced **pass^k**, which asks whether the bot succeeds on all *k* repeated tries.
- In retail, 2024 agents' pass^8 fell below 25% [73].
- A bot that passes once can still be unreliable.

**CI gate mechanics**
- promptfoo can fail a build on any failure, or below a pass-rate threshold [74].
- It is open source, with paid tiers.

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| Hamel Husain & Shreya Shankar, *LLM Evals FAQ* [65] | blog/FAQ | beginner–intermediate | free | The most concrete playbook found: error analysis → binary judges → validating judges (Sept 2026). |
| Eugene Yan, *Evaluating the Effectiveness of LLM-Evaluators* [67] | survey blog | intermediate | free | How to design and validate judges. |
| Evan Miller, *Adding Error Bars to Evals* [70] | paper (preprint) | intermediate–advanced | free | The statistics behind gate sizes. |
| Chip Huyen, *AI Engineering*, ch. 3–4 [5] | book | intermediate | paid | Textbook treatment of evaluation methods and building an eval pipeline. |

### Go deeper
- **Judges:** *Judging LLM-as-a-Judge* (MT-Bench, NeurIPS 2023) [68], *Who Validates the Validators?* [69].
- **RAG evaluation:** Ragas metrics [71], ARES [72].
- **Multi-turn:** τ-bench [73] and τ²-bench [58].
- **Tooling:** promptfoo CI/CD [74].
- **Paid course:** *AI Evals* (Husain & Shankar, Maven) [66]. Price not verified.

### Design checklist for the factory
- [ ] Before building the gate, run error analysis on the demo bots and name the failure types [65].
- [ ] Write one binary judge per failure type. Validate each judge's TPR and TNR on a held-out human-labelled split [65][67].
- [ ] Split the gate into **must-pass** cases (zero tolerance: safety, refusals, hand-off, wrong policy) and **scored** cases. This is my inference from the detectable-difference numbers in [70].
- [ ] Compute the minimum detectable difference for your planned test-set size, and say it in the report card [70].
- [ ] Evaluate at the sampling settings you deploy with, using repeated runs and pass^k for multi-turn cases [70][73].
- [ ] Cluster test cases by source document when you compute error bars [70].

---

## Stage 5 — Safety and guardrails

### What this stage is
You make sure the bot can't be tricked into leaking data, taking harmful actions, or making things up in ways that hurt the business. The key point: **you can't fully filter your way to safety, so build the architecture so that a fooled bot can do little damage.**

### Key ideas, explained

**Prompt injection**
- *Direct injection:* the user types instructions that override the bot's rules.
- *Indirect injection:* an attacker plants instructions in content the bot retrieves, such as a web page or a document [77].
- Model apps "blur the line between data and instructions" [77].

**The lethal trifecta (Willison)** [79]
- Danger comes when a bot has all three of:
  1. access to private data,
  2. exposure to untrusted content,
  3. a way to send data out (links, images, email, API calls).
- **Avoid combining all three.**
- Filters that catch "95% of attacks" are a failing grade in security [79].

**Design patterns that limit damage** [78]
- *Action-Selector:* the bot picks from fixed actions.
- *Plan-Then-Execute:* tool calls are fixed before untrusted content is read.
- *Dual LLM:* a privileged model never sees untrusted text.
- *Context-Minimisation:* drop the user's raw prompt once it has been turned into a safe query.
- There are others too.
- The core rule: once the bot has read untrusted input, constrain it so that input can't trigger consequential actions [78].

**OWASP checklists**
- **The current list is the LLM Top 10 for 2026, published 2026-08-04** [116].
  - It replaces the 2025 list [75].
  - Prompt Injection stays #1, Sensitive Information Disclosure is #2, and Excessive Agency moves up to #3. These details were seen in search results; the full 2026 text was not read.
  - The 2025 list remains a good explainer for each risk: prompt injection, sensitive-information disclosure, supply chain, data poisoning, improper output handling, excessive agency, system-prompt leakage, vector/embedding weaknesses, misinformation, and unbounded consumption [75].
- **The Top 10 for Agentic Applications for 2026** was published 2025-12-09 [76][117]. OWASP says it applies once a model gets tools, memory or autonomy, which is your case.
  - ASI01 Agent Goal Hijack
  - ASI02 Tool Misuse & Exploitation
  - ASI03 Identity & Privilege Abuse
  - ASI04 Agentic Supply Chain
  - ASI05 Unexpected Code Execution
  - ASI06 Memory & Context Poisoning
  - ASI07 Insecure Inter-Agent Communication
  - ASI08 Cascading Failures
  - ASI09 Human-Agent Trust Exploitation
  - ASI10 Rogue Agents [117]

**Filters as one layer**
- **Llama Prompt Guard 2** (86M) is a small injection classifier [80].
  - Meta reports 97.5% recall at a 1% false-positive rate, and about 92 ms per input on an A100. Inputs are capped at 512 tokens.
  - **Unverified.** Meta's figure was not reproduced independently.
  - On Check Point's PINT benchmark, a different metric, it scored 78.8%, below several commercial detectors [118].
  - Other papers, seen through search only, report weak detection of *indirect* injection [123].
- **Llama Guard 4** (12B) checks content hazards, not injection [81]. It is **3x larger than your bot model**, so it is a cost concern.
- **NeMo Guardrails** adds programmable rails around a model [83]. Its red-teaming feature is experimental.

**Automated red-teaming**
- **garak** probes any REST endpoint for injection, jailbreaks, leakage and more, from a short YAML config [82]. It is a natural release-gate step.
- **PyRIT** is Microsoft's red-teaming framework [84].
- promptfoo has an OWASP-Agentic red-team plugin [87] (seen through search only).

**PII**
- **Microsoft Presidio** detects personal data and can replace, redact or reversibly encrypt it [85].
- Use it to scrub logs and transcripts before a judge or reviewer sees them.
- The project is moving to a new home and a V2, so pin a version.

**Why it matters legally**
- In *Moffatt v. Air Canada* (2024), a tribunal held the airline liable for a refund policy its chatbot invented. It rejected the idea that the bot was a separate entity [86].
- This is a small-claims ruling, not binding precedent, but it is the clearest real-world argument for grounded answers and "I don't know".

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| Simon Willison, *The Lethal Trifecta* [79] | blog | beginner–intermediate | free | The one architectural rule to internalise. |
| Willison on *Design Patterns for Securing LLM Agents* [78] | blog about a paper | intermediate | free | Six patterns you can build into every bot. |
| OWASP LLM Top 10 for 2026 [116] + Agentic Top 10 2026 [76] | standards | beginner–intermediate | free | Shared checklists for what to test. The 2025 list [75] is still a good explainer of each risk. |
| garak [82] | tool | intermediate | free | An automated red-team scan for every bot's endpoint. |

### Go deeper
- **Foundational paper:** Greshake et al. on indirect prompt injection [77].
- **Filters and guards:** Prompt Guard 2 [80], Llama Guard 4 [81], NeMo Guardrails [83].
- **Red-teaming:** PyRIT [84], promptfoo red team [87].
- **PII:** Presidio [85].
- **Case study:** Air Canada [86].
- **Unverified lead:** Google DeepMind's CaMeL (code-then-execute with taint tracking). Willison references it, but it was not read here.

### Design checklist for the factory
- [ ] For every bot, list which parts of the trifecta it has. Remove outbound channels, such as rendering markdown images or arbitrary links, from any bot that has the other two [79].
- [ ] Make consequential actions (refunds, account changes) follow Plan-Then-Execute or human approval, never free-form [78][48].
- [ ] Put a small injection classifier in front as one layer, not the only one [80][79].
- [ ] Add garak or similar probes to the release gate. Map test cases to the OWASP LLM 2026 list and to the Agentic ASI01–ASI03 and ASI09 risks [116][117][82].
- [ ] Scrub PII from logs and judge inputs [85].

---

## Stage 6 — Serving and operations

### What this stage is
Once a bot passes, it must answer real users fast and cheaply. That means running the model on a GPU server, loading the right bot adapter for each request, and watching what happens in production.

### Key ideas, explained

**PagedAttention and continuous batching**
- The model keeps a memory of each conversation, called the KV cache.
- vLLM stores the KV cache in pages, like an operating system does, so many chats fit on one GPU [88] (SOSP 2023).
- Continuous batching swaps finished requests for new ones at every step instead of waiting for the slowest [89]. The numbers in [89] are a 2023 vendor benchmark.

**Multi-LoRA serving**
- One base model in GPU memory, with a different small adapter per request [91].
- In vLLM, the request's `model` field picks the adapter.
- The important flags are `--max-loras` and `--max-lora-rank`.
- Loading adapters at runtime is a security risk that the docs reserve for trusted environments [91].
- S-LoRA is the research behind serving thousands of adapters [92].
- **SGLang** has richer adapter controls [93]:
  - pin adapters,
  - evict them with LRU,
  - hot-load them only with an admin key,
  - pick one per request with `model: "base:adapter"`.
- **llama.cpp** supports LoRA, but **does not batch requests that use different adapters together**. That makes it a poor fit for many bots on one server [94].
- **Ollama's current docs list no `ADAPTER` instruction** [95]. This may have changed; check before relying on it.

**Is Qwen3.5 supported?**
- vLLM v0.33–v0.34 (Nov 2026) supports Qwen3.5 in stable releases [90].
- The model card's "install a nightly build" advice is out of date [8][90].
- **Multi-LoRA on Qwen3.5's hybrid layers is not confirmed anywhere.**

**Quantization**
- Quantization stores weights in fewer bits to save memory and speed things up.
- **FP8 is close to lossless.** 4-bit loses more, and small models lose more than big ones [99][100].
- One study including Qwen2.5, in long-context settings, found average drops of 0.2% (FP8), 1.8% (AWQ 4-bit) and 6.9% (bitsandbytes NF4) [101]. This is a preprint, read through a snippet only.
- The sources disagree on whether AWQ or tuned GPTQ is better [99][100].
- **Measure your quantized bot against bf16 on your own gate.**

**Cost**
- Modal bills GPUs per second. For example, L4 is $0.000222/s (about $0.80/h) and H100 is $0.001097/s (about $3.95/h). The Starter plan includes $30/month in credits [97]. The per-hour figures are my arithmetic.
- **Utilisation matters more than model size.** On the same H100, cost ranged from $0.21 to $15.25 per million output tokens depending on load [98] (preprint, snippet).
- This is the economic case for one shared base serving many bots.

**Latency on Modal**
- Keep one warm container (`min_containers=1`) [96].
- Pin a conversation to one container to reuse its cache [96].
- Use memory snapshots plus vLLM sleep mode to cut cold starts [96]. That speed-up is the vendor's claim, without measurements.
- The example pins an old vLLM version.

**Observability (tracing)**
- The OpenTelemetry GenAI conventions are the vendor-neutral standard, but they are **not stable yet** [102].
- **Langfuse:** MIT licence. Self-hosting needs ClickHouse, Postgres, Redis and S3 [103].
- **Phoenix:** a single container, under the Elastic License 2.0 [104].
- Both comparisons were written by the vendors themselves.

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| vLLM docs, *LoRA Adapters* [91] | docs | intermediate | free | How to serve one base model with many adapters. |
| vLLM paper (PagedAttention) [88] | paper | intermediate | free | Why modern serving is efficient. |
| Anyscale, *Continuous Batching* explainer [89] | blog | beginner | free | The clearest intro to batching. Vendor numbers from 2023. |
| Modal low-latency vLLM example [96] + pricing [97] | docs | intermediate | free | Your actual hosting platform's patterns and costs. |
| vLLM release notes [90] | release notes | intermediate | free | Check Qwen3.5 support and breaking changes here first. |

### Go deeper
- **Multi-adapter serving:** S-LoRA [92], SGLang LoRA docs [93].
- **Self-hosted path:** llama.cpp server [94], Ollama Modelfile [95].
- **Quantization:** [99][100][101].
- **Cost methodology:** [98].
- **Observability:** OTel GenAI conventions [102], Langfuse [103], Phoenix [104].
- **Syllabus:** Labonne's LLM Course, "LLM Engineer" track [1].

### Design checklist for the factory
- [ ] **First:** prove that per-bot LoRA adapters load and batch on Qwen3.5-4B in your pinned vLLM version [90][91].
- [ ] Set `--max-lora-rank` to the largest adapter rank, and cap `--max-loras` to your expected concurrency [91].
- [ ] Never enable runtime adapter loading on a public endpoint [91][93].
- [ ] Choose bf16 or FP8 first. Allow 4-bit only if the quantized bot passes the same gate [99][100][101].
- [ ] Build the cost model from measured tokens/s at realistic concurrency × Modal's per-second price [97][98].
- [ ] For the Docker path, remember that llama.cpp won't batch across adapters [94].

---

## Stage 7 — Conversation and prompt design (including the owner interview)

### What this stage is
This stage covers how the bot talks and what you put in front of the model:
- the system prompt,
- examples,
- retrieved text,
- history.

It also covers how the factory learns from the business owner what the bot should do.

### Key ideas, explained

**Context engineering**
- Everything the model sees draws on a limited attention budget, and recall degrades as context grows ("context rot") [105].
- Write system prompts at the "right altitude": neither brittle if-then rules nor vague wishes.
- Start minimal, and add rules only for failures you have observed [105].
- Use a few varied examples rather than a long list of edge cases [105].
- This is written for frontier models. A 4B model has even less attention to spare, which is my inference.

**Grounding techniques** (Anthropic's hallucination guide) [106]
- **Explicitly allow "I don't know."**
- **Quote first:** extract the relevant quotes, then answer only from them.
- **Retract** any claim without a supporting quote.
- **Restrict** the bot to the provided documents.
- Each of these can become a system-prompt rule *and* a test case. Whether a 4B model reliably follows multi-step "quote, then answer" instructions is untested.

**Prompting small models**
- Google's on-device guidance says to use delimiters and keep prompts short [109].
- Gemini's guide says to restate the key constraints and output format at the end [108].
- OpenAI's guide describes "metaprompting", where the model critiques its own prompt [107]. That fits a factory that generates a prompt for each bot.
- Qwen3-4B-Instruct-2507 is non-thinking only, with recommended T=0.7, top_p 0.8, top_k 20 [110].
- **Watch which Qwen variant you use:** Qwen3.5-4B thinks by default [8], while the 2507 Instruct model never thinks [110].
- Neither model card gives system-prompt guidance.

**Human-AI interaction guidelines**
- Microsoft's 18 HAX guidelines (CHI 2019) cover setting expectations, handling mistakes, and hand-off [111].
- Its *Playbook* turns likely interaction failures into **test scenarios**, which can feed your frozen test set [111].

**Showing sources builds trust, even when it shouldn't**
- In one study, citations raised user trust even when they were random. Trust fell when users checked them [114] (preprint, snippet).
- Showing sources therefore needs a correctness test, not just a UI element.

**Hand-off etiquette**
- Offer a human early.
- Check that one is actually available; otherwise create a ticket.
- Say why you're handing off, and pass the whole conversation [115][63]. Sources are mostly vendor or trade press.

**Interviewing the business owner**
- **No chatbot-specific interview question bank was found.** This is the biggest gap in the research.
- The closest sources:
  - Voiceflow's conversation-design workflow: a brief (vision, objectives, audience, scope), metrics and constraints, then stakeholder sign-off before building [112]. Vendor-written, 2024.
  - BDD "discovery workshops" from software engineering [113]: owners and builders agree on behaviour through concrete examples. **This fits your factory well, because each agreed example becomes a frozen test case.**

### Start here
| Resource | Type | Level | Cost | Why |
|---|---|---|---|---|
| Anthropic, *Effective Context Engineering for AI Agents* [105] | engineering blog | intermediate | free | How to think about everything the model sees. |
| Anthropic, *Reduce Hallucinations* [106] | docs | beginner–intermediate | free | Grounding rules that map onto "sources + I don't know". |
| Microsoft HAX Guidelines + Playbook [111] | guidelines + toolkit | beginner | free | Interaction design that turns into test scenarios. |
| Qwen model cards [8][110] | model cards | intermediate | free | Your model's sampling settings, thinking mode and template rules. |

### Go deeper
- **Official prompt guides:** OpenAI's GPT-5.1 prompting guide [107], Gemini prompt design strategies [108], Gemini Nano prompt design [109].
- **Discovery:** Voiceflow's conversation-design workflow [112], BDD discovery workshop [113].
- **Trust:** the citations-trust study [114].
- **Hand-off:** TechTarget's hand-off practices [115].
- **Not reached this run:** Google PAIR *People + AI Guidebook* and Nielsen Norman Group's AI-chatbot articles. Both are strong leads for source display and uncertainty UX.

### Design checklist for the factory
- [ ] Build the interview around **concrete example conversations** the owner approves. Each one becomes a test case [113].
- [ ] Generate a minimal system prompt per bot, and add rules only after observed failures [105].
- [ ] Bake in the grounding rules (allow "I don't know", answer only from sources, cite) and test each one [106].
- [ ] Restate the key constraints at the end of the prompt, and keep it short with clear delimiters [108][109].
- [ ] Fix the sampling settings per model variant, and evaluate with the same settings [8][110][70].
- [ ] Test that the sources the bot shows are correct, not just present [43][114].

---

## Cross-stage insights (the "left over" stuff)

These points only appear when you look across stages. They are where most hidden quality problems in a factory like this would come from.

1. **Refusal behaviour crosses four stages.** RAG alone doesn't make a small model abstain [41]. DPO can erode refusals [20]. Refusal templates in tool data wreck tool calling [60]. Abstention training can overshoot [42]. So for each bot, track **both** over-refusal and under-refusal in the gate, and clean the training mix of stray refusal templates before tuning.

2. **The serving plan rests on an unconfirmed assumption.** "One base model, many adapters" is the right economics, because utilisation dominates cost [98]. But it needs multi-LoRA to work on Qwen3.5-4B's hybrid Gated DeltaNet layers, and no source confirmed that [8][90][91][93]. LoRA target modules on those layers also differ from a plain transformer [8][10]. Prove this before the architecture is fixed.

3. **The small context budget ties RAG, prompts and serving together.** Lost-in-the-middle effects [32] and context rot [105] argue for passing fewer, better chunks and keeping system prompts lean. Frontier-model defaults (20 chunks [27], whole-knowledge-base-in-prompt) probably don't transfer to a 4B model; that part is my inference. Sweep this once, factory-wide.

4. **Structured output versus free text.** Tool calls need strict schemas [52][53], citations work best as chunk IDs [44], and whether JSON hurts answer quality is disputed [55][56]. A safe split: strict JSON for routing, tool arguments and hand-off flags, plus free-text answers with chunk-ID citations, tested both ways.

5. **The gate's size limits what it can prove.** With a few hundred cases or fewer, you can only detect large regressions [70]. Pair a statistical comparison against the previous version with zero-tolerance must-pass cases for safety, policy and hand-off.

6. **Thinking mode is a cross-stage switch.** It changes training data (no thinking text in history; a reasoning-data share if you keep thinking [7][8]), latency (turn it off for support replies [8]), sampling settings [8], and evaluation settings [70]. Decide it once, and record it in every bot's report card.

7. **Freshness is part of correctness.** Several things have changed within the past year or so: Shopify's API [62], vLLM's structured-output fields [53][54], vLLM's Qwen3.5 support [90], torchtune's maintenance [11], and possibly Ollama adapters [95]. Pin versions and re-check them on the staleness dates below.

---

## Suggested learning order

1. **The big picture.** Chip Huyen's *AI Engineering* [5], especially chapters 3–4 (evaluation) and 7 (finetuning). Anthropic's *Building Effective Agents* [47].
2. **Evaluation (do this before anything else hands-on).** The Husain & Shankar FAQ [65], Eugene Yan on judges [67], and Miller on error bars [70]. Then run error analysis on one demo bot.
3. **Retrieval.** The DeepLearning.AI RAG course [25], then Jason Liu's method [26], then Contextual Retrieval [27] and the chunking report [28].
4. **Fine-tuning.** smol-course [2] or Labonne's course [1] for the hands-on side. Then *LoRA Without Regret* [6], the Unsloth Qwen3.5 guide [7], and the DPO trap papers [20][21].
5. **Tools.** The Hugging Face MCP course [49], Qwen function calling [52], vLLM structured outputs [53], and the Shopify UCP docs [61][62].
6. **Safety.** Willison's trifecta [79] and design patterns [78], then OWASP [75][76], then garak [82].
7. **Serving.** The vLLM paper [88] and LoRA docs [91], then Modal's examples and pricing [96][97].
8. **Conversation.** Context engineering [105], reducing hallucinations [106], and HAX [111].

---

## Recommendations (bound to the next step: architecture)

These feed straight into `bmad-architecture` (the architecture spine).

- **R1. Before the architecture is fixed, run a spike to check whether multi-LoRA works on Qwen3.5-4B in your pinned vLLM version.** *Confidence: high that this is unconfirmed* [8][90][91]. If it fails, the fallbacks are:
  - Qwen3-4B-Instruct-2507, a non-thinking Qwen3 model [110]. It predates Qwen3.5's hybrid layers, but its multi-LoRA support also needs checking.
  - merged per-bot models.
- **R2. Design the release gate as must-pass cases plus a paired comparison, with the minimum detectable difference reported.** *Confidence is split:*
  - **High** for the paired comparison and the detectable-difference reporting, which are primary-source statistics [70].
  - **Medium** for the must-pass split, which is my inference from those numbers.
  - The binary-judge parts rest on consistent practitioner guidance [65][67].
- **R3. Make refusal a first-class test category in both directions, and clean the training data of refusal templates.** *Medium:* four independent sources, each from a different setting [20][41][42][60].
  - Only [20] is peer-reviewed (ICLR 2025).
  - [41], [42] and [60] are preprints, and [42] was seen through a snippet only.
- **R4. Default RAG: about 200-token chunks, hybrid BM25 + dense search with RRF, a small cross-encoder reranker, and a chunk-count sweep on the 4B model.** *Medium:* the chunking evidence is from 2024 and partly confirmed [28][29]. Anthropic's numbers come from the vendor and were not replicated [27][30].
- **R5. Workflow-first tool design, with effect-labelled tools, strict argument schemas and hand-off as a tool.** *Medium:*
  - The agent-pattern guidance is solid [47].
  - The hand-off rules come from vendor docs [63].
  - The effect-labelling result is one preprint [60].
- **R6. Bake the lethal-trifecta check into every bot's build, and use filters only as an extra layer.** *High* as design guidance from expert and paper sources [78][79]. Filter accuracy is unverified. Meta's 97.5% recall at 1% FPR [80] was not reproduced, and the PINT benchmark, a different metric, measured 78.8% [118].
- **R7. Serve in bf16 or FP8 by default, and gate any 4-bit build separately.** *Medium:* consistent across three studies, none of them on Qwen3.5 [99][100][101].

---

## Open questions

| Question | Why it matters | What it would take |
|---|---|---|
| Do per-bot LoRA adapters work, and batch, on Qwen3.5-4B in vLLM v0.34 or SGLang? | The whole "shared base" design depends on it | A 1-day spike, plus searching vLLM and SGLang GitHub issues for "Qwen3.5 LoRA" |
| How many DPO preference pairs does a 4B support bot need? | Compute budget per bot | No primary source found. Run a small ablation (for example 100/300/1,000 pairs) |
| What is a good interview question bank for specifying a support bot? | The interview stage has no evidence base | Read Google's conversation-design pages, PAIR and Conversation Design Institute material, or write one and validate it on the demos |
| What is the minimum test-set size per bot for the gate? | Statistics say small sets only catch big drops | Compute the minimum detectable difference for your planned sizes using Miller's formulas [70] |
| What exactly changed in the OWASP LLM Top 10 for 2026 (published 2026-08-04)? | Mapping test cases to the current list | Read the full 2026 list on genai.owasp.org. Only the top three were seen. |
| Does 4-bit QLoRA really hurt Qwen3.5 fine-tunes? | Training cost per bot | Train one bot both ways and compare on the gate. Only Unsloth makes this claim. |
| Does Shopify's Order MCP / UCP cover order lookup with customer verification? | The demo 2 tool design | Read the shopify.dev Order MCP, Customer Accounts MCP and UCP agent-profile docs |
| How well does a fine-tuned 4B model resist injection compared with frontier models? | How much to rely on the model versus the architecture | Run garak or PyRIT on your own bot |
| Venues of the canonical papers (LoRA, QLoRA, DPO, LIMA, RAG, DPR, Toolformer, Gorilla) | Correct citations in your docs | Look them up on Semantic Scholar or in the proceedings |

---

## Source appendix

| # | Supports | Publisher | Date | Accessed | Confidence |
|---|---|---|---|---|---|
| [1] | Fine-tuning and LLM-engineering syllabus | [Maxime Labonne, llm-course](https://github.com/mlabonne/llm-course) | undated (~2025) | 2026-11-29 | medium |
| [2] | smol-course v2: SFT, eval, DPO on small models | [Hugging Face, smol-course](https://github.com/huggingface/smol-course) | 2026 | 2026-11-29 | medium |
| [3] | Post-training short course (SFT, DPO, RL) | [DeepLearning.AI](https://www.deeplearning.ai/short-courses/post-training-of-llms) | 2025-07-09 | 2026-11-29 | medium (snippet) |
| [4] | When to fine-tune vs. prompt vs. RAG | [Hamel Husain](https://hamel.dev/blog/posts/fine_tuning_valuable.html) | 2024-03-27 | 2026-11-29 | medium (older) |
| [5] | *AI Engineering* — eval (ch.3–4) and finetuning (ch.7) chapters | [Chip Huyen / O'Reilly](https://www.oreilly.com/library/view/ai-engineering/9781098166298/) | 2025 | 2026-11-29 | medium (via summaries) |
| [6] | LoRA on all layers, ~10x learning rate, capacity limits | [Thinking Machines Lab](https://thinkingmachines.ai/blog/lora/) | 2025-09-29 | 2026-11-29 | high |
| [7] | Qwen3.5 bf16 LoRA (no QLoRA), template matching, 75% reasoning rule, VRAM | [Unsloth](https://unsloth.ai/docs/models/qwen3.5/fine-tune) | undated (current) | 2026-11-29 | medium (vendor) |
| [8] | Qwen3.5-4B hybrid architecture, thinking default, history rules, sampling | [Qwen team, HF model card](https://huggingface.co/Qwen/Qwen3.5-4B) | ~2026-02/03 | 2026-11-29 | high |
| [9] | DPO trainer reference; TRL v1.x API | [Hugging Face TRL](https://huggingface.co/docs/trl/en/dpo_trainer) | current | 2026-11-29 | medium (snippet) |
| [10] | Axolotl v0.21: Qwen3.5 layers, DPO length option | [Axolotl releases](https://github.com/axolotl-ai-cloud/axolotl/releases) | 2026-10-27 | 2026-11-29 | high |
| [11] | torchtune no longer maintained | [PyTorch, torchtune README](https://github.com/pytorch/torchtune) | 2025 | 2026-11-29 | high |
| [12] | LoRA: 10,000x fewer params, 3x less memory | [Hu et al., arXiv 2106.09685](https://arxiv.org/abs/2106.09685) | 2021-06-17 | 2026-11-29 | high (venue unverified) |
| [13] | QLoRA: 4-bit base, 65B on one 48 GB GPU | [Dettmers et al., arXiv 2305.14314](https://arxiv.org/abs/2305.14314) | 2023-05-23 | 2026-11-29 | high (venue unverified) |
| [14] | DPO: preference loss without RL | [Rafailov et al., arXiv 2305.18290](https://arxiv.org/abs/2305.18290) | 2023-05-29 | 2026-11-29 | high (venue unverified) |
| [15] | InstructGPT: 1.3B tuned beat 175B | [Ouyang et al., arXiv 2203.02155](https://arxiv.org/abs/2203.02155) | 2022-03-04 | 2026-11-29 | high (venue unverified) |
| [16] | LIMA: 1,000 curated examples | [Zhou et al., arXiv 2305.11206](https://arxiv.org/abs/2305.11206) | 2023-05-18 | 2026-11-29 | high (65B setting) |
| [17] | KTO: binary feedback alignment (ICML 2024) | [Ethayarajh et al., arXiv 2402.01306](https://arxiv.org/abs/2402.01306) | 2024-02-02 | 2026-11-29 | high |
| [18] | ORPO: single-stage SFT + preference | [Hong et al., arXiv 2403.07691](https://arxiv.org/abs/2403.07691) | 2024-03-12 | 2026-11-29 | medium (preprint) |
| [19] | LoRA learns less, forgets less (TMLR) | [Biderman et al., arXiv 2405.09673](https://arxiv.org/abs/2405.09673) | 2024-05 | 2026-11-29 | high |
| [20] | DPO likelihood displacement; refusal 74.4%→33.4% (ICLR 2025) | [Razin et al., arXiv 2410.08847](https://arxiv.org/abs/2410.08847) | 2024-10-11 | 2026-11-29 | high |
| [21] | DPO length bias; length regularisation | [Park et al., arXiv 2403.19159](https://arxiv.org/abs/2403.19159) | 2024-03-28 | 2026-11-29 | medium-high |
| [22] | Synthetic SFT/preference data toolkit | [Argilla, distilabel docs](https://distilabel.argilla.io/latest/) | undated | 2026-11-29 | medium |
| [23] | Post-training survey | [Tie et al., arXiv 2503.06072](https://arxiv.org/abs/2503.06072) | 2025-03 | 2026-11-29 | medium (preprint) |
| [24] | Fine-tuning & RL course (~6 h) | [DeepLearning.AI × AMD](https://www.deeplearning.ai/courses/fine-tuning-and-reinforcement-learning-for-llms-intro-to-post-training) | 2025 | 2026-11-29 | medium (snippet) |
| [25] | RAG course: BM25, semantic, RRF, production | [DeepLearning.AI](https://www.deeplearning.ai/courses/retrieval-augmented-generation-rag) | undated | 2026-11-29 | medium (snippet) |
| [26] | Fix retrieval first; synthetic evals; segmentation; own-data embedder tests | [Jason Liu](https://jxnl.co/writing/2025/01/24/systematically-improving-rag-applications/) | 2025-01-24 | 2026-11-29 | medium |
| [27] | Contextual Retrieval: 35/49/67% failure reduction; 20 chunks | [Anthropic](https://www.anthropic.com/news/contextual-retrieval) | 2024-09-19 | 2026-11-29 | medium (vendor, unreplicated) |
| [28] | Chunking: ~200 tokens, no overlap strong; large defaults low precision | [Chroma](https://www.trychroma.com/research/evaluating-chunking) | 2024-07-03 | 2026-11-29 | high (method); 800/400 figures unconfirmed |
| [29] | Independent confirmation that recursive 200/no-overlap performs well | [Splunk](https://www.splunk.com/en_us/blog/artificial-intelligence/chunking-techniques.html) | 2026-09-14 | 2026-11-29 | medium |
| [30] | Rerun of contextual retrieval: keyword Recall@20 70.5→89.3 | [DenserAI](https://denser.ai/blog/compare-open-source-paid-models-anthropic-dataset/) | undated | 2026-11-29 | medium |
| [31] | Seven RAG failure points; validated in operation | [Barnett et al., arXiv 2401.05856](https://arxiv.org/abs/2401.05856) | 2024-01-11 | 2026-11-29 | medium (preprint) |
| [32] | Lost in the middle (TACL 2024) | [ACL Anthology](https://aclanthology.org/2024.tacl-1.9/) | 2024 | 2026-11-29 | high |
| [33] | MTEB: top models statistically tied; test on own data | [lyon-nlp-group, HF blog](https://huggingface.co/blog/lyon-nlp-group/mteb-leaderboard-best-practices) | undated | 2026-11-29 | medium (snippet) |
| [34] | MTEB contamination and maintenance | [MTEB maintainers, arXiv 2506.21182](https://arxiv.org/abs/2506.21182) | 2025-06 | 2026-11-29 | medium (snippet) |
| [35] | Cross-encoder vs. bi-encoder; retrieve-then-rerank | [Sentence-Transformers docs](https://sbert.net/docs/cross_encoder/usage/usage.html) | ©2026 | 2026-11-29 | high |
| [36] | bge-reranker-v2-m3: 0.6B, multilingual, Apache-2.0 | [BAAI, HF model card](https://huggingface.co/BAAI/bge-reranker-v2-m3) | undated | 2026-11-29 | high |
| [37] | HyDE (ACL 2023) | [Gao et al., arXiv 2212.10496](https://arxiv.org/abs/2212.10496) | 2022-12-20 | 2026-11-29 | high |
| [38] | RAG-Fusion: multi-query + RRF | [Rackauckas, arXiv 2402.03367](https://arxiv.org/abs/2402.03367) | 2024-02-21 | 2026-11-29 | medium (preprint, weak eval) |
| [39] | ColBERTv2 (NAACL 2022) | [ACL Anthology](https://aclanthology.org/2022.naacl-main.272) | 2022 | 2026-11-29 | high |
| [40] | Sufficient context; RAG can reduce abstention | [Google Research](https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/) | 2025 | 2026-11-29 | medium (snippet) |
| [41] | <10B models: RAG alone doesn't fix "I don't know"; fine-tuning needed | [Chen et al., arXiv 2410.09699](https://arxiv.org/abs/2410.09699) | 2024-10-13 | 2026-11-29 | high (abstract verified) |
| [42] | Abstention training can cause over-refusal | [arXiv 2509.01476](https://arxiv.org/abs/2509.01476) | 2025-09 | 2026-11-29 | medium (snippet) |
| [43] | ALCE: best models lacked full citation support ~50% (EMNLP 2023) | [Gao et al., arXiv 2305.14627](https://arxiv.org/abs/2305.14627) | 2023 | 2026-11-29 | high |
| [44] | Citations by chunk ID; incompatible with structured outputs | [Anthropic, Citations docs](https://platform.claude.com/docs/en/build-with-claude/citations) | current 2026 | 2026-11-29 | high |
| [45] | Systematic review of 128 RAG studies | [Brown et al., arXiv 2508.06401](https://arxiv.org/abs/2508.06401) | 2025-08 | 2026-11-29 | low-medium (snippet) |
| [46] | RAG talk series (chunking, reranker fine-tuning, keyword fallback) | [Jason Liu, RAG category](https://jxnl.co/writing/category/rag/) | 2025-09-11 | 2026-11-29 | medium |
| [47] | Workflows vs. agents; six patterns; tool design | [Anthropic](https://www.anthropic.com/engineering/building-effective-agents) | 2024-12-19 (revised) | 2026-11-29 | high |
| [48] | Agent guide: layered guardrails, escalation triggers | [OpenAI](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf) | 2025-04 | 2026-11-29 | medium (via summaries) |
| [49] | MCP course | [Hugging Face](https://huggingface.co/learn/mcp-course/unit0/introduction) | undated | 2026-11-29 | medium (snippet) |
| [50] | Agents course | [Hugging Face](https://huggingface.co/agents-course) | undated | 2026-11-29 | low-medium (snippet) |
| [51] | MCP spec 2026-07-28; consent and untrusted tools | [MCP project](https://modelcontextprotocol.io/specification/latest) | 2026-07-28 | 2026-11-29 | high |
| [52] | Qwen Hermes-style tool calls; vLLM hermes parser; validate calls | [Qwen docs](https://qwen.readthedocs.io/en/latest/framework/function_call.html) | undated | 2026-11-29 | high |
| [53] | vLLM structured outputs; `guided_*` replaced | [vLLM docs](https://docs.vllm.ai/en/latest/features/structured_outputs.html) | current | 2026-11-29 | high |
| [54] | `guided_*` removal around v0.12.0 (release notes call it scheduled) | [Hugging Face TRL issue #4617](https://github.com/huggingface/trl/issues/4617) | 2025-12 | 2026-11-29 | medium |
| [55] | Format restrictions degrade reasoning (EMNLP 2024 Industry) | [Tam et al., arXiv 2408.02442](https://arxiv.org/abs/2408.02442) | 2024 | 2026-11-29 | disputed |
| [56] | Rebuttal: structured output matched or beat free text | [.txt (dottxt)](https://blog.dottxt.ai/say-what-you-mean.html) | 2024 | 2026-11-29 | medium (vendor of a constrained-decoding library) |
| [57] | BFCL V4 leaderboard | [UC Berkeley Gorilla](https://gorilla.cs.berkeley.edu/leaderboard.html) | 2026-04-12 | 2026-11-29 | high |
| [58] | τ²-bench: 34–49% success, ~20% drop guiding users (ICML 2026) | [ICML 2026](https://icml.cc/virtual/2026/oral/71171) | 2026 | 2026-11-29 | high |
| [59] | APIGen-MT synthetic multi-turn tool data | [Salesforce, arXiv 2504.03601](https://arxiv.org/abs/2504.03601) | 2025-04 | 2026-11-29 | medium (preprint) |
| [60] | Qwen3-4B effect-typed tools; refusal templates 88.0→31.4 | [Kovalenko & Redchych, arXiv 2610.35981](https://arxiv.org/abs/2610.35981) | 2026-10-26 | 2026-11-29 | medium (single preprint) |
| [61] | Storefront MCP migration notice; ask_business; Order MCP | [Shopify docs](https://shopify.dev/docs/apps/build/storefront-mcp) | undated | 2026-11-29 | high (Order MCP unconfirmed) |
| [62] | Catalog to UCP; old tools until 2026-06-15 | [Shopify changelog](https://shopify.dev/changelog/storefront-catalog-mcp-now-implements-ucp) | 2026-04-22 | 2026-11-29 | high |
| [63] | Escalation modes; honour human requests; narrow rules; summary | [Intercom Fin help center](https://www.intercom.com/help/en/articles/12396892-manage-fin-ai-agent-s-escalation-guidance-and-rules) | undated | 2026-11-29 | medium (vendor, snippet) |
| [64] | Customer-service agents demo: triage and hand-offs | [OpenAI, GitHub](https://github.com/openai/openai-cs-agents-demo) | 2025 | 2026-11-29 | medium (snippet) |
| [65] | Error analysis; binary judges; TPR/TNR; labelling budgets | [Hamel Husain & Shreya Shankar](https://hamel.dev/blog/posts/evals-faq/) | 2026-09-18 | 2026-11-29 | high |
| [66] | Paid AI Evals course | [Maven, Parlance Labs](https://maven.com/parlance-labs/evals) | ongoing | 2026-11-29 | medium |
| [67] | Judge design: binary, pairwise, compare to humans | [Eugene Yan](https://eugeneyan.com/writing/llm-evaluators/) | 2024 | 2026-11-29 | medium |
| [68] | Judge biases; ~80% human agreement (NeurIPS 2023 D&B) | [Zheng et al., arXiv 2306.05685](https://arxiv.org/abs/2306.05685) | 2023 | 2026-11-29 | high (old models) |
| [69] | Criteria drift; EvalGen | [Shankar et al., arXiv 2404.12272](https://arxiv.org/abs/2404.12272) | 2024-04-18 | 2026-11-29 | medium-high |
| [70] | Clustered SEs, paired differences, n≈969 for 3 pts, MDE at n=198 | [Evan Miller, arXiv 2411.00640](https://arxiv.org/html/2411.00640) | 2024-11-01 | 2026-11-29 | high (preprint) |
| [71] | RAG metric family | [Ragas docs](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/) | 2025-12-16 | 2026-11-29 | medium |
| [72] | ARES: small judges + PPI (NAACL 2024) | [ACL Anthology](https://aclanthology.org/2024.naacl-long.20) | 2024 | 2026-11-29 | medium-high |
| [73] | τ-bench and pass^k | [Yao et al., arXiv 2406.12045](https://arxiv.org/abs/2406.12045) | 2024-06-17 | 2026-11-29 | high (concept) |
| [74] | CI gate mechanics | [promptfoo docs](https://www.promptfoo.dev/docs/integrations/ci-cd/) | 2026-11-21 | 2026-11-29 | high |
| [75] | OWASP LLM Top 10 (2025) | [OWASP GenAI](https://genai.owasp.org/llm-top-10/) | 2025 | 2026-11-29 | high |
| [76] | OWASP Top 10 for Agentic Applications 2026 | [OWASP GenAI](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) | 2025-12-09 | 2026-11-29 | medium (list partly read) |
| [77] | Indirect prompt injection | [Greshake et al., arXiv 2302.12173](https://arxiv.org/abs/2302.12173) | 2023-02-23 | 2026-11-29 | high |
| [78] | Six prompt-injection design patterns | [Simon Willison](https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/) | 2025-06-13 | 2026-11-29 | high |
| [79] | Lethal trifecta; 95% is a failing grade | [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) | 2025-06-16 | 2026-11-29 | high |
| [80] | Prompt Guard 2 recall/latency | [Meta, HF model card](https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M) | undated | 2026-11-29 | medium (vendor) |
| [81] | Llama Guard 4: 12B content classifier | [Meta, HF model card](https://huggingface.co/meta-llama/Llama-Guard-4-12B) | 2025 | 2026-11-29 | medium |
| [82] | garak scanner for REST endpoints | [NVIDIA, GitHub](https://github.com/NVIDIA/garak) | undated | 2026-11-29 | medium-high |
| [83] | NeMo Guardrails red-teaming (experimental) | [NVIDIA docs](https://docs.nvidia.com/nemo/guardrails/security/red-teaming.html) | live | 2026-11-29 | medium |
| [84] | PyRIT red-teaming framework | [Microsoft, arXiv 2410.02828](https://arxiv.org/pdf/2410.02828) | 2024-10 | 2026-11-29 | medium (preprint) |
| [85] | Presidio PII detection and anonymisation | [Microsoft Presidio](https://microsoft.github.io/presidio) | live | 2026-11-29 | medium |
| [86] | Moffatt v. Air Canada liability | [ABA Business Law Today](https://www.americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot/) | 2024-02 | 2026-11-29 | high |
| [87] | promptfoo OWASP-Agentic red-team plugin | [promptfoo docs](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/) | undated | 2026-11-29 | low (search only) |
| [88] | PagedAttention (SOSP 2023) | [Kwon et al., arXiv 2309.06180](https://arxiv.org/abs/2309.06180) | 2023-09-12 | 2026-11-29 | high |
| [89] | Continuous batching explainer | [Anyscale](https://www.anyscale.com/blog/continuous-batching-llm-inference) | 2023-06-22 | 2026-11-29 | medium (vendor, 2023) |
| [90] | vLLM v0.33–v0.34 Qwen3.5 support; V1 runner removed | [vLLM releases](https://github.com/vllm-project/vllm/releases) | 2026-11-16 | 2026-11-29 | high |
| [91] | vLLM multi-LoRA serving flags and risks | [vLLM docs](https://docs.vllm.ai/en/latest/features/lora/) | 2026-11-27 | 2026-11-29 | high |
| [92] | S-LoRA unified paging | [Sheng et al., arXiv 2311.03285](https://arxiv.org/abs/2311.03285) | 2023-11 | 2026-11-29 | medium-high |
| [93] | SGLang LoRA: pinning, eviction, admin hot-load | [SGLang docs](https://docs.sglang.io/advanced_features/lora.html) | undated | 2026-11-29 | high |
| [94] | llama-server LoRA; no cross-adapter batching | [ggml-org, llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) | live | 2026-11-29 | high |
| [95] | Ollama Modelfile lists no ADAPTER | [Ollama docs](https://docs.ollama.com/modelfile) | live | 2026-11-29 | medium |
| [96] | Modal low-latency vLLM pattern | [Modal docs](https://modal.com/docs/examples/vllm_low_latency) | ~2025-12 | 2026-11-29 | high (vendor) |
| [97] | Modal per-second GPU prices; Starter credits | [Modal pricing](https://modal.com/pricing) | live | 2026-11-29 | high |
| [98] | Cost $0.21–$15.25/M tokens depending on load | [arXiv 2606.11690](https://arxiv.org/abs/2606.11690) | 2026-06 | 2026-11-29 | medium (snippet) |
| [99] | FP8 most robust; 4-bit hurts small models more | [arXiv 2409.11055](https://arxiv.org/abs/2409.11055) | 2024-09 | 2026-11-29 | medium |
| [100] | W8A8-FP8 near-lossless | [arXiv 2411.02355](https://arxiv.org/abs/2411.02355) | 2024-11 | 2026-11-29 | medium |
| [101] | Quantization drops incl. Qwen2.5: FP8 0.2% … NF4 6.9% | [arXiv 2505.20276](https://arxiv.org/abs/2505.20276) | 2025-05 | 2026-11-29 | medium |
| [102] | OTel GenAI conventions (pre-stable) | [OpenTelemetry](https://github.com/open-telemetry/semantic-conventions-genai) | 2026 | 2026-11-29 | medium |
| [103] | Langfuse licensing and self-host stack | [Langfuse](https://langfuse.com/compare/arize-phoenix) | current | 2026-11-29 | low-medium (vendor) |
| [104] | Phoenix single container; ELv2 | [Arize](https://arize.com/docs/phoenix/learn/resources/faqs/langfuse-alternatives) | current | 2026-11-29 | low-medium (vendor) |
| [105] | Context engineering; context rot; prompt altitude | [Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 2025-09-29 | 2026-11-29 | high |
| [106] | Allow "I don't know"; quote first; retract uncited | [Anthropic docs](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) | live | 2026-11-29 | high |
| [107] | Metaprompting; verbosity control | [OpenAI Cookbook](https://developers.openai.com/cookbook/examples/gpt-5/gpt-5-1_prompting_guide) | 2025-11-13 | 2026-11-29 | medium (snippet) |
| [108] | Restate constraints at the end | [Google, Gemini API docs](https://ai.google.dev/gemini-api/docs/prompting-strategies) | live | 2026-11-29 | medium (snippet) |
| [109] | Small on-device model prompting | [Google, ML Kit docs](https://developers.google.com/ml-kit/genai/prompt/android/prompt-design) | undated | 2026-11-29 | low-medium (snippet) |
| [110] | Qwen3-4B-Instruct-2507: non-thinking; sampling | [Qwen team, HF model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) | ~2025 | 2026-11-29 | high |
| [111] | HAX 18 guidelines; Playbook test scenarios (CHI 2019) | [Microsoft Research](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/) | 2019 | 2026-11-29 | medium-high |
| [112] | Conversation-design discovery workflow | [Voiceflow](https://www.voiceflow.com/blog/the-complete-guide-to-better-cxd-workflows) | 2024-02-27 | 2026-11-29 | medium (vendor) |
| [113] | Discovery workshop with concrete examples | [Cucumber docs](https://docs.cucumber.io/docs/bdd/discovery-workshop) | undated | 2026-11-29 | low-medium (snippet) |
| [114] | Citations raise trust even when random | [arXiv 2501.01303](https://arxiv.org/pdf/2501.01303v1.pdf) | 2025-01 | 2026-11-29 | low (snippet) |
| [115] | Hand-off best practices | [TechTarget](https://www.techtarget.com/enterprise-software/tip/Best-practices-for-initiating-chatbot-to-human-handoff) | undated | 2026-11-29 | low-medium (snippet) |
| [116] | OWASP LLM Top 10 for 2026 published 2026-08-04; top-3 changes | [Help Net Security](https://www.helpnetsecurity.com/2026/08/06/owasp-2026-llm-top-10-released/) | 2026-08-06 | 2026-11-29 | medium (search results) |
| [117] | Agentic Top 10 ASI01–ASI10 names; 2025-12-09 release | [Cycode](https://cycode.com/blog/owasp-top-10-agentic-applications/) | 2025-12 | 2026-11-29 | high (matches OWASP release) |
| [118] | Prompt Guard 2 86M scores 78.76% on PINT | [Check Point, PINT benchmark](https://github.com/CheckPointSW/pint-benchmark) | 2025-05-05 | 2026-11-29 | medium |
| [119] | Independent reproduction: LoRA 10x learning rate, all-linear targets | [Hugging Face TRL docs](https://huggingface.co/docs/trl/main/en/lora_without_regret) | living doc | 2026-11-29 | high |
| [120] | Binary per-criterion evaluators aligned to human labels | [Eugene Yan, Product Evals](https://eugeneyan.com/writing/product-evals/) | undated | 2026-11-29 | medium (search results) |
| [122] | Community LoRA reproduction: 10x learning rate at rank 256; lower ranks prefer lower rates | [mlsquare, GitHub](https://github.com/mlsquare/lora-without-regret) | undated | 2026-11-29 | low (search results only) |
| [123] | Prompt-injection detectors find 7–37% of indirect agent attacks across 18 datasets | [arXiv 2610.03448](https://arxiv.org/abs/2610.03448) | 2026-10 | 2026-11-29 | low (search results only) |
| [121] | Qwen LLaMA-Factory guide: SFT-only, Qwen2.5-era | [Qwen docs](https://qwen.readthedocs.io/en/latest/training/llama_factory.html) | undated | 2026-11-29 | high (as stale) |

---

## Staleness map

These dates were computed by `recon_kit.py staleness` from the claims ledger. The windows come from the technical research pack:

| Kind of claim | Re-check after |
|---|---|
| Version and compatibility facts | 1 month, counted from the live check on 2026-11-29 |
| Performance numbers | 12 months |
| Best practices | 24 months |
| Concepts | 60 months |

**Re-check by 2026-12-29: all version and compatibility facts.**
- Qwen3.5 architecture and thinking defaults [8], and the Unsloth QLoRA advice [7]
- vLLM's Qwen3.5 support [90] and multi-LoRA on Qwen3.5 [91]
- vLLM's structured-output fields [53]
- Shopify UCP and Order MCP [61][62]
- the OWASP LLM and Agentic lists [116][76]
- the Qwen3-4B-Instruct-2507 card [110]

**Already past their window: research numbers measured on older models.** Re-check whether newer work, especially on ~4B models, supersedes them:
- ALCE citation support [43] (2023)
- format restrictions [55]
- Contextual Retrieval [27]
- quantization [99]
- DPO refusal displacement [20]
- the small-model abstention study [41]
- Miller's sample sizes [70] (the statistics hold, but the worked examples are from 2024)
- Prompt Guard 2 accuracy [80]
- the chunking defaults [28] (2024 evidence, partly confirmed in 2026 [29])

**Still fresh:**
- τ²-bench [58]: re-check 2027-07
- LoRA settings [6]: 2027-09
- Qwen3-4B tool-data refusal templates [60]: 2027-10
- the evals method [65]: 2028-09
- the concepts (lost in the middle, LoRA forgetting, Air Canada): 2029

The earliest re-check is **2026-12-29**, for the version facts. Run a Refresh on this folder then.
