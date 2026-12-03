---
title: "BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents"
short_name: BrowseComp-Plus
year: 2026
authors: Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)
tags:
  - Task Authenticity & Anti-Leakage
  - Judge Calibration & Alignment
category: 12-knowledge-retrieval-benchmark
one_liner: "Anchors BrowseComp to 100K human-verified static documents and uses an open-weight judge to disentangle reasoning from retrieval."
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

## 2. Evaluation & Verification Mechanisms

BrowseComp-Plus establishes a five-dimensional evaluation suite combining **end-to-end agent accuracy, standalone retrieval metrics, citation attribution, confidence calibration, and a parametric-memory closed-book baseline**:

1. **End-to-End Short-Answer Accuracy and Reproducible Judge Migration**:
   - The main paper tables retain the original BrowseComp protocol using **GPT-4.1** as LLM-as-a-Judge (prompt in Figure 8), extracting `extracted_final_answer`, comparing it against `[correct_answer]` with explicit `reasoning`, and outputting a binary `correct` verdict (tolerating minor numerical rounding while rejecting ambiguity or non-equivalence) alongside extracted `confidence`.
   - **Critical anti-drift engineering upgrade (Appendix G & `docs/llm_as_judge.md`)**: Because proprietary GPT-4.1 risks silent version drift or deprecation, the official repository and leaderboard formally migrate to the fixed open-weight **Qwen3-32B** as the default judge. Table 10 compares Substring Match, GPT-4.1 Judge, and Qwen3-32B Judge: GPT-4.1 and Qwen3-32B preserve rankings tightly with an average score gap **< 1%** (e.g., GPT-5 + Qwen3-Embed-8B scores 70.12% / 71.69% / 65.18% under GPT-4.1 / Qwen3-32B / Substring Match), while LLM judges clearly outperform naive substring matching on format variants.
2. **Process- and Evidence-Level Metrics (Separating Lucky Guesses from Grounded Retrieval)**:
   - **Evidence Recall**: Recall of human-annotated evidence documents across the union of all documents retrieved throughout the agent's multi-turn trajectory (`retrieved_docids`).
   - **Citation Recall and Cited Ratio**: Prompts enforce inline `[docid]` citations, measuring the fraction of evidence docs **actually cited** in the final explanation (Citation Recall) and the fraction of retrieved evidence docs correctly recognized and cited (`Cited Ratio = Citation Recall / Recall`).
   - **Search Calls and API Cost**: Logs average search invocations alongside realized US-dollar API spend (Table 9), separating "buying accuracy with extra search turns" from "saving turns and spend via stronger retrieval."
   - **Calibration Error (C.E.)**: Adopts the HLE and BrowseComp protocol, computing calibration error from model-reported 0%–100% confidence scores.
3. **Parametric-Memory Control ("None" Retriever Baseline)**:
   - Every LLM is additionally tested closed-book without retrieval tools to quantify leakage or parametric memorization. Most models score only 0.48%–7.47% closed-book, whereas o3 (19.52%) and GPT-5 (26.18%) score markedly higher—signaling potential pretraining contamination of original BrowseComp.
4. **Standalone TREC Retrieval Evaluation and Two-Tier Relevance Labels**:
   - Separates two standard `qrels` files: `qrel_evidence.txt` (documents required along the reasoning chain) and `qrel_gold.txt` (documents that are both required and semantically contain the final answer—going beyond exact substring matching to cover counting, paraphrases, and date-format variants), evaluated via `pyserini.eval.trec_eval` on `Recall@{5,100,1000}` and `nDCG@10`.
5. **Statistical Significance and Anti-Leakage Obfuscation**:
   - Appendix F runs pairwise **McNemar's tests** ($p \le 0.05$) across all Agent × Retriever combinations; HuggingFace releases obfuscate query and document fields and require a decryption script to deter automated pretraining ingestion.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Replace Drifting Closed-API Judges with Frozen Open-Weight Judges**: Evaluation pipelines must not bind long-term scoring to proprietary APIs subject to silent updates or retirement; follow BrowseComp-Plus by calibrating a closed judge against a frozen open-weight judge (GPT-4.1 vs. Qwen3-32B, < 1% gap) and locking the deterministic open weights as the official grader.
- **Dual-Track Disentanglement + Closed-Book Auditing**: For retrieval and tool-use benchmarks, Judge audits should mandate: (1) reporting a tool-free closed-book baseline to flag memorization and leakage; (2) disentangling external environment/retriever quality from agent decision quality; and (3) tracking process-level Evidence Recall and citation faithfulness (`Cited Ratio`) alongside final-answer accuracy so lucky guesses without grounding are exposed.
- **Oracle Upper-Bound Verification as a Hard Solvability Gate**: Feeding all labeled positive documents directly to a non-reasoning baseline (GPT-4.1 reaching 93.49%) and manually auditing every remaining 6.51% failure establishes a gold-standard acceptance protocol certifying that static environments are genuinely self-contained and free of broken chains.
- **Mandatory Span Grounding and Defect Checklist**: Reviewers must highlight exact supporting spans for every sub-condition rather than merely ticking "valid," while explicitly screening for three high-frequency failure modes: entity-name conflation, hidden dependence on live dynamic APIs (e.g., maps), and incomplete enumeration of multiple valid answers.

### Implications for Closed-Loop Calibration

- **Environment Decoupling Is a Prerequisite for Automated Agent Optimization**: BrowseComp-Plus supplies `HarnessOpt-Bench` and joint retriever–agent optimization (RL / federated search orchestration) with a deterministic, low-cost local feedback loop—avoiding huge Web Search API bills and non-reproducible web drift—confirming that Auto-Research loops must first freeze and localize environments to sustain reliable evolutionary ratchets.

## 4. Primary Sources & Provenance

- Collection Provenance: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 1, BrowseComp-Plus)
- Published Paper (ACL 2026 Long Papers): <https://aclanthology.org/2026.acl-long.1023/> (preprint: `arXiv:2508.06600`)
- Official Code & Evaluation Specification: <https://github.com/texttron/BrowseComp-Plus> (including `docs/llm_as_judge.md`)
- Project Page & Dataset: <https://texttron.github.io/BrowseComp-Plus/> · <https://huggingface.co/datasets/Tevatron/browsecomp-plus>
