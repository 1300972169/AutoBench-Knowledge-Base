---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
- Retrieval Corpus Construction
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: Google DeepMind's 900-task, 17-domain time-anchored causal-chain recall benchmark where 65% of items require exhaustive set answers.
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

## 2. Task, Environment & Data Construction

1. **Dataset Scale, Temporal Anchoring & Domain Coverage**:
   - **900 tasks** (`DSQA-full.csv`, Apache-2.0) spanning **17 domains** (Politics & Government, Finance & Economics, Science, Health, History, Geography, Media, etc., balanced to prevent domain overfitting): **65% Set Answer** (including Enumeration and multi-subquestion Composite tasks) and 35% Single Answer (obscure entities or conflicting web evidence).
   - **Drift-resistant temporal anchoring**: Every prompt explicitly anchors to historical periods or authoritative static datasets (e.g., CDC 2019–2020, 2020 Census, World Bank 2023, Eurostat 2022, official financial filings as of March 31, 2010, Statistics Canada 2016) to minimize ground-truth rot from live-web updates.
2. **Three-Axis Cognitive Complexity Taxonomy (Table 2)**:
   - **Structured Retrieval ("The Search")**: Escalates from linear fact lookup to **Dependency Graph Retrieval** requiring multi-hop causal traversal.
   - **Context Management ("The Assembly")**: Escalates from short-passage extraction to global state tracking and assembly across many documents and massive contexts.
   - **Logical Reasoning ("The Thinker")**: Escalates from simple aggregation to cross-source set intersection ($A \cap B \cap C$), numerical ratio computation, and exclusion-constraint solving.
3. **Three-Phase Independent Cross-Verification Pipeline (Quality Verification Protocol)**:
   - **Phase 1 — Independent Research**: Three independent reviewers retrieve and solve each task **blind to the author's reference answer**.
   - **Phase 2 — Verification & Comparison**: Independent solutions are cross-checked against the submitted ground truth.
   - **Phase 3 — Conflict Resolution**: Any disagreement triggers arbitration to decide whether the reference answer needs correction, a reviewer erred, or the prompt itself is ambiguous—**every task with prompt ambiguity is discarded outright**.
4. **Evaluation Environment Protocol**:
   - Open live web (the original evaluation uses Gemini's native `google_search` tool with no turn cap and no forced `max_output_tokens` truncation, bounded only by the model's context window; official evaluation and leaderboard are independently hosted on Kaggle).

## 3. Takeaways for Benchmark Construction (Builder)

- **Causal-chain + multi-constraint intersection authoring**: Framing tasks as multi-stage filtering pipelines (Filter A → Rank Top-k B → Filter C → Exclude D, or computing $A \cap B \cap C$ across authoritative sources) naturally raises multi-step state-maintenance and long-tail recall difficulty, breaking the saturation ceiling of single-fact QA.
- **Temporal anchoring + explicit authoritative sources**: Whenever tasks must target the open live web, lock historical reporting periods (e.g., 2020 Census, 2023 World Bank data) and specify a single authoritative source directly in the prompt to curb cross-source discrepancies and temporal drift.
- **Blind three-reviewer verification with ambiguity rejection**: Having three reviewers independently solve each task blind to the reference answer and discarding any task whose disagreement stems from prompt ambiguity guarantees unique, objective, reproducible set ground truth.

### Implications for Closed Loops & Evolution

- **Quantified leverage of test-time sampling and multi-source verification loops**: DeepSearchQA's $n=1 \to 8$ scaling curve (67.18% → 85.71%) and "last-mile" precision–recall tension show that single-pass linear search struggles to reach exhaustive recall in automated research subsystems; combining multi-path sampling aggregation with an explicit stopping-criterion and negative-constraint verifier is a high-leverage hypothesis for breaking the ~66% Fully Correct ceiling.

## 4. Primary Sources & Provenance

- Primary collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 2, DeepSearchQA)
- Paper (arXiv 2026): <https://arxiv.org/abs/2601.20975>
- Google official launch blog: <https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- Official dataset & Kaggle leaderboard: <https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google `gbench` scoring & protocol documentation: <https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
