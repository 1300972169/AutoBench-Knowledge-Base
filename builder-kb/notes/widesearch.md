---
title: 'WideSearch: Benchmarking Agentic Broad Info-Seeking'
short_name: WideSearch
year: 2025
authors: Ryan Wong, Jiawei Wang, Yang Wang, Ke Wang et al. (ByteDance Seed)
tags:
- Retrieval Corpus Construction
- Real-Trajectory Mining
- Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: Broad web-search table benchmark averaging 44 pages and ~1,000–2,000 cells per task, where SOTA full-table success remains below 5.1%.
links:
  paper: https://arxiv.org/abs/2508.07999
  code: https://github.com/ByteDance-Seed/WideSearch
  blog: https://widesearch-seed.github.io/
  dataset: https://huggingface.co/datasets/ByteDance-Seed/WideSearch
---

# WideSearch: Benchmarking Agentic Broad Info-Seeking

**English** | [中文](./widesearch.zh.md)

> **Overview**: Orthogonal to DeepSearch (e.g., BrowseComp, hunting obscure single facts) and DeepResearch (e.g., DeepResearch Bench, writing long analytical reports), WideSearch defines a third high-frequency real-world pain point—**"WideSearch" (Broad Info-Seeking)**: massive, repetitive, structured information collection requiring zero omissions and zero errors. The benchmark comprises **200 bilingual tasks sourced from real user queries** (100 Chinese, 100 English across 18 domains; averaging 2.33 human hours, 44.10 unique web pages, and 2,001.2 Chinese / 938.6 English atomic cells per task). Evaluation runs a **"strict syntax check → LLM semantic column/primary-key mapping & Join → column-configured hybrid verification (exact/numeric/date/URL rules + batched column-level LLM Judge)"** pipeline, calibrated across a 5-stage QC loop to enforce **>95%** judge–human agreement (achieving 97.8%–98.3% empirically). Even the strongest multi-agent frameworks reach at most **5.1%** full-table Success Rate (`Avg@4 SR`, vs. 20.0% for a single human), and scaling test-time sampling to 128 rollouts lifts Item F1 near 80% while full-table `Pass@128` stays below 20%—exposing large-scale atomic recall under zero-error constraints as a deep structural weakness of current agents.

## 1. Overview

The authors map search-agent evaluation onto a 2D plane (**Scope: Narrow vs. Broad** × **Nature of Answer: Objective Facts vs. Subjective Insights**) yielding three distinct regimes:
- **DeepSearch (e.g., BrowseComp)**: Narrow scope, objective facts—solving *"I can't find it"* multi-hop needle-in-a-haystack discovery.
- **DeepResearch (e.g., DeepResearch Bench)**: Broad scope, subjective insights—solving *"I can't write it well"* long-form analytical synthesis.
- **WideSearch (this work)**: Broad scope, objective facts—solving *"I could do it, but the sheer volume is overwhelming"* large-scale atomic fact harvesting and structured compilation.

**Formal Task Definition**: Each task is a tuple $(Q, S)$ where $Q$ is a natural-language broad-search query and $S = \{C_1, \dots, C_m\}$ is a predefined Markdown table header schema (with strict formatting conventions and missing-value markers such as `"NA"`). Operating over the live web, the agent must solve two coupled sub-problems: (1) **Entity Set Identification**, exhaustively discovering every qualifying entity $E = \{e_1, \dots, e_n\}$; and (2) **Attribute Filling**, populating every cell of the $n \times m$ table $T_{\text{agent}}$.

### Key Experimental Findings (Tables 2 & 5, Figure 7)
1. **Zero-Error Full-Table Completion Is Extremely Hard: Top Agents ≤ 5.1%, Single Human 20.0%**:
   - **Single Agent (Bing Search + web reader, `Avg@4`)**: OpenAI o3 leads with SR **4.5%** (`Pass@4` 9.0%), Row F1 **34.0%**, Item F1 52.6%; Claude Sonnet 4 (Thinking) gets SR 2.3%, Item F1 **57.9%**; Doubao-Seed-1.6 (Thinking) SR 2.6%; Gemini 2.5 Pro SR 1.5%; Kimi K2 SR 1.1%; DeepSeek-R1 SR 0.4%.
   - **Multi-Agent Frameworks (Lead Planner + Parallel Sub-Agent Search) Outperform Single Agents Across the Board**: OpenAI o3 rises to SR **5.1%** (`Pass@4` 9.5%), Row F1 **37.8%**, Item F1 57.3%; Claude Sonnet 4 (Thinking) reaches SR 3.6%, Row F1 **38.5%** (`Max@4` 52.2%), Item F1 **62.2%** (`Max@4` **73.1%**); Kimi K2 climbs from SR 1.1% → 3.0% and Item F1 54.4% → 61.2%. Tool usage scales markedly alongside gains (search calls rise from 8–22 to 21–52).
   - **Commercial End-to-End Web Browsing Modes**: Gemini 2.5 Pro achieves SR 4.3% / Item F1 59.1%; OpenAI o3 SR 3.0%; Claude Sonnet 4 SR 2.5%. Notably, commercial DeepResearch products routinely **disobey single-table formatting instructions**, outputting multi-table prose reports that fail programmatic grading.
   - **Single-Human Baseline (20-task random sample, untimed, any AI/search tools permitted)**: Full-table SR is only **20.0%**, Row F1 **69.2%**, and Item F1 **82.4%**; only **multi-human cross-verification** approaches 100% table perfection.
2. **Recall Lags Far Behind Precision; Test-Time Scaling Exposes the Bottleneck (Sections 5.1 & 6)**:
   - Table 5 shows every model exhibits substantially higher Precision than Recall on both Chinese and English splits (e.g., single-agent Claude Sonnet 4 English Item Precision 69.83% vs. Item Recall 59.67%), proving **Inadequate Recall** is the dominant bottleneck.
   - Single-agent Kimi K2 test-time scaling ($N = 1 \to 128$, Figure 7): Item F1 (`Max@128`) climbs to **~80%**—proving finding any individual fact is feasible—yet full-table SR (`Pass@128`) remains **<20%**, because a single wrong, missing, or spurious cell out of 5,000 fails the whole table; brute-force single-agent retries cannot solve systematic completeness.
3. **Eight Systematic Failure Modes Across Two Tiers (Section 5 & Appendix E)**:
   - **High-Level Agentic Failures**: (1) **Incomplete query decomposition** (fetching a university ranking list but forgetting to look up application deadlines and fees); (2) **Lack of reflection and iterative reformulation** (abandoning the task when a broad query returns only Africa-wide aggregate GDP instead of iterating country by country); (3) **Evidence misattribution** (entering University of Houston `cive.uh.edu`'s 3.0 GPA into Harvard University's row); (4) **Parametric hallucination after search failure** (inventing `$15` instead of outputting `"NA"` when June 2025 park ticket prices cannot be found).
   - **Low-Level Execution Failures**: Malformed tool arguments, Markdown table schema violations, context-length truncation, and outright refusal or asking to narrow scope due to workload size.

### Limitations & Boundaries
- **Reliance on Live Search Engines (Bing API)**: Without frozen offline web snapshots, live webpage drift and search API changes affect longitudinal reproducibility.
- **Extreme Sensitivity of Full-Table SR**: At thousands of cells per table, a single minor defect zeros out SR; tracking model progress requires reading Row F1 and Item F1 alongside SR.
- **Strong Tabular Assumptions**: Requires predefined unique primary keys (`unique_columns`) and strict single-table Markdown output, excluding unstructured relational or multi-table deliverables.
- **External Judge API Dependency**: Despite 97.8%–98.3% human agreement, primary-key entity mapping and non-rule column grading still rely on an external LLM Judge API (GPT-4.1).

## 2. Task, Environment & Data Construction

WideSearch's core moat lies in its **six task-design principles** and **five-stage funnel quality-control pipeline** (Figure 3):

1. **Six Task-Design Principles**: High search breadth and volume, temporal/contextual invariance (static historical facts), objective verifiability, public web accessibility, strong external search-tool dependence, and cross-domain diversity.
2. **Five-Stage Data Construction & Verification Funnel**:
   - **Stage 1 — Real Query Harvesting & Schema Structuring**: Filter candidate broad-search needs from real user query pools; annotators disambiguate intent, add explicit constraints, and specify exact table schemas and formatting rules (e.g., all 533 Taylor Swift concerts from 2010 to 2025).
   - **Stage 2 — Exhaustive Expert Annotation & Process Telemetry**: Human annotators conduct exhaustive web searches to assemble gold tables while logging 4 complexity proxies: total time, number of search queries, keyword sequences, and unique web pages visited (final gold tables undergo multi-annotator, multi-round cross-checking).
   - **Stage 3 — Parametric Knowledge Filtering (Closed-Book Gate)**: Feed every candidate task to a suite of strong LLMs without search tools; **if any single closed-book model answers completely, immediately discard the task** to guarantee genuine tool dependence.
   - **Stage 4 — Quantitative Difficulty-Based Pruning**: Apply hard thresholds to Stage 2 human telemetry—**prune any easy task taking <10 human minutes or visiting <10 unique web pages**.
   - **Stage 5 — Iterative Judge–Human Alignment Loop (Refinement & Validation)**: Collect commercial agent outputs on provisional tasks and score them in parallel with both the automated evaluator and human experts; **any task with <95% auto-vs.-human agreement is sent back to revise the prompt, gold table, or column scoring criteria** until every single task clears the ≥95% alignment gate.
3. **Final Scale & Empirical Complexity (30-Annotator Double-Blind Study on a 100-Task Sample)**:
   - **200 tasks** (100 Chinese, 100 English), balanced across **18 domains** (arts & culture, business & finance, education, government, sociology, technology, sports, healthcare, law, transportation, etc.).
   - **Human completion time**: mean **2.33 hours/task** (EN 2.29h, ZH 2.37h).
   - **Unique web pages consulted**: mean **44.10 pages/task** (ZH 48.74, EN 39.46).
   - **Answer scale (rows × columns)**: mean **2,001.2 cells** in Chinese and **938.6 cells** in English (some tasks exceed 5,000 atomic fact cells).

## 3. Takeaways for Benchmark Construction (Builder)

- **Four-Gate Hard Filtering Funnel**: (1) Real user query disambiguation and schema structuring → (2) Zero-tool closed-book strong-LLM gate (drop any task solved by even one closed-book model) → (3) Human process-telemetry pruning (drop tasks <10 minutes or <10 unique web pages) → (4) Per-task judge-alignment revision loop.
- **Anti-Saturation via "Breadth × Objective Atomicity"**: When single-fact deep reasoning tasks risk rapid saturation by reasoning models, shifting to large-scale entity enumeration plus multi-attribute tabular filling scales information density to 1,000–2,000 atomic cells per task, holding SOTA full-table accuracy near ~5% while preserving cell-level objectivity.
- **Multi-Human Cross-Verification Is Mandatory for High-Recall Ground Truth**: Because even a single human achieves only 20% full-table accuracy on broad-search tasks, builders constructing exhaustive recall ground truth must pair independent multi-annotator searches with diff-based reconciliation and multi-round verification (or programmatic checks).

### Extended Implications for Closed Loops & Evolution

- **Empirical Priority of Multi-Agent Divide-and-Conquer + Cross-Verification**: Scaling single-agent retries up to $N=128$ still fails to clear 20% full-table SR, whereas even a simple "Lead Planner + Parallel Sub-Agents" architecture delivers consistent gains across every tested model. For large-scale literature or data collection inside Auto-Research frameworks, prioritize multi-agent closed loops combining parallel harvesting, independent cross-verification agents, and strict provenance binding (preventing cross-entity attribution errors like attributing University of Houston's GPA to Harvard).

## 4. Primary Sources & Provenance

- Collection index: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 3, WideSearch)
- Paper (arXiv 2025): <https://arxiv.org/abs/2508.07999>
- Project page & dataset: <https://widesearch-seed.github.io/> · <https://huggingface.co/datasets/ByteDance-Seed/WideSearch>
- Official evaluation repository: <https://github.com/ByteDance-Seed/WideSearch> (including `src/evaluation/evaluation.py`)
