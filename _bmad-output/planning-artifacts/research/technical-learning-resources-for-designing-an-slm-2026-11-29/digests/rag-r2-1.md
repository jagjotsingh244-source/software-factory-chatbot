# RAG stage — round 2 digest (rag-r2-1)

Scope: gaps left after round 1 (courses and educators, canonical papers, reranking, citations and grounding, query rewriting). Accessed 2026-11-29. Search used WebSearch snippets plus WebFetch reads. Every entry says whether it was read in full or seen only via snippet.

## Resources

1. **Retrieval Augmented Generation (RAG) course (DeepLearning.AI, also on Coursera)**
   - URL: https://www.deeplearning.ai/courses/retrieval-augmented-generation-rag (Coursera: https://www.coursera.org/learn/retrieval-augmented-generation-rag)
   - Type: course. Level: intermediate (intermediate Python required).
   - Cost: freemium. Module 1 is free to preview; the certificate needs payment or financial aid.
   - Publisher/author: DeepLearning.AI, taught by Zain Hasan.
   - Dates: publication date not established this run. Accessed 2026-11-29.
   - What it teaches: about 26h across 5 modules, from RAG overview to RAG systems in production. It covers retrieval, prompt augmentation and evaluation. It compares BM25, semantic search and Reciprocal Rank Fusion, uses the Weaviate vector DB, and has a chatbot project on open-source LLMs hosted on Together AI.
   - Why it matters: this is the most structured end-to-end course for the retrieval stage. Hybrid retrieval with BM25, dense search and RRF is exactly the default a factory needs, and the production and evaluation module matches the factory's quality gate.
   - Confidence: medium, seen via snippet only. Listings disagree on assignment count (5 vs 10) and video count. One URL sits under `/alpha/`, so confirm the current version before relying on it.

2. **Systematically Improving RAG Applications (Jason Liu)**
   - URL: https://jxnl.co/writing/2025/01/24/systematically-improving-rag-applications/ (hub: https://jxnl.co/systematically-improve-your-rag; earlier post: https://jxnl.co/writing/2024/05/22/systematically-improving-your-rag/)
   - Type: long-form guide plus a course that has ended. Level: intermediate to advanced. Cost: blog is free; the Maven cohort course was paid (https://maven.com/s/course/be2c91d4ae).
   - Publisher/author: Jason Liu (jxnl).
   - Dates: 2025-01-24 for the main guide. Accessed 2026-11-29.
   - What it teaches: synthetic eval data before any real users exist, then retrieval precision and recall, then query segmentation and classification. After that come specialised indices, query routing and tool selection, metadata, fine-tuned embeddings, and feedback loops (the "RAG flywheel"). The core rule: fix retrieval before tuning synthesis.
   - Why it matters: it gives the factory an operating method for each bot. Generate synthetic Q&A from the business's knowledge, measure recall@k, segment the failing queries, and route them. That maps directly onto automated per-bot evals.
   - Confidence: medium. The guide's content was seen via snippet. The RAG category page was fetched and lists a "RAG Master Series" speaker index dated 2025-09-11. The course is closed.

3. **RAG Master Series and speaker posts (jxnl.co RAG category)**
   - URL: https://jxnl.co/writing/category/rag/
   - Type: talk write-ups. Level: intermediate. Cost: free.
   - Publisher/author: Jason Liu, with guest speakers from Chroma, LanceDB, Augment, Glean and others.
   - Dates: 2025-09-11 batch. Accessed 2026-11-29.
   - What it teaches: practitioner lessons. Topics include chunking (Chroma), "Stop trusting MTEB" (custom eval sets), "The 12% RAG performance boost" (fine-tuning rerankers and embeddings, LanceDB), "Why grep beat embeddings" (Augment), and per-customer embedding models (Glean).
   - Why it matters: it backs up whether to fine-tune a reranker or embedder per tenant, and it argues for keyword or lexical fallback.
   - Confidence: medium, read via fetch, but only titles and blurbs. The "12%" figure was not verified; it is a talk claim.

4. **bge-reranker-v2-m3 model card (BAAI)**
   - URL: https://huggingface.co/BAAI/bge-reranker-v2-m3
   - Type: model card and docs. Level: practitioner. Cost: free (Apache-2.0).
   - Publisher/author: BAAI.
   - Dates: no update date shown on the card. Accessed 2026-11-29.
   - What it teaches: a 0.6B multilingual cross-encoder built on bge-m3. It shows FlagEmbedding, sentence-transformers `CrossEncoder` and Transformers usage. `normalize=True` maps scores to [0,1] with a sigmoid. Siblings are bge-reranker-v2-gemma (2B) and v2-minicpm-layerwise (2B, choose layers 8–40 for speed).
   - Why it matters: it is a small, permissively licensed, multilingual reranker that can sit next to a 4B generator on the same GPU. The normalised score can double as an "I don't know" threshold signal (a hypothesis, not a claim from the card).
   - Confidence: high on the facts, read in full. Benchmark numbers (BEIR, MIRACL) appear only as images and could not be extracted.

5. **Sentence-Transformers Cross-Encoder usage docs**
   - URL: https://sbert.net/docs/cross_encoder/usage/usage.html
   - Type: official library docs. Level: beginner to practitioner. Cost: free.
   - Publisher/author: Sentence-Transformers maintainers (Hugging Face).
   - Dates: copyright 2026, no version shown. Accessed 2026-11-29.
   - What it teaches: cross-encoders vs bi-encoders (more accurate, slower), the retrieve-then-rerank top-k pattern, `model.rank(query, passages)` and `predict()`, and sigmoid activation for 0–1 scores. The example uses cross-encoder/ms-marco-MiniLM-L6-v2, and Qwen/Qwen3-VL-Reranker-2B for multimodal.
   - Why it matters: it is the canonical reference for wiring the rerank step.
   - Confidence: high, read in full. The page itself gives no measured gains.

6. **Claude Citations API docs (Anthropic)**
   - URL: https://platform.claude.com/docs/en/build-with-claude/citations
   - Type: official API docs. Level: practitioner. Cost: free docs.
   - Publisher/author: Anthropic.
   - Dates: current (the page lists 2026 models; the example uses anthropic-version 2026-10-21). Accessed 2026-11-29.
   - What it teaches: three document types. Plain text and PDF are auto-chunked into sentences; custom content uses your blocks as-is. Citations come back as char, page or content-block locations with `cited_text`. `cited_text` is free on both output and later input. Citations work with prompt caching and are incompatible with structured outputs.
   - Why it matters: it is a design reference even though the factory runs Qwen, not Claude. Its design choices are worth copying: chunk-ID-level citation granularity, validated pointers instead of free-text quotes, and the tension between citations and strict JSON. The factory will hit the same tension with vLLM structured outputs.
   - Confidence: high, read in full. Anthropic's quality claim is unquantified: "significantly more likely to cite the most relevant quotes".

7. **ALCE: Enabling Large Language Models to Generate Text with Citations**
   - URL: https://arxiv.org/abs/2305.14627 (ACL Anthology 2023.emnlp-main.398; code: https://github.com/princeton-nlp/ALCE)
   - Type: paper and benchmark, peer-reviewed (EMNLP 2023). Level: advanced. Cost: free.
   - Publisher/author: Gao, Yen, Yu, Chen (Princeton).
   - Dates: 2023. Accessed 2026-11-29.
   - What it teaches: automatic metrics for fluency, correctness, citation recall and precision, which correlate with human judgement. Even the best models lacked full citation support about 50% of the time on ELI5.
   - Why it matters: it is the standard way to score "sources shown" per bot. Its citation recall and precision metrics can become a factory release gate.
   - Confidence: high on existence and venue, from snippets of the arXiv and Anthology pages. The paper was not read in full.

8. **HyDE: Precise Zero-Shot Dense Retrieval without Relevance Labels**
   - URL: https://arxiv.org/abs/2212.10496 (ACL 2023, 2023.acl-long.99; code: https://github.com/texttron/hyde)
   - Type: paper, peer-reviewed (ACL 2023). Level: advanced. Cost: free.
   - Publisher/author: Luyu Gao, Xueguang Ma, Jimmy Lin, Jamie Callan.
   - Dates: 2022-12-20 (arXiv), ACL 2023. Accessed 2026-11-29.
   - What it teaches: an LLM writes a hypothetical answer document. That document is embedded with an unsupervised encoder (Contriever) to retrieve real documents. It beats plain Contriever and is comparable to fine-tuned retrievers.
   - Why it matters: it is an option for vague customer queries. The cost is an extra generation call on the 4B model, and fabricated details could leak into the query. It is mostly superseded when a strong supervised embedder exists, which is a hypothesis to test.
   - Confidence: high, from snippet.

9. **RAG-Fusion: a New Take on Retrieval-Augmented Generation**
   - URL: https://arxiv.org/abs/2402.03367
   - Type: preprint (not peer-reviewed). Level: intermediate. Cost: free.
   - Publisher/author: Zackary Rackauckas (Infineon).
   - Dates: 2024-01-31, revised 2024-02-21. Accessed 2026-11-29.
   - What it teaches: generate multiple queries, retrieve for each, and fuse with RRF, where score = Σ 1/(rank+k).
   - Why it matters: it is the source for "multi-query + RRF". The evaluation is weak (manual judgement on one product chatbot).
   - Confidence: medium, from snippet. A follow-up preprint (arXiv 2603.02153, Dell, 2026) tests whether fusion actually helps end-to-end in production. That one is worth reading next.

10. **ColBERTv2: Effective and Efficient Retrieval via Lightweight Late Interaction**
    - URL: https://aclanthology.org/2022.naacl-main.272 (arXiv 2112.01488; code: stanford-futuredata/ColBERT)
    - Type: paper, peer-reviewed (NAACL 2022, pp. 3715–3734). Level: advanced. Cost: free.
    - Publisher/author: Santhanam, Khattab, Saad-Falcon, Potts, Zaharia.
    - Dates: 2022. Accessed 2026-11-29.
    - What it teaches: late-interaction retrieval with residual compression and denoised supervision. It reports state-of-the-art quality in and out of domain, with a 6–10x smaller index.
    - Why it matters: it is the middle option between a bi-encoder and a cross-encoder. It is relevant if per-tenant indices must stay small.
    - Confidence: high, from snippets of the Anthology, DBLP and arXiv pages.

**Top 4 picks for a builder:**
1. Jason Liu's guide (#2), for the method.
2. The DeepLearning.AI RAG course (#1), for structured fundamentals including hybrid and RRF.
3. The bge-reranker card and the Sentence-Transformers docs (#4, #5), to implement reranking.
4. ALCE together with the Claude Citations docs (#7, #6), to design and score citations.

## Key concepts and findings

| Claim | Source | Publisher | Date | Confidence | Class |
|---|---|---|---|---|---|
| Biggest mistake is tuning synthesis before verifying retrieval; start with synthetic data and precision/recall before real users exist | https://jxnl.co/writing/2025/01/24/systematically-improving-rag-applications/ | Jason Liu | 2025-01-24 | medium (snippet) | best-practice |
| Improvement path: synthetic testing → query segmentation → specialised indices → routing/tool selection → metadata → feedback loops | https://jxnl.co/writing/2024/11/04/how-to-improve-rag-applications-6-proven-strategies/ | Jason Liu | 2024-11-04 | medium (snippet) | best-practice |
| DeepLearning.AI RAG course teaches comparing BM25, semantic search and RRF, plus production evaluation (5 modules, ~26h) | https://www.deeplearning.ai/courses/retrieval-augmented-generation-rag | DeepLearning.AI | undated | medium (snippet; listings inconsistent) | concept |
| Cross-encoders are more accurate but slower than bi-encoders, so use them only to rerank a bi-encoder's top-k | https://sbert.net/docs/cross_encoder/usage/usage.html | Sentence-Transformers | ©2026 | high | best-practice |
| bge-reranker-v2-m3 is 0.6B, multilingual, Apache-2.0, built on bge-m3; `normalize=True` gives sigmoid 0–1 scores | https://huggingface.co/BAAI/bge-reranker-v2-m3 | BAAI | undated | high | version-compat |
| bge-reranker-v2-minicpm-layerwise lets you choose output layer 8–40 to trade accuracy for speed | https://huggingface.co/BAAI/bge-reranker-v2-m3 | BAAI | undated | high | concept |
| Claude Citations: plain text/PDF are sentence-chunked; custom content uses caller's blocks as citation units; recommended to put each RAG chunk in its own doc or use custom content | https://platform.claude.com/docs/en/build-with-claude/citations | Anthropic | current 2026 | high | best-practice |
| Citations are guaranteed to be valid pointers into supplied documents (API-parsed), and `cited_text` is not billed as output or later input tokens | same | Anthropic | current 2026 | high | concept |
| Citations are incompatible with structured outputs, because interleaved citation blocks conflict with strict JSON schema | same | Anthropic | current 2026 | high | version-compat |
| On ELI5, even the best models lacked complete citation support ~50% of the time | https://arxiv.org/abs/2305.14627 | Princeton / EMNLP 2023 | 2023 | high (snippet) | performance-number |
| ALCE automatic citation metrics correlate strongly with human judgements | same | Princeton / EMNLP 2023 | 2023 | medium (snippet) | concept |
| HyDE beats unsupervised Contriever and is comparable to fine-tuned retrievers across web search, QA, fact verification and non-English languages | https://arxiv.org/abs/2212.10496 | ACL 2023 | 2022/2023 | high (snippet) | performance-number |
| RAG-Fusion = multi-query + RRF, score 1/(rank+k); evaluated only by manual judgement on one industrial chatbot | https://arxiv.org/abs/2402.03367 | Infineon (preprint) | 2024-02-21 | medium | concept |
| ColBERTv2 cuts late-interaction index size 6–10x while reaching state-of-the-art in and out of domain | https://aclanthology.org/2022.naacl-main.272 | NAACL 2022 | 2022 | high | performance-number |

## Leads and gaps

- **Not verified this run (budget):**
  - Lewis et al. 2020 RAG (arXiv 2005.11401, believed NeurIPS 2020).
  - DPR (2004.04906, believed EMNLP 2020).
  - Gao et al. RAG survey (2312.10997, believed to be a preprint).
  - A BM25/hybrid primer.
  - These venues are unverified beliefs; one search would confirm them.
- **Not searched (budget):** Hamel Husain and Eugene Yan RAG posts, LlamaIndex and LangChain RAG learning docs, Pinecone learning center, Cohere and Jina rerank docs.
- **Measured rerank gain:** no primary-source number found this round. The Sentence-Transformers page has none, and the bge card's numbers are in images only. The "12% boost" (LanceDB talk on jxnl.co) is unverified. Round 1's Anthropic Contextual Retrieval is still the best-sourced rerank number.
- **Lead:** arXiv 2603.02153 (Dell, 2026, "Scaling RAG with RAG Fusion: Lessons from an Industry Deployment"). It reportedly tests whether multi-query + RRF helps end-to-end in production. Read it before adopting RAG-Fusion as a default; it may contradict the 2024 preprint.
- **Lead:** HF context-course and Chroma/LanceDB talk pages for per-tenant embedding fine-tuning.
- **Contradiction:** the DeepLearning.AI listings differ (5 vs 10 graded assignments, varying video counts, an `/alpha/` URL). The course may be mid-revision.
- **Design tension to carry into architecture:** citations are incompatible with structured outputs in Claude's API. A factory that emits JSON (answer + source IDs + handoff flag) via vLLM structured outputs needs its own scheme for citation granularity. The custom-content (chunk-index) pattern is the natural model.
