---
title: 'WideSearch: Benchmarking Agentic Broad Info-Seeking'
short_name: WideSearch
year: 2025
authors: Ryan Wong, Jiawei Wang, Yang Wang, Ke Wang et al. (ByteDance Seed)
tags:
- Rubric Design
- Judge Calibration & Alignment
category: 12-knowledge-retrieval-benchmark
one_liner: 200-task broad tabular recall benchmark combining semantic primary-key joins, column-level hybrid verifiers, and >95% per-task judge calibration.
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

## 2. Evaluation & Verification Mechanisms

WideSearch's hybrid automated table-evaluation stack (Paper §3.5, Appendix D, and `src/evaluation/evaluation.py`) is a reference blueprint for grading structured deliverables:

1. **Three-Stage Automated Grading Pipeline**:
   - **Stage 1 — Strict Syntax & Schema Validation**: Strictly checks whether the response parses as a valid Markdown table whose columns match `required_columns` in count and semantics; unparseable tables or missing columns receive **an automatic 0**. For semantically equivalent column headers with minor surface differences (casing, Markdown decoration), headers are normalized and renamed via an LLM `Mapping Prompt`.
   - **Stage 2 — Normalization & Semantic Primary-Key Join Alignment**: Every gold table declares unique primary-key columns (`unique_columns`, single or composite, reinforced via a one-shot example in the task prompt). After stripping whitespace and punctuation, an LLM `Mapping Prompt` maps predicted primary-key values semantically onto the gold primary-key vocabulary (never relying on positional alignment, and mapping strictly equivalent entities to prevent false joins). A deterministic table Join then cleanly partitions rows into matched records, False Positives (extra entities), and False Negatives (omitted entities).
   - **Stage 3 — Column-Configured Hybrid Cell Verification (Item-Level Scoring)**: For each joined row pair, every cell is graded according to its pre-assigned column verifier:
     - **Deterministic Rule Verifiers**: `exact_match` (exact string), `number_near` (numeric tolerance), Date Matching (canonicalized date equivalence), and URL Matching (normalized URL verification).
     - **Batched Column-Level LLM-as-a-Judge**: Reserved exclusively for high-surface-variation columns such as translated aliases or venue names. Each semantic column carries a **column-specific criterion**; to cut latency and cost, cells are evaluated in column-level batches outputting structured 0/1 JSON verdicts, using `GPT-4.1-2025-04-14` as the default judge.
2. **Three Metric Granularities × Three Multi-Run Aggregators**:
   - **Success Rate (SR)**: Exact full-table match (zero missing, extra, or erroneous cells in content or schema)—maximally strict.
   - **Row-Level F1 (Precision / Recall / F1)**: Treats each complete entity row as an atomic unit to capture whole-record precision and recall.
   - **Item-Level F1 (Precision / Recall / F1)**: Treats each individual cell (as a multiset) as an atomic unit to provide smooth partial-credit gradients.
   - Each task is executed independently $N=4$ times (and up to $N=128$ in test-time scaling experiments), reporting **Avg@N** (stable mean), **Pass@N** (peak SR), and **Max@N** (peak Row/Item F1).
3. **Cross-Judge Human-Expert Agreement Calibration (Section 4.3, Table 3)**:
   - On 200 randomly sampled commercial system responses (1 per task) manually annotated at the cell level by human experts, the pipeline maintains consistently high agreement across four different judge backbones: **OpenAI o4-mini 98.3%**, **Gemini 2.5 Pro 98.1%**, **GPT-4.1 98.0%**, and **Doubao-Seed-1.6 (Non-Thinking) 97.8%**—confirming stability independent of any single reasoning judge.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Enforce a Per-Task Judge–Human ≥95% Alignment Gate Before Release**: WideSearch Stage 5 establishes a highly reusable calibration protocol—rather than computing one aggregate correlation after freezing the dataset, sample real agent outputs on every provisional task, compare automated and human scores, and **bounce any task below 95% agreement back to refine its prompt, gold answer, or column rubric** before admission.
- **Route Structured Deliverables Through "Semantic Primary-Key Join + Column-Level Hybrid Verifiers"**: Never hand an entire table to an LLM for holistic grading. Instead, enforce strict syntax parsing (0 on violation) → confine the LLM to header/primary-key vocabulary mapping → execute a deterministic Join → apply rule-based verifiers (Exact / Numeric Tolerance / Date / URL) everywhere possible → restrict batched binary LLM judging with column-specific criteria strictly to high-variance semantic columns.
- **Decouple Strictness and Gradient via Three-Granularity Metrics**: Report strict full-table SR (anti-saturation ceiling) alongside Row F1 and Item F1 (smooth diagnostic signal), crossed with `Avg@N / Pass@N / Max@N` to serve both research iteration and engineering reliability bars.

### Extended Implications for Closed Loops & Calibration

- **Empirical Priority of Multi-Agent Divide-and-Conquer + Cross-Verification**: Scaling single-agent retries up to $N=128$ still fails to clear 20% full-table SR, whereas even a simple "Lead Planner + Parallel Sub-Agents" architecture delivers consistent gains across every tested model. For large-scale literature or data collection inside Auto-Research frameworks, prioritize multi-agent closed loops combining parallel harvesting, independent cross-verification agents, and strict provenance binding (preventing cross-entity attribution errors like attributing University of Houston's GPA to Harvard).

## 4. Primary Sources & Provenance

- Collection index: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 3, WideSearch)
- Paper (arXiv 2025): <https://arxiv.org/abs/2508.07999>
- Project page & dataset: <https://widesearch-seed.github.io/> · <https://huggingface.co/datasets/ByteDance-Seed/WideSearch>
- Official evaluation repository: <https://github.com/ByteDance-Seed/WideSearch> (including `src/evaluation/evaluation.py`)
