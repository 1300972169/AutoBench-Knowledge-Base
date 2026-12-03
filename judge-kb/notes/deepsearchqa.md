---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
- Rubric Design
- Anti-Cheating & Isolation
category: 12-knowledge-retrieval-benchmark
one_liner: 900-task multi-step recall benchmark pairing set F1 with an explicit "extraneous answers" state to expose hedging.
links:
  paper: https://arxiv.org/abs/2601.20975
  code: https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md
  blog: https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/
  dataset: https://huggingface.co/datasets/google/deepsearchqa
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

**English** | [中文](./deepsearchqa.zh.md)

> **Overview**: Existing deep-search benchmarks (SimpleQA, HLE, BrowseComp) overwhelmingly rely on single-answer ("needle-in-a-haystack") questions to enable low-cost objective scoring, creating a severe **Comprehensiveness Gap**. Constructed by Google DeepMind, DeepSearchQA comprises **900 expert-authored multi-step causal-chain retrieval tasks across 17 domains**, **65% of which require outputting an exhaustive answer set** (with task type strictly hidden from models at inference time). It explicitly tests three advanced capabilities: systematic cross-source collation, entity resolution and de-duplication, and stopping-criteria reasoning in open search spaces. Evaluation pairs **structured JSON semantic matching via Gemini 2.5 Flash with deterministic set F1 and four-way diagnostics** (notably isolating `Correct with Extraneous Answers` to catch "wide-net hedging"). Even the top-performing Gemini Deep Research Agent achieves 81.90% set F1 yet only **66.09%** strict Fully Correct accuracy, revealing a ~13–15 percentage-point "last-mile" gap.

## 1. Overview

Factuality and deep-search benchmarks suffer from a clear paradigm imbalance: single-point short-answer benchmarks (SimpleQA, GAIA, HLE, BrowseComp) are easy to score automatically but reward precision-first, stop-at-first-hit search strategies, whereas long-form report evaluations (FActScore, LongFact, VERISCORE, DeepResearch Bench) incur high manual verification cost or subjective LLM-judge noise.

DeepSearchQA establishes an intermediate paradigm—**objectively verifiable exhaustive answer sets**—targeting three core capabilities neglected by prior benchmarks:
1. **Systematic Collation**: Visiting many heterogeneous web pages to assemble a master list when no single page contains the complete answer.
2. **Entity Resolution / De-duplication**: Recognizing distinct surface forms referring to the same entity so duplicate entries do not degrade Precision.
3. **Stopping Criteria under Epistemic Uncertainty**: Distinguishing "absence of evidence" (not yet found) from "evidence of absence" (genuinely nonexistent) in an open retrieval space lacking explicit termination signals.

Every task is structured as a **causal dependency chain**, where each retrieval step depends on the entity set filtered in the previous step (e.g., filter cities by 2023 housing prices → take the Top 5 by green-space ratio → take the Top 3 by employment rate → exclude clean-air zones). Evaluation is strictly **outcome-based**, imposing no constraints on internal agent architecture or search trajectories.

### Key Experimental Findings (Table 4, Independent Kaggle Evaluation)
1. **Iterative deep-research agents substantially outperform standalone reasoning models, yet the "last-mile" gap is pervasive**:
   - **Gemini Deep Research Agent**: Fully Correct **66.09% ± 3.16**, Fully Incorrect **9.95% ± 2.00**, Extraneous 10.30%, set **F1 = 81.90%**.
   - **GPT-5 Pro High Reasoning**: Fully Correct **65.18% ± 3.11**, Fully Incorrect 14.13%, Extraneous 8.12%, **F1 = 78.98%**.
   - **GPT-5 High Reasoning**: Fully Correct 59.41%, F1 = 73.24%; **Gemini 3 Pro Preview**: Fully Correct 56.56%, F1 = 76.86%.
   - Mid-tier agents drop off sharply: **o3 Deep Research** (44.24% / F1 66.45%) and **o4 Mini Deep Research** (40.36% / F1 61.76%).
   - The Claude 4.5 family and lightweight models suffer a steep cliff: **Gemini 2.5 Flash** (25.92% / Fully Incorrect 45.27% / F1 42.99%), **Claude 4.5 Opus** (24.01% / F1 40.20%), **Claude 4.5 Sonnet** (16.04% / F1 27.85%), and **Claude 4.5 Haiku** (12.78% / F1 22.24%).
   - **13–15 pp "last-mile" gap**: Top systems exhibit a 13–15 percentage-point gap between set F1 and strict Fully Correct accuracy, driven by long-tail under-retrieval and stopping-criterion failures that induce over-retrieval/hedging (e.g., Extraneous rates reach 10.30% for Gemini Deep Research and 11.74% for o3 Deep Research).
2. **Hard reasoning threshold (step-function drop) and test-time scaling gains**:
   - Stepping down to smaller or cheaper models does not degrade accuracy linearly; instead, it triggers a **step-function collapse** (trajectory divergence drives Fully Incorrect up nearly 5× to 45%+).
   - Conversely, increasing test-time sampling count $n$ for Gemini Deep Research monotonically improves Fully Correct accuracy from **67.18%** at $n=1$ to **74.51%** ($n=2$), **81.72%** ($n=4$), and **85.71%** ($n=8$).
3. **Representative frontier failure modes (Table 5)**:
   - **Quantitative estimation hallucination**: Filtering the right set of countries but failing to retrieve exact tonnage, then ranking them via fabricated "conservative estimates."
   - **Premature stopping from tool limitations**: When key data is only available as a downloadable Excel file, GPT-5 Pro halts because it cannot open Excel spreadsheets, whereas Gemini attempts to locate alternative sources.
   - **Constraint-filtering and stopping failures**: Assembling the base candidate list but failing to filter each item against negative constraints (e.g., "never held the position...").

### Limitations & Boundaries
- **Pure black-box outcome evaluation**: Intermediate search trajectories are neither logged nor evaluated, making it hard to distinguish rigorous reasoning from lucky guesses or inefficient thrashing, or to attribute failures finely across retrieval, reasoning, and aggregation.
- **Fragility of static assumptions on the live web**: Despite temporal anchoring, source websites going offline, redesigning, or migrating can still cause ground-truth decay requiring ongoing manual maintenance; live breaking-news lists cannot be evaluated under this scheme.
- **Equal-weight set assumption**: All elements in an answer set carry equal weight, without graded relevance between core and peripheral entries.
- **Cross-harness incomparability risks**: `gbench` explicitly discloses that differences in search backend (native Google Search vs. Gemini Grounded Search), judge model version, and sampling temperature materially alter scores, lacking the fixed offline corpus isolation of benchmarks like BrowseComp-Plus.

## 2. Evaluation & Verification Mechanisms

DeepSearchQA decomposes grading into **atomic LLM semantic alignment followed by deterministic set-algebra aggregation**, backed by stringent harness engineering protocols (see Section 3 of the paper and Google's `gbench/docs/evals/deepsearch_qa.md`):

1. **Structured JSON Semantic Alignment (LLM-as-a-Judge)**:
   - The official protocol mandates zero-shot grading with **`gemini-2.5-flash`** (no extra `generation_config`, default sampling; the dataset card explicitly warns that changing the judge model or prompt causes statistically significant score drift).
   - The judge prompt (Appendix A) takes `User Prompt`, `Prompt Type` (`Single Answer` or `Set Answer`), `Correct Answer`, and `AI Response`, and mandates a nested JSON object `Answer Correctness`:
     - `Explanation`: Rationale citing excerpts from the response and ground truth.
     - `Correctness Details`: Dictionary mapping each gold answer element to a boolean (semantic equivalence suffices; verbatim string match is not required).
     - `Excessive Answers`: List of strings enumerating extra or hallucinated items present in the response but absent from the gold set.
2. **Two-Tier Aggregation Metrics: Continuous F1 + Four Mutually Exclusive Diagnostic States**:
   - Let $S_i$ be the deduplicated submitted answer set and $G_i$ the ground-truth set:
     - Continuous metrics: $P_i = \frac{|S_i \cap G_i|}{|S_i|} = \frac{\text{found}}{\text{found}+\text{excessive}}$, $R_i = \frac{|S_i \cap G_i|}{|G_i|} = \frac{\text{found}}{\text{expected}}$, $F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$ (the paper uses dataset-average $F_1$ as its primary ranking metric, while the Kaggle leaderboard reports `Fully Correct` rate with 95% CIs). For single-answer items, F1 reduces to 0/1 exact semantic match.
     - **Four mutually exclusive diagnostic states (key anti-gaming design)**:
       1. **Fully Correct ($S_i = G_i$)**: $R_i=1.0$ and $P_i=1.0$; zero omissions and zero hallucinations.
       2. **Fully Incorrect ($S_i \cap G_i = \emptyset$)**: Zero hits, indicating complete search-chain derailment.
       3. **Partially Correct ($\emptyset \neq (S_i \cap G_i) \subset G_i$)**: Set-answer items only, capturing long-tail under-retrieval.
       4. **Correct with Extraneous Answers ($G_i \subset S_i$)**: Full recall ($R_i=1.0$) polluted by extra incorrect items ($P_i < 1.0$), cleanly capturing two **hedging failure modes**: conflict avoidance / popularity bias on single-answer tasks (e.g., answering "Canberra or Sydney" for Australia's capital is marked wrong) and taxonomic drift / associative spillover on set-answer tasks (e.g., adding Pluto when listing solar-system planets).
3. **Anti-Leakage & Boundary Engineering Safeguards (`gbench` Protocol)**:
   - **Hiding `answer_type` at inference**: Official rules forbid disclosing in the inference prompt whether an item is `Single Answer` or `Set Answer`, preventing agents from opportunistically altering their stopping strategy.
   - **Empty-set and `"None"` parsing trap**: Four set-answer tasks have the literal gold string `"None"` (no qualifying entity exists). `gbench` explicitly mandates reading the CSV with Python's native `csv` module so `pandas` does not silently parse `"None"` as `NaN` and break grading.
   - **Strict separation of harness infrastructure failures from model failures**: `gbench` separates an empty model response (scored directly as Fully Incorrect, F1 = 0) from judge JSON parse errors, judge outages, search-backend failures, or mid-loop tool API errors (tagged `HARNESS_ERROR` or `unparsed`, excluded from the metric denominator, flagged `leaderboard_comparable: false`, and annotated with specific non-comparability reasons—e.g., substituting Gemini grounded search for native Google Search injects an auxiliary model's research capability).

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Four-way set diagnostics neutralize "wide-net hedging"**: For set- or list-valued deliverables, never rely solely on Recall or holistic LLM scores. Decompose grading into `Correctness Details` (per-item boolean checks) plus `Excessive Answers` (extra-item enumeration), jointly report continuous F1 and `Correct with Extraneous Answers`, and mark multi-candidate hedges on single-answer items as disambiguation failures.
- **Hide task-type metadata to prevent strategic gaming**: Never leak `answer_type` (single vs. set vs. empty set) to the evaluated agent at inference time, lest models game their stopping thresholds using prompt metadata.
- **Boundary-value and infrastructure-fault isolation checklist**: (1) Guard against literal `"None"` / empty-set gold answers silently turning into `NaN` under `pandas`; (2) strictly separate empty model outputs (score 0) from search-backend or judge API failures (exclude from denominator and tag `HARNESS_ERROR`); (3) pin the judge model version and log `leaderboard_comparable_reason` for auditability.

### Implications for Closed Loops & Calibration

- **Quantified leverage of test-time sampling and multi-source verification loops**: DeepSearchQA's $n=1 \to 8$ scaling curve (67.18% → 85.71%) and "last-mile" precision–recall tension show that single-pass linear search struggles to reach exhaustive recall in automated research subsystems; combining multi-path sampling aggregation with an explicit stopping-criterion and negative-constraint verifier is a high-leverage hypothesis for breaking the ~66% Fully Correct ceiling.

## 4. Primary Sources & Provenance

- Primary collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 2, DeepSearchQA)
- Paper (arXiv 2026): <https://arxiv.org/abs/2601.20975>
- Google official launch blog: <https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- Official dataset & Kaggle leaderboard: <https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google `gbench` scoring & protocol documentation: <https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
