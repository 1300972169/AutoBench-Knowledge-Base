---
title: 'FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents'
short_name: FreshStack
year: 2025
authors: Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)
tags:
- Rubric Design
- Solvability & Grader Self-Checks
category: 12-knowledge-retrieval-benchmark
one_liner: Decomposes answers into Grading-Notes nuggets, filters unsupported queries, and evaluates RAG with Coverage@20 and strict accuracy.
links:
  paper: https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html
  code: https://github.com/fresh-stack/freshstack
  blog: https://fresh-stack.github.io/
  dataset: https://huggingface.co/datasets/freshstack/queries-oct-2024
---

# FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents

**English** | [中文](./freshstack.zh.md)

> **Overview**: Existing IR/RAG benchmarks (BEIR, MS MARCO, Natural Questions, CodeSearchNet) suffer from three chronic flaws: shallow search-box queries, tasks artificially simplified for retrieval, and static staleness leading to leaderboard overfitting and contamination. Proposed by the University of Waterloo and Databricks (NeurIPS 2025 Datasets & Benchmarks Track), **FreshStack** is a **periodically refreshable, cross-domain, fully automated benchmark construction framework**. It extracts high-voted Stack Overflow questions with accepted answers across 5 post-2023 niche technical domains (LangChain, YOLO v7/v8, Laravel 10/11, Angular 16/17/18, Godot4; 672 queries total, averaging 350–500 tokens with code and error logs), clones fixed snapshots of co-occurring GitHub repositories into a ~272K-chunk corpus, decomposes reference answers into atomic factual **Nuggets** (3.0–3.5 per query) using GPT-4o, and builds candidate pools via **multi-model ensemble fusion + answer/nugget-driven Oracle pooling** labeled with binary Nugget-level Support via GPT-4o. Total API cost across all 5 domains is just **\$260–\$275** (versus 1,000+ hours / \$19K–\$20K for equivalent human annotation). Using diversity-aware retrieval metrics (**`α-nDCG@10`**, **`Coverage@20`**, **`Recall@50`**) and end-to-end RAG metric **`A_strict`**, FreshStack reveals that single dense retrievers lag far behind Oracle upper bounds, 4-model fusion consistently wins, and top commercial rerankers (Voyage `rerank-2`) actually degrade performance in 2 of 5 domains (Laravel and Angular).

## 1. Overview

The authors diagnose three structural failures in traditional RAG/IR evaluation:
1. **Absence of realistic complex long queries**: Legacy benchmarks feature short search keywords or crowd-sourced extractive questions, failing to reflect the 350–500-token queries real developers submit to RAG systems (interleaving natural language, full code snippets, and stack traces).
2. **Artificially easy "built-for-RAG" questions**: Many RAG datasets synthesize questions backward from existing documents, implicitly guaranteeing single-document retrievability—in stark contrast to production settings where an authentic community troubleshooting issue must be resolved across multiple repositories of docs and source code.
3. **Contamination, overfitting, and staleness in static general benchmarks**: Once published, mainstream general-domain benchmarks are rapidly absorbed into pretraining corpora and saturated (as seen with BEIR).

**Core Idea**: Rather than releasing a static one-off test set, build a **low-cost, quarterly-refreshable automated benchmark generation pipeline (FreshStack)** anchored on **niche technical ecosystems launched or major-versioned after 2023**, bridging real community Q&A (Stack Overflow accepted answers) with official documentation and source trees (GitHub snapshots), and refining coarse query-document relevance into **atomic fact-level binary support judgments (Nugget-level Support)**.

### Key Experimental Findings (Tables 2, 4, 5, 7)

1. **Pooling Strategy Comparison: Oracle Nuggets Dominate, and Lexical BM25 Is Irreplaceable (Table 2)**:
   - Oracle pooling decisively outperforms Inference pooling across the board, with **Stack Overflow Nuggets + 4-model fusion** achieving the highest pooling quality in 4/5 domains (e.g., LangChain `α-N@10=0.519, C@20=0.881`; YOLO `α-N@10=0.601, C@20=0.876`). Within Inference settings, **GPT-4o Sub-Questions** outperforms Closed-Book HyDE in 4/5 domains.
   - **Unique value of BM25**: Among single-model Oracle retrievers, lexical **BM25 beats every neural dense model on `α-nDCG@10` across all 5 domains** thanks to exact matching on code identifiers, API names, and error literals—proving that judgment pooling must never omit lexical retrieval.
2. **Large Headroom for Off-the-Shelf Retrievers; 4-Model Fusion Consistently Leads (Table 4 & Table 7)**:
   - Retrieving with raw Stack Overflow queries alone leaves every single retriever and fusion+rerank pipeline far behind the Oracle ceiling (e.g., LangChain best fusion+rerank `α-N@10=0.397 / C@20=0.729 / R@50=0.501` vs. Oracle Nuggets `0.519 / 0.881 / 0.655`; Godot4 `0.340 / 0.627 / 0.545` vs. Oracle `0.476 / 0.814 / 0.719`).
   - 4-model fusion clearly beats every constituent single model across nearly all domains and metrics. Appendix Table 7 further evaluates 17 newer models: **Qwen3-Embedding-8B** performs best, even surpassing 4-model fusion on YOLO (`α-N@10=0.393`) and Godot4 (`0.307`), while the compact code-specific model `CodeRankEmbed` ranks last (`0.075–0.146`).
3. **Counterintuitive Finding: A Strong Neural Reranker Hurts Performance in 2/5 Domains (Section 6.1, Table 4)**:
   - Reranking Top-100 results with **Voyage `rerank-2`** (16K context) strongly boosts a weak BM25 first stage across all 5 domains; however, when layered on top of strong dense retrievers (BGE Gemma-2, Voyage-large-2, and 4-model fusion), it improves Python-heavy LangChain, YOLO, and Godot4 yet causes **across-the-board regressions on Laravel (PHP) and Angular (TypeScript)** (e.g., Fusion `α-N@10` drops from `0.426` to **`0.319`** on Laravel and from `0.385` to **`0.318`** on Angular), highlighting language/distribution fragility under strong first-stage retrieval (echoing Jacob et al., 2024, *Drowning in Documents*).
4. **RAG Generation Experiments: Oracle Context Drives Quality and Exposes Cutoff-Date Contamination (Section 6.2, Table 5)**:
   - Except on YOLO, feeding Oracle-retrieved context produces substantially higher end-to-end $A_{\text{strict}}$ than standard retrieval or closed-book generation.
   - **Contamination warning**: **GPT-4.1** (June 2024 knowledge cutoff) outperforms **GPT-4o** (October 2023 cutoff) across every domain in closed-book mode (e.g., LangChain closed-book $A_{\text{strict}}$ `0.564` vs. `0.524`; Laravel `0.621` vs. `0.574`), because June 2024 spans the entire posting window of the test queries—empirically proving that static benchmarks inevitably contaminate as knowledge cutoffs advance and require continuous rolling refresh via FreshStack.
5. **Broad Community Adoption**: Integrated into HuggingFace's official **RTEB** retrieval leaderboard, and directly reused by Databricks **KARL** (§2) across its 203 LangChain queries for end-to-end RAG answer evaluation.

### Limitations & Boundaries

- **16.6% residual support-labeling error in GPT-4o**: Human calibration was conducted by a single annotator (the first author) on 60 LangChain queries; cross-domain multi-annotator agreement across all 5 domains remains unverified, and closed-source GPT-4o version drift affects exact pipeline reproducibility.
- **Does not inherently prevent future data contamination**: Both Stack Overflow and GitHub are publicly crawlable, so contamination resistance depends entirely on disciplined quarterly retirement of aging domains and ingestion of newly emerging ones.
- **Sample attrition and tail-coverage blind spots from aggressive filtering**: Dropping every query containing any unsupported nugget removes **34.2%** of candidates; while this guarantees high signal-to-noise ratio, it may discard the hardest long-tail queries that current pooling retrievers failed to surface (requiring periodic backfilling as retrievers improve).
- **Shallow end-to-end RAG evaluation**: End-to-end generation scores only nugget recall ($A_{\text{strict}}$), without penalizing verbosity, hallucinations, missing citations, or non-executable code.

## 2. Evaluation & Verification Mechanisms

FreshStack shifts evaluation from traditional document-independent relevance to **atomic-fact (Nugget) coverage and redundancy-penalized diversity**, spanning both retrieval and end-to-end RAG generation (paper §3.5, §4.3, §5.2, Appendix B, and `freshstack/retrieval/evaluation.py`):

1. **Why Nugget-Level Support Replaces Coarse Query-Document Relevance**:
   - Because FreshStack queries span 350–500 tokens of interleaved prose and code, asking humans or LLMs to assign continuous relevance scores to a `(long query, 2048-token code chunk)` pair yields high disagreement (a chunk may resolve only half an error or show only a migration example).
   - Decomposing the accepted Stack Overflow answer into short, objective, unambiguous atomic facts (Nuggets—such as an import path, initialization argument, or function call fix) collapses grading into binary fact verification: **does this document chunk sufficiently support this nugget (Yes/No)?**
   - **Batched CoT for cost efficiency**: A single GPT-4o (`temperature=0.1`) call jointly evaluates all nuggets of a query against Top-$k$ ($k \le 20$) candidate chunks (reducing call complexity from $n \times k$ to $n + k$) using Chain-of-Thought prompting.
2. **Three Retrieval Metrics (Balancing Ranking, Coverage, and Diversity)**:
   - **`α-nDCG@10`**: Adopts Clarke et al.'s (2008) diversity-aware ranking metric, applying a $(1-\alpha)$ geometric decay penalty to subsequent documents covering already-seen nuggets—forcing retrievers to surface **all distinct required facts** within Top-10 rather than returning 10 redundant chunks repeating one fact.
   - **`Coverage@20`** (newly introduced): Average fraction of a query's total nuggets covered by the union of its Top-20 retrieved chunks:
     $$\text{Coverage}@k = \frac{1}{|Q|} \sum_{q=1}^{|Q|} \frac{\left|\bigcup_{i=1}^{k} \text{Nuggets}(d_{q_i})\right|}{|\text{Nuggets}(q)|}$$
   - **`Recall@50`**: Classic Top-50 document recall, treating any chunk supporting at least 1 nugget as relevant.
3. **End-to-End RAG Generation Metric (`All Strict`, $A_{\text{strict}}$)**:
   - Follows the TREC 2024 RAG Track AutoNuggetizer framework (Pradeep et al., 2025): concatenates Top-20 retrieved chunks into an LLM to generate an answer, then classifies each nugget into three levels (`support` / `partial_support` / `no_support`), awarding $p_i = 1$ strictly for `support` (0 otherwise) and computing $A_{\text{strict}} = \frac{\sum_i p_i}{|\text{Nuggets}|}$.
4. **Expert Human Calibration Audit (Section 5.2, Table 3)**:
   - An ML research expert (the first author) randomly audited **60 LangChain queries** to calibrate both stages of GPT-4o auto-labeling:
     - **Nugget generation quality**: Precision **90.1%** (9.9% minor or redundant errors—nearly 50% occurring in the very last nugget of a list), Recall **96.6%** (only 3.4% missed key points), and Groundedness **96.4%** (only 3.6% hallucinated).
     - **Nugget-document support precision** (3-tier human audit of 1 positive doc per query): Relevant **71.7%**, Partially Relevant **11.7%** (83.4% valid relevance combined), and Non-Relevant false positives **16.6%** (primarily when a chunk covers only part of a nugget, nugget wording is ambiguous, or lexical overlap lacks semantic answer utility).

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Atomic-Fact (Nugget) Dimensionality Reduction for Long, Complex Tasks**: When prompts run hundreds of tokens with multiple sub-requirements (e.g., debugging + migration config), holistic query-document or query-answer relevance scoring is noisy and ambiguous. Decomposing reference solutions into Grading-Notes-style atomic nuggets and judging binary `support` per nugget sharply reduces judge variance while enabling $n+k$ batched inference savings.
- **Joint Diversity + Coverage Metrics Over Single-Facet Relevance**: Evaluating retrieval and evidence gathering with `α-nDCG@k` (penalizing duplicate fact coverage) alongside `Coverage@k` (measuring atomic requirement coverage) blocks retrievers from gaming classic Recall/nDCG with 10 near-duplicate chunks.
- **Three-Metric Quantitative Audit for Automated Rubric/Nugget Generators**: Audit LLM-generated rubrics or nuggets via FreshStack's `(Precision, Recall, Groundedness)` human sampling protocol (tracking hallucinated items $A$, redundant/minor items $B$, and missed points $C$), paying special attention to **tail-position nugget redundancy** (empirically accounting for nearly 50% of precision errors).
- **Knowledge-Cutoff Contamination Probe**: Comparing closed-book score jumps across models with distinct knowledge cutoffs (e.g., GPT-4o Oct-2023 vs. GPT-4.1 Jun-2024) quantitatively diagnoses temporal window contamination in public-source benchmarks.

### Broader Implications for Closed Loops & Calibration

- **Automated Search Target for Reranker Failure Boundaries**: FreshStack exposes systematic negative transfer from a frontier commercial reranker on specific languages/frameworks (PHP/Laravel, TypeScript/Angular) atop strong dense retrievers—offering a ready-made, high-SNR proving ground for Auto-Research on adaptive reranker routing (knowing when to skip reranking) and multilingual code reranker fine-tuning.
- **Living Benchmark Operations**: Keeping per-batch synthesis under \$300 enables AutoBench to evolve from one-shot static releases into an evergreen pipeline that retires aging domains as model cutoffs advance and continuously onboards newly emerging tools and frameworks.

## 4. Primary Sources & Provenance

- Original collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 4, FreshStack)
- Paper (NeurIPS 2025 Datasets & Benchmarks Track): <https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html> (Preprint: `arXiv:2504.13128`)
- Project website & live leaderboard: <https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- Dataset & evaluation code: <https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024> · <https://github.com/fresh-stack/freshstack>
