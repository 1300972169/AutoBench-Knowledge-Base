---
title: 'FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents'
short_name: FreshStack
year: 2025
authors: Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)
tags:
- Retrieval Corpus Construction
- Ground Truth & Reference Solutions
category: 12-knowledge-retrieval-benchmark
one_liner: Automated RAG benchmark generator for emerging tech domains using fixed GitHub snapshots and multi-retriever pooling for ~USD 270.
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

## 2. Task, Environment & Data Construction

FreshStack's five-stage automated pipeline (Figure 2) transfers directly without modification to any "community Q&A + authoritative technical corpus" setting (internal forums, Stack Exchange sites, enterprise wikis):

1. **Stage 1 — Emerging Niche Domain Selection & High-Quality QA Extraction**:
   - Selects only Stack Overflow tags created or major-versioned after 2023 with $\ge 50$ posts (following the TREC low-variance minimum query count convention), spanning 5 complementary ecosystems: **LangChain** (ML, 203 queries), **YOLO v7 & v8** (CV, 57), **Laravel 10 & 11** (backend, 184), **Angular 16–18** (frontend, 129), and **Godot4** (game dev, 99), totaling **672 queries** (all posted January 2023–June 2024, drawn from the October 2024 Stack Overflow XML archive).
   - **Strict quality gate**: Retains only high-voted questions with an **Accepted Answer**. Between 43.5% and 83.3% of questions and 51.1% and 71.9% of answers contain inline code snippets, and questions are substantially longer than answers (mean 350–497 tokens vs. 156–263 tokens).
2. **Stage 2 — Co-Occurring Tag-Driven Multi-Repository Snapshot Corpus Construction**:
   - Counts **Top-$k$ co-occurring tags** on domain Stack Overflow posts to identify ecosystem companion repositories (e.g., LangChain includes 10 repos beyond `langchain`/`langchainjs`, such as `chroma`, `openai-python`, `llama_index`, and `transformers`), manually confirms GitHub URLs, and performs `git clone` snapshots pinned to a unified date (**October 22, 2024**).
   - Traverses directory trees to parse all text and source files (skipping images, video, audio, `.bin`, and `.csv`), chunks files to **$\le 2048$ tokens**, and assigns unique IDs `repo/filepath_start_end` to prevent cross-repo filename collisions (e.g., `requirements.txt`). Corpus sizes range from 25,482 chunks (Godot4) to 117,288 chunks (Angular), totaling **271,842 chunks**.
3. **Stage 3 — Grading-Notes-Style Automated Nugget Generation**:
   - Uses Databricks' **Grading Notes prompt style** (Liu et al., 2024) with GPT-4o to decompose each `(question, accepted answer)` pair into self-contained atomic facts, averaging **3.0–3.5 nuggets per query**.
4. **Stage 4 — Inference × Oracle Multi-Strategy Four-Model Fusion Pooling (Judgment Pooling)**:
   - To eliminate single-retriever *sampling holes* and model-family bias, combines 4 heterogeneous baseline retrievers—**BM25** (Pyserini), **BGE-multilingual-Gemma2 (9B)**, **E5-Mistral-7B**, and **Voyage-large-2 (16K)**—via normalized score summation over each retriever's Top-100 (Ensemble Fusion), merging fused Top-20 pools across the original query and 4 query-rewriting settings:
     - **Inference pool**: (i) Original question; (ii) GPT-4o Sub-Questions (query decomposition); (iii) GPT-4o Closed-Book Answer (HyDE-style);
     - **Oracle pool (leveraging known answers to surface evidence)**: (iv) Direct retrieval with the Stack Overflow Accepted Answer; (v) Retrieval with concatenated GPT-4o Nuggets.
5. **Stage 5 — Aggressive Solvability Post-Filtering (Eliminating Unsupported Queries)**:
   - After GPT-4o binary Nugget-level Support annotation, enforces a two-tier hard filter: (1) drops queries with zero supporting documents anywhere (**11.8%** removed on average); and (2) **aggressively drops any query containing even a single nugget with zero supporting documents** (**34.2%** removed on average), guaranteeing that every retained atomic fact is verifiable within the closed GitHub snapshot (retained nuggets average 2.9–5.7 positive docs each; queries average 5.9–10.9 positive docs).
6. **Extreme Cost Efficiency (Section 4.2)**:
   - Constructing all 5 domains (1,149 initial candidate queries × 57,450 document pairs) costs only **\$260–\$275** in GPT-4o API fees (\$10–\$15 for nugget generation + \$250–\$260 for support labeling)—nearly a **70× cost reduction** compared to equivalent human annotation (~1,000–1,060 hours at \$20/h = **\$19,000–\$20,000**), making periodic rolling refresh economically practical.

## 3. Takeaways for Benchmark Construction (Builder)

- **Low-Cost, Roll-Over Automated Pipeline Bridging Community Q&A and Official Snapshots**: At ~\$270 per full multi-domain batch, automating the chain "high-voted emerging-tech Q&A → co-occurring tag repo discovery → pinned-date corpus chunking → Grading-Notes nuggetization → heterogeneous + Oracle fusion pooling → binary support filtering" simultaneously delivers **authentic user pain points, anti-saturation difficulty, and periodic contamination refresh**.
- **Oracle-Assisted Pooling + Lexical/Dense Heterogeneity Prevents Sampling Holes**: When building ground-truth evidence pools, legitimately exploit reference answers/nuggets for Oracle retrieval, and **always blend BM25 with diverse dense encoders**—pure neural pooling misses large swaths of exact API-symbol and stack-trace matches.
- **Full-Nugget Supportability Hard Gate**: Enforcing "zero corpus support for any single atomic fact disqualifies the entire query" (despite ~34% candidate attrition) prevents unsolvable items that secretly depend on external undocumented knowledge.

### Broader Implications for Closed Loops & Evolution

- **Automated Search Target for Reranker Failure Boundaries**: FreshStack exposes systematic negative transfer from a frontier commercial reranker on specific languages/frameworks (PHP/Laravel, TypeScript/Angular) atop strong dense retrievers—offering a ready-made, high-SNR proving ground for Auto-Research on adaptive reranker routing (knowing when to skip reranking) and multilingual code reranker fine-tuning.
- **Living Benchmark Operations**: Keeping per-batch synthesis under \$300 enables AutoBench to evolve from one-shot static releases into an evergreen pipeline that retires aging domains as model cutoffs advance and continuously onboards newly emerging tools and frameworks.

## 4. Primary Sources & Provenance

- Original collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 4, FreshStack)
- Paper (NeurIPS 2025 Datasets & Benchmarks Track): <https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html> (Preprint: `arXiv:2504.13128`)
- Project website & live leaderboard: <https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- Dataset & evaluation code: <https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024> · <https://github.com/fresh-stack/freshstack>
