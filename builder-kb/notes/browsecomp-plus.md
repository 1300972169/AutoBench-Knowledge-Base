---
title: "BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents"
short_name: BrowseComp-Plus
year: 2026
authors: Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)
tags:
  - Retrieval Corpus Construction
  - Ground Truth & Reference Solutions
category: 12-knowledge-retrieval-benchmark
one_liner: "Constructs a fixed 100K web snapshot corpus with hard negatives to keep deep-search benchmarks reproducible long term."
links:
  paper: https://aclanthology.org/2026.acl-long.1023/
  code: https://github.com/texttron/BrowseComp-Plus
  blog: https://texttron.github.io/BrowseComp-Plus/
  dataset: https://huggingface.co/datasets/Tevatron/browsecomp-plus
---

# BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents

**English** | [中文](./browsecomp-plus.zh.md)

> **Overview**: Addressing three core failures of live-web search evaluation—dynamic web drift, search-time data contamination, and uncontrollable black-box commercial search APIs—BrowseComp-Plus applies reverse-engineered evidence mining, human text-span verification, and sub-query hard-negative mining to OpenAI BrowseComp (1,266 tasks), distilling **830 solvable multi-hop deep-search tasks** over a **fixed offline corpus of 100,195 documents**. It supports disentangled dual-track evaluation for both end-to-end agents (Accuracy, Evidence Recall, Search Calls, Calibration Error, Citation Recall) and standalone retrievers under the Cranfield/TREC paradigm (Evidence & Gold `qrels`). Experiments prove that stronger retrievers (upgrading BM25 to Qwen3-Embedding-8B) not only lift GPT-5 accuracy from 55.90% to 70.12% (and more than double Sonnet 4 / Opus 4 accuracy), but simultaneously reduce search rounds and API cost.

## 1. Overview

Conventional deep-search agent benchmarks (such as original BrowseComp, BrowseComp-ZH, and MedBrowseComp) call live black-box Web Search APIs, causing two foundational evaluation failures:
1. **Loss of Fairness and Reproducibility**:
   - **Dynamic corpus drift and search-time data contamination**: Web pages are added, modified, or deleted over time, and answers to benchmark problems leak onto publicly indexed pages (the authors cite Han et al., 2025 showing 3% answer leakage for Humanity's Last Exam on HuggingFace alone).
   - **Opaque retrieval algorithms**: Commercial APIs employ distinct ranking pipelines that update silently, confounding "model reasoning ability" with "search engine quality" inside end-to-end scores.
2. **Non-Attributable Retrieval Contributions (Disentanglement)**: As LLM capabilities surge, the community debates whether strong retrievers still yield meaningful gains; under black-box Web APIs, researchers can neither hold the agent fixed to compare retrievers nor hold the retriever fixed to compare agents fairly.

**Methodological Positioning**: Extends the classical Information Retrieval **Cranfield paradigm** to multi-turn agentic deep search by replacing the live web with a **fixed, human-verified, hard-negative-enriched 100K offline document collection**, exposed through a standardized function-calling interface (defaulting to `top_k=5` truncated to the first 512 tokens per document, with an ablation adding a `get-document` full-text reading tool).

### Key Empirical Findings

1. **Retrievers Remain a Primary Bottleneck for Modern Deep-Search Agents—Improving Both Accuracy and Cost**:
   - Table 1 shows large gains for every model when upgrading from BM25 to Qwen3-Embed-8B: GPT-5 climbs from 55.90% → **70.12%** (search calls 23.23 → 21.74; API cost \$400.36 → \$360.71); o3 rises from 49.28% → 63.49% (\$836.35 → \$740.79); Sonnet 4 jumps from 14.34% → 36.75%; Opus 4 rises from 15.54% → 36.14% (a single full benchmark pass costs \$1,842–\$2,044); the strongest open model `gpt-oss-120B-high` improves from 28.67% → **42.89%** (outperforming Opus 4); meanwhile `Qwen3-32B` and `SearchR1-32B` reach only 3.49%/3.86% → 10.36% (averaging just 0.9–1.7 search calls).
   - **Live-web reference comparison**: GPT-5 paired with the Google Search API scores 59.9% (Figure 1), below its 70.12% on the offline corpus paired with Qwen3-Embed-8B.
2. **Agents Trade Search Steps and Reasoning Depth for Accuracy, While Retrievers, Rerankers, and Reading Tools Stack Additively**:
   - **Reasoning-budget scaling (Table 4)**: With Qwen3-Embed-8B, scaling `gpt-oss-20B` from low → medium → high lifts accuracy from 13.37% → 29.88% → 34.58%, evidence recall from 17.37% → 41.31% → 49.29%, and search calls from 1.87 → 13.64 → 23.87, while lowering calibration error from 36.34% to 27.81%.
   - **Reranking gains (Appendix C, Tables 5–6)**: Stacking Qwen3-8B Top-20 reranking on top of Qwen3-Embed-8B boosts GPT-4.1 end-to-end accuracy from 35.42% to **47.11%** and `gpt-oss-20B-high` from 34.58% to **40.24%**; in standalone retrieval, Top-100 reranking with Qwen3-32B increases Evidence Recall@5 by +20.5 percentage points.
   - **Full-text reading tool (Table 3)**: Adding `get-document` lifts GPT-4.1 accuracy from 35.42% → **43.61%** (averaging 1.85 full-doc reads), whereas `Qwen3-32B` inches from 10.36% → 11.69% (averaging only 0.27 calls), showing weak tool-use competence caps tool gains.
3. **Retrieving ≠ Citing**: Across all models, Citation Recall lags markedly behind Search Recall (e.g., `gpt-oss-120B-high` achieves 52.63% recall but only a 55.73% Cited Ratio; Opus 4 achieves 50.84% recall with a 72.13% Cited Ratio).
4. **Broad Ecosystem Reuse**: Adopted by NVIDIA Nemotron 3.5 release evaluations, Databricks KARL, and HarnessOpt-Bench (where HarnessOpt-Bench reports baseline vs. best off-the-shelf harness accuracy of 46.2% vs. 70.1% under a fixed model).

### Limitations & Boundaries

- **Unavoidable False Negatives**: Exhaustively annotating all 100K documents is infeasible, so unlabeled pages containing valid evidence may exist.
- **Collection Model Bias (o3 Selection Bias)**: Initial clue URLs are proposed by OpenAI o3, potentially skewing toward pages easily surfaced by o3 (despite human edits and supplementary search).
- **Static Plain-Text Boundary**: Includes only static text extracted by Trafilatura—excluding interactive web apps, multimodal charts, unparsed PDFs, and tasks requiring live APIs (such as map distance measurement).
- **Short-Answer Scope**: Although citation recall is introduced, evaluation centers on short-answer verification and does not yet cover holistic grading of open-ended long-form reports.

## 2. Task, Environment & Data Construction

Balancing end-to-end evidence completeness, realistic distractor difficulty, and tractable academic compute, BrowseComp-Plus implements a four-stage pipeline: **reverse-engineered evidence mining → human span verification → sub-query hard-negative mining → Oracle solvability verification**:

1. **Stage 1: Answer-Conditioned Reverse Evidence Mining**:
   - Starting from all **1,266** BrowseComp QA items, the authors give web-enabled **OpenAI o3** both the question and ground-truth answer, instructing it to output a three-column table: `clue` × `url` × `evidence` (verbatim source excerpt).
   - o3 fails on 124 items (formatting errors or low-confidence refusals). For the remaining 1,142 items, pages are crawled with Selenium and parsed via Trafilatura; 137 tasks with any hallucinated or unscrapeable URL are discarded to prevent broken reasoning chains, leaving **1,005** tasks for human verification.
2. **Stage 2: Mandatory Span-Grounded Human Solvability Verification**:
   - 14 university students from an IR research group (including 6 current or graduated IR PhDs) completed a 1-hour training set plus a 40-minute edge-case video, investing **> 400 human hours** in total.
   - Annotators faced two strict rules: (1) rather than merely clicking approve, they had to **explicitly highlight supporting text spans** in the crawled page body for every clue; and (2) confirm that a human could derive the answer **completely and without external dependencies** from the collected documents, while marking semantic `gold_docs`. Whenever o3's URLs fell short, annotators were required to search manually online for at least 20 minutes before rejecting a task.
   - Quality control: 10 randomly sampled tasks per annotator were cross-reviewed in group meetings, achieving **> 80%** inter-annotator agreement; any annotator exhibiting systematic errors had to redo their entire batch.
   - **Original benchmark defects eliminated (Appendix A)**: Only **830** of 1,005 tasks passed verification (82.6% pass rate), exposing three recurring classes of broken original BrowseComp items: (a) **factual errors / entity-name conflation** (e.g., merging an author and an actor who share a name into one person); (b) **heavy reliance on external dynamic tools** (42 tasks required repeated Google Maps distance checks that static pages cannot replace); and (c) **multiple valid answers / format ambiguity** (13 tasks such as multi-author forum handles recording only one username).
3. **Stage 3: Sub-Query Decomposition Hard-Negative Mining**:
   - GPT-4o decomposes each complex question into an average of ~**7 standalone, de-pronominalized sub-queries** (prompt in Figure 6). Each sub-query fetches up to 100 Google results via SerpAPI, scraped and parsed via the same Selenium + Trafilatura pipeline and deduplicated into a challenging distractor pool.
4. **Final Corpus Statistics and Design Checks**:
   - Total corpus: **100,195** documents covering **830** tasks, averaging **6.1** evidence docs, **2.9** gold docs, and **76.28** hard negatives per query; mean document length is **5,179.2 words / 32,296.2 characters**.
   - **Truncation coverage check**: Figure 3(b) verifies that when truncated to the first 512 tokens, **86.5%** of tasks still contain the answer in at least one gold document.
   - **Oracle solvability check (Section 5.3)**: Feeding all positive documents directly to a non-reasoning model (**GPT-4.1**) achieves **93.49%** accuracy; manual inspection of every remaining 6.51% error confirms evidence completeness and attributes all misses to GPT-4.1 reasoning errors, experimentally certifying closed-loop corpus solvability.
   - **Corpus-scale robustness check (Appendix D)**: Merging the 100K corpus with FineWeb-edu 10BT expands scale nearly 100× to **9,771,311** documents. BM25 rises slightly due to improved IDF estimation, while dense retrievers dip slightly as unlabeled pages enter top ranks—yet **all relative rankings across retrievers and agents remain unchanged**, validating the 100K hard-negative corpus as a cost-effective proxy environment.

## 3. Takeaways for Benchmark Construction (Builder)

- **Answer-Conditioned Reverse Evidence Mining + Sub-Query Hard-Negative Synthesis**: To convert hard live-web tasks into a controlled offline sandbox, combine "answer-conditioned reverse clue-to-URL mining with a strong search model + mandatory human span verification and manual backfilling + LLM de-pronominalized sub-query SerpAPI hard-negative scraping." A ~100K hard-negative corpus preserves the discrimination and relative rankings of a 10M-document collection.
- **Two-Tier Ground-Truth Annotation (`evidence_docs` vs. `gold_docs`) with Semantic Attribution**: Distinguish reasoning-chain support documents from documents semantically containing the final answer—explicitly rejecting brittle substring matching (so counting or date/format paraphrases still qualify as gold)—enabling both end-to-end agent and standalone retriever benchmarking.
- **Truncation-Coverage Auditing and Tiered Tool Interfaces**: Before fixing tool-return budgets (such as top-5 × 512 tokens), plot the answer-coverage curve (86.5%), expose extensible tool hooks (`get-document` / browsing tools), and publish trajectories to lower community reproduction costs (a single frontier full pass costs \$400–\$2,044).
- **Obfuscated Release Against Pretraining Contamination**: Apply lightweight encryption/obfuscation to published static queries and document text alongside a one-command decryption script during evaluation so web crawlers cannot directly ingest benchmark contents into downstream pretraining corpora.

### Implications for Closed-Loop Evolution

- **Environment Decoupling Is a Prerequisite for Automated Agent Optimization**: BrowseComp-Plus supplies `HarnessOpt-Bench` and joint retriever–agent optimization (RL / federated search orchestration) with a deterministic, low-cost local feedback loop—avoiding huge Web Search API bills and non-reproducible web drift—confirming that Auto-Research loops must first freeze and localize environments to sustain reliable evolutionary ratchets.

## 4. Primary Sources & Provenance

- Collection Provenance: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 1, BrowseComp-Plus)
- Published Paper (ACL 2026 Long Papers): <https://aclanthology.org/2026.acl-long.1023/> (preprint: `arXiv:2508.06600`)
- Official Code & Evaluation Specification: <https://github.com/texttron/BrowseComp-Plus> (including `docs/llm_as_judge.md`)
- Project Page & Dataset: <https://texttron.github.io/BrowseComp-Plus/> · <https://huggingface.co/datasets/Tevatron/browsecomp-plus>
