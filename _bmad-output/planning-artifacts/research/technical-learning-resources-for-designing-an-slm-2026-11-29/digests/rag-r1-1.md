# Digest: rag (round 1, agent 1)

Dimension: Retrieval and RAG learning resources for a factory that builds support bots on one shared fine-tuned ~4B Qwen model.
Accessed: 2026-11-29. Budget note: 8 distinct source touches for this dimension (4 full-page reads plus 4 searches with several sources each). Where only a search snippet was seen, confidence is lowered and marked.

## Resources

1. Introducing Contextual Retrieval | https://www.anthropic.com/news/contextual-retrieval | blog (engineering write-up with experiments) | intermediate | free | Anthropic | 2024-09-19 | accessed 2026-11-29 | Teaches how to prepend chunk-specific context before embedding and BM25 indexing, plus how hybrid search and reranking stack | It gives a measured ingestion-plus-retrieval recipe (context, then hybrid, then rerank) that a factory can apply the same way to every business corpus | high; vendor post (Anthropic sells the model that generates the context). Numbers come from Anthropic's own datasets. Over 12 months old, but it is a concept piece, not a library guide.

2. Evaluating Chunking Strategies for Retrieval | https://www.trychroma.com/research/evaluating-chunking | blog / technical report | intermediate-advanced | free | Chroma (Brandon Smith, Anton Troynikov) | 2024-07-03 | accessed 2026-11-29 | Teaches a token-level evaluation method (recall, precision, IoU) and compares recursive, token, semantic, cluster and LLM chunkers across sizes and overlaps | It is the clearest evidence-based answer to "what chunk size and overlap should the factory default to" | high for method; medium for transfer to support corpora (vendor research, specific datasets, n=5 retrieved chunks). Old (2024) but not superseded by anything found this run.

3. Seven Failure Points When Engineering a Retrieval Augmented Generation System | https://arxiv.org/abs/2401.05856 (full text: https://arxiv.org/html/2401.05856v1) | paper | intermediate | free | Barnett, Kurniawan, Thudumu, Brannelly, Abdelrazek | 2024-01-11 | accessed 2026-11-29 | Teaches a failure taxonomy drawn from three case studies (research, education, biomedical) | It gives the factory a checklist of what to test per generated bot | medium; the arXiv page shows no peer-reviewed venue (treat as a preprint). I read only the abstract page. The seven points are in the PDF/HTML and were not read this run.

4. Lost in the Middle: How Language Models Use Long Contexts | https://arxiv.org/abs/2307.03172 | paper | intermediate | free | Liu, Lin, Hewitt, Paranjape, Bevilacqua, Petroni, Liang | 2023-07-06 (v3 2023-11-20) | accessed 2026-11-29 | Shows that models use information at the start or end of the context better than information in the middle | It tells the builder to keep the context packed into a small model short and well ordered | high; peer-reviewed (TACL 2023 per arXiv page). Tested models predate current Qwen; the effect size on a 4B Qwen is unverified.

5. MTEB Leaderboard: User guide and best practices | https://huggingface.co/blog/lyon-nlp-group/mteb-leaderboard-best-practices | blog | beginner-intermediate | free | lyon-nlp-group on Hugging Face | date not captured | accessed 2026-11-29 | Teaches how to read the MTEB leaderboard and why top scores can mislead (leakage, statistical ties) | Embedding choice is a factory-wide decision, so leaderboard literacy matters | medium; seen through a search snippet only.

6. Maintaining MTEB: Towards Long Term Usability and Reproducibility of Embedding Benchmarks | https://arxiv.org/abs/2506.21182 | paper | advanced | free | MTEB maintainers | 2025-06 | accessed 2026-11-29 | Covers MTEB maintenance, reproducibility, and how training on near-benchmark data contaminates rankings | It is the primary source on how far to trust MTEB numbers | medium; preprint, seen through a search snippet only.

7. RTEB: An Overfitting-Resistant Benchmark for Embedding Model Evaluation | https://neurips.cc/virtual/2026/poster/139103 | paper (NeurIPS 2026 poster) | advanced | free | RTEB authors | 2026 | accessed 2026-11-29 | Describes a retrieval benchmark that keeps many datasets private to prevent test-set overfitting | It may be a better signal than public MTEB for choosing a retrieval embedder | medium; peer-reviewed venue per listing, seen through a search snippet only.

8. Sufficient Context: A New Lens on Retrieval Augmented Generation Systems (blog: "Deeper insights into retrieval augmented generation: The role of sufficient context") | https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/ | blog + paper (ICLR 2025 per snippet) | intermediate-advanced | free | Google Research | 2025 | accessed 2026-11-29 | Teaches judging whether retrieved context is enough to answer, and using that signal to decide when to abstain | This is the core design problem behind an "I don't know, let me hand you to a human" bot | medium; seen through a search snippet only. Peer-reviewed status taken from the snippet.

9. Honest AI: Fine-Tuning "Small" Language Models to Say "I Don't Know" | https://arxiv.org/abs/2410.09699 | paper | advanced | free | (authors not captured) | 2024-10 | accessed 2026-11-29 | Fine-tunes models under 10B to refuse when they lack an answer, combined with RAG (CRAG benchmark) | It speaks directly to a shared fine-tuned small model: abstention may need to be trained in, not just prompted | medium; preprint, seen through a search snippet only.

10. Abstention vs. hallucination under insufficient context | https://arxiv.org/abs/2411.06037 | paper | advanced | free | (authors not captured; appears to be the paper behind resource 8) | 2024-11 | accessed 2026-11-29 | Shows models hallucinate more than they abstain when context is insufficient, and that guided abstention helps | It gives evidence and a method for abstention gating | medium; seen through a search snippet only. The link to resource 8 is unverified.

11. Do RALMs know when they don't know? | https://arxiv.org/abs/2509.01476 | paper | advanced | free | (authors not captured) | 2025-09 | accessed 2026-11-29 | Treats refusal as a calibration problem and documents over-refusal | It warns that abstention training can overshoot into refusing answerable questions | medium; preprint, seen through a search snippet only.

12. Recent RAG surveys (candidates for "best recent survey") | https://arxiv.org/abs/2506.00054 (Sharma, 2025-05-28, "RAG: A Comprehensive Survey of Architectures, Enhancements, and Robustness Frontiers"); https://arxiv.org/abs/2503.10677 (Cheng et al., 2025-03-11, "A Survey on Knowledge-Oriented RAG"); https://arxiv.org/abs/2508.06401 (Brown, Roman, Devereux, 2025-08, systematic review of 128 highly cited studies, 2020 to May 2025) | paper (survey) | intermediate-advanced | free | various | 2025 | accessed 2026-11-29 | Map the RAG design space | They are a structured reading list once the basics are learned | low-medium; all preprints, seen through search snippets only. None has been vetted as "the best". The systematic review (2508.06401) has the most transparent method.

## Key concepts and findings (for plain-language explainers)

- Contextual Retrieval prepends a short, chunk-specific explanation (usually 50-100 tokens) to each chunk before both embedding and BM25 indexing | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | high | concept
- Retrieval failure rate (1 minus recall@20) fell 35% with contextual embeddings (5.7% to 3.7%), 49% with contextual embeddings plus contextual BM25 (to 2.9%), and 67% with reranking added (to 1.9%) | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | medium (vendor's own eval) | performance-number
- Anthropic's recommended pipeline retrieves about 150 candidates, reranks them (Cohere reranker tested), and passes the top 20; 20 chunks beat 5 or 10 in their tests | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | medium | best-practice. Caveat: they tested with a frontier model. Passing 20 chunks to a 4B model may conflict with "lost in the middle" and with small context budgets. Unverified for small models.
- Generating the context with a small model plus prompt caching cost about $1.02 per million document tokens (800-token chunks, 8k-token documents, Claude 3 Haiku) | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | medium | performance-number
- For knowledge bases under about 200k tokens (about 500 pages), Anthropic says to put the whole knowledge base in the prompt instead of using RAG | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | high (as stated) | best-practice. Caveat: this assumes a long-context frontier model, so it likely does not transfer to a ~4B model (my inference, unverified).
- Gemini Text 004 and Voyage embeddings performed best in Anthropic's tests | https://www.anthropic.com/news/contextual-retrieval | Anthropic | 2024-09-19 | low-medium (2024, models since superseded) | performance-number
- Popular chunking defaults can be poor. OpenAI's 800-token chunks with 400-token overlap gave 85.4% recall but only 1.5% precision/IoU, the weakest efficiency trade-off tested | https://www.trychroma.com/research/evaluating-chunking | Chroma | 2024-07-03 | high | performance-number
- A recursive character splitter at about 200 tokens with no overlap was consistently strong. A cluster-based semantic chunker at 200 tokens was best for precision and IoU (8.0% IoU; 34.0% precision_Ω). An LLM chunker (GPT-4o) gave the best recall (91.9%) | https://www.trychroma.com/research/evaluating-chunking | Chroma | 2024-07-03 | high | best-practice / performance-number
- Overlap mostly costs efficiency. It helped recall only with a small-context embedder (all-MiniLM-L6-v2 at 250 tokens: 82.4% with 125 overlap vs 77.1% without) | https://www.trychroma.com/research/evaluating-chunking | Chroma | 2024-07-03 | high | best-practice
- RAG systems can only really be validated in operation, and robustness evolves rather than being designed in up front | https://arxiv.org/abs/2401.05856 | Barnett et al. (preprint) | 2024-01-11 | medium | concept. Implication: the factory needs a per-bot feedback and eval loop after launch.
- Model performance drops sharply when the relevant information sits in the middle of a long context, even for long-context models | https://arxiv.org/abs/2307.03172 | Liu et al., TACL | 2023 | high | concept. Implication: pass fewer, better-ranked chunks and put the best ones first or last.
- MTEB rankings can be contaminated by models trained on data overlapping the benchmark. The example given is e5-mistral-7b-instruct, with a 95% "zero-shot" score suggesting about 5% overlap with training splits | https://arxiv.org/abs/2506.21182 | MTEB maintainers (preprint) | 2025-06 | medium (snippet) | concept
- The top nine models on the French MTEB leaderboard were statistically equivalent at p=0.05, so small leaderboard gaps are noise | https://huggingface.co/blog/lyon-nlp-group/mteb-leaderboard-best-practices | lyon-nlp-group / Hugging Face | unknown | medium (snippet) | concept
- A 2026 preprint reports that MTEB rankings are not robust to prompt choice, and that favorable prompts can move any studied model to first place | https://arxiv.org/html/2605.22544 | preprint | 2026 | low-medium (snippet, not read) | concept
- Best practice is to evaluate candidate embedders on your own private corpus (for the factory, a held-out set of real support Q&A) rather than trusting leaderboard order | search synthesis citing https://huggingface.co/blog/lyon-nlp-group/mteb-leaderboard-best-practices and https://www.zeroentropy.dev/concepts/mteb/ | mixed (zeroentropy is a vendor) | n/a | medium | best-practice
- RAG raises accuracy but can reduce a model's ability to abstain when it should. Open-source models hallucinate or abstain at high rates even when the context is sufficient | https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/ | Google Research | 2025 | medium (snippet) | concept
- For models under 10B, RAG alone did not significantly improve honest "I don't know" behavior; fine-tuning was needed, and the hybrid scored highest on CRAG | https://arxiv.org/abs/2410.09699 | preprint | 2024-10 | medium (snippet) | performance-number. Highly relevant to the shared fine-tuned 4B model.
- Guided abstention improved the share of correct answers among the questions models chose to answer by 2-10% (Gemini, GPT, Gemma) | https://arxiv.org/abs/2411.06037 | preprint | 2024-11 | medium (snippet) | performance-number
- Abstention training can cause over-refusal, where a model says "I don't know" even when the retrieved context contains the answer | https://arxiv.org/abs/2509.01476 | preprint | 2025-09 | medium (snippet) | concept

## Leads and gaps

Not retrieved this run. These are canonical items to verify next, listed from prior knowledge as hypotheses, not evidence:
- Lewis et al. 2020, original RAG paper (arXiv 2005.11401, NeurIPS 2020)
- Karpukhin et al. 2020, Dense Passage Retrieval (arXiv 2004.04906, EMNLP 2020)
- Khattab and Zaharia 2020, ColBERT (arXiv 2004.12832, SIGIR 2020), and ColBERTv2
- Microsoft GraphRAG paper and repo (arXiv 2404.16130)
- A Gao et al. RAG survey (arXiv 2312.10997)

I did not read any reranker primary sources (bge-reranker model cards, Cohere Rerank docs, Jina reranker docs). The only reranking number above is Anthropic's 49% to 67% failure reduction. That gap matters: the benefit of a reranker on top of a 4B generator is unmeasured here.

I did not read any query-rewriting source (HyDE, multi-query, RAG-Fusion).

Courses and educators were not retrieved: DeepLearning.AI RAG short courses, Jason Liu's RAG writing and course, Hamel Husain's and Eugene Yan's RAG and eval posts, the Pinecone and Weaviate learning centers, and the LlamaIndex/LangChain RAG docs. These are the most needed next step for "how a builder learns".

No source compared agentic RAG with classic RAG, or covered GraphRAG for support corpora.

No source covered RAG specifically for ~4B generators: how many chunks, context length limits, or citation formatting a 4B model can follow reliably. This is the biggest gap.

Grounded citations (showing sources) were not covered by any retrieved source. Lead: Anthropic citations API docs, and the "ALCE" citation-eval benchmark (Gao et al. 2023, unverified).

Contradiction to resolve: Anthropic recommends passing 20 chunks (frontier model), while "lost in the middle" and the 4B context budget argue for fewer. Chroma's tests used n=5. The factory should run its own sweep.

Chunking evidence is from 2024 (Chroma, Anthropic). I found no 2025-2026 follow-up that supersedes it, but I also did not search for one specifically.

The 2025 survey candidates were seen only as snippets. I have not picked the best one.
