---
title: 'FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs'' Math Reasoning Capabilities in Finance'
short_name: FinMathBench
year: 2026
authors: Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu
tags:
- Ground Truth & Reference Solutions
- Automated Synthesis Loops
category: 01-finance-benchmark
one_liner: Ant Research's formula-driven financial math synthesis engine using 148 seed formulas and reverse masking for zero-error arithmetic problems.
links:
  paper: https://doi.org/10.1609/aaai.v40i37.40358
  code: https://github.com/ant-research/FinMathBench
---

# FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance

**English** | [中文](./finmathbench.zh.md)

> **Overview**: An open-source, formula-driven financial math problem synthesis system from Ant Group (`ant-research`), corresponding to the AAAI-26 paper `doi:10.1609/aaai.v40i37.40358`. Its core pipeline operates in two stages: (1) constructing an executable Groovy formula library (139 L1 + 9 L2 formulas) from 148 manually curated financial seed formulas, then generating single-formula problems (N1) with exact programmatic ground truth via random parameter sampling, Groovy constraint/range validation, and **Mask-for-Solve** variable masking across any solvable variable; and (2) assembling a **hierarchical tree-structured DAG** via variable dimensionality, integer/float type, and value-range matching to recursively compose N1 items into 2-, 3-, and 4-formula chained problems (N2–N4) with automatically recomputed ground truth. **Note**: The GitHub Java generator, prompts, and Excel resources were audited directly at full source-code level; the AAAI-26 paper evaluation figures (946 problems, 40 evaluated models, etc.) are secondary verifications from publicly indexed abstracts.

## 1. Overview

Conventional financial math reasoning benchmarks (such as FinQA and FinanceMath) rely on manual collection and annotation, suffering from three major bottlenecks: **high construction cost, susceptibility to pretraining data contamination, and difficulty scaling complexity systematically**. FinMathBench decouples the "deterministic mathematical ground-truth engine" from "LLM natural-language scenario wrapping":

1. **Formula Library Standardization (`FormulaBaseBuilderTask`)**:
   - Parses a manually curated seed spreadsheet (`formula_seed.xlsx`, 148 data rows spanning 8 financial domains: insurance, macroeconomics, funds, futures, taxation, general financial analysis, banking, and securities) into **L1 base formulas** (`formula_base_l1.xlsx`, 139 entries) and **L2 complex nested formulas** (`formula_base_l2.xlsx`, 9 entries supporting `JoinOperator` topological sub-formula decomposition such as `T_CS_` summation, `T_CP_` cumulative product, `T_MAX_`, and `T_MIN_`).
   - Each formula explicitly specifies `parameterList`, `result`, `solvable` flags (indicating which variables can be inversely solved), `constraintList` expressions, and an executable `expressionGroovy`.
2. **Stage 1: Single-Formula Mask-for-Solve Generation (`buildN1`)**:
   - Randomly instantiates a complete parameter assignment satisfying all constraints and computes the exact forward output via `ExpRunner` (Groovy `ScriptEngine`), guaranteeing that all parameters and results respect domain bounds, non-zero rules, and explicit constraints.
   - Iteratively masks **any variable marked `solvable`** (not only the left-hand-side result, but also right-hand-side input parameters) by setting `mask=true` as the target unknown. This **Mask-for-Solve** paradigm—computing a verified full numerical solution first, then masking an arbitrary variable to query backward—eliminates unsolvable items and arithmetic ground-truth errors at the source.
3. **Stage 2: Hierarchical DAG Multi-Formula Composition (`buildN2` / `buildN3` / `buildN4`)**:
   - Recursively substitutes N1 items into variable slots to construct N2 (2-formula), N3 (3-formula), and N4 (4-formula two-level tree DAG: `q1, q2` are first composed into a sub-problem `subQ`, after which `q3, q4, subQ` are merged into the final 4-formula problem), enabling precise, controllable scaling of multi-step financial reasoning difficulty.

### Key Experimental Findings & Limitations

- **Core AAAI-26 Evaluation Findings** (verified via public AAAI-26 indexing records; full PDF was not directly downloaded):
  - The complete benchmark contains **946 problems** across **4 complexity levels** (N1–N4), evaluating **40 LLMs**.
  - Accuracy collapses steeply as the number of chained formulas grows: for instance, **GPT-4o** under CoT drops from **72.9%** on 1-formula items to **14.0%** on 4-formula items.
  - Exposes three systematic weaknesses in LLM financial math reasoning: (1) weak direct numerical computation; (2) **statistical bias toward canonical target variables** in standard formulas (sharp degradation when inversely solving for input parameters); and (3) a tendency to erroneously "correct" valid but extreme-boundary financial numbers given in the prompt.
- **Limitations & Boundaries (from source-code audit)**:
  1. **Somewhat templated composition text**: Multi-formula stitching relies on fixed placeholders—`x0（x0需要通过其他步骤求解得到）` ("`x0` (`x0` must be solved through other steps)")—and hard-coded ellipses rather than seamless end-to-end business narratives; additionally, line 552 of `buildN3` contains a typo `if (i == j || i == k || i == j)` (omitting `j == k`).
  2. **Chinese-only, tool-free, single-turn scope**: Prompts and seed formulas are exclusively in Chinese, focusing on pure formulaic calculation and distractor-resistant extraction without real tool use, open-ended financial statement comprehension, or multi-file deliverables.
  3. **Incomplete open-source release**: The public repository provides only the generator and 90 sample problems (`paper_samples/`), omitting the full 946-item test set and evaluation scoring scripts.

## 2. Task, Environment & Data Construction

- **Controllable Distractor Injection & Multi-Format Wrapping (`prompt/system.txt` + `mix_items.txt`)**:
  - Invokes an LLM (default source config `Mistral_MEDIUM_2508`) to generate up to 10 irrelevant financial distractor concepts (`mix_items`) conditioned on the formula, instructing it to weave verbose background noise into the prompt **without altering the solution path** and explicitly forbidding inclusion of the raw formula text, parameter list, or distractor hints.
  - Injects **Markdown tables with 50% probability** (e.g., interest-rate schedules, settlement statements, multi-metric financial summaries) to increase tabular extraction and noise-filtering difficulty.
  - Applies a **"yuan (`元`) → 10,000 yuan (`万元`)" scaling transform with 50% probability** (`scaleDownBy10000`) to test unit-conversion robustness.
- **Multi-Formula DAG Slot Matching & De-Biased Sampling (`QuestionBuilderTask`)**:
  - Strict composition preconditions: the primary problem `question0` must target the forward result field, and the sub-problem's solved value `subValue` must match the target slot in integer/float type, also be marked `solvable`, use a non-`%` unit, and satisfy `subValue ∈ [minValue, maxValue]`.
  - Textual linkage uses explicit intermediate-variable anchors: appending `(将该值记为x0)` ("(denote this value as `x0`)") to the sub-problem, substituting `x0（x0需要通过其他步骤求解得到）` into the primary problem slot, and joining segments with `\n......\n......\n`.
  - Enforces per-base-question reuse caps via `counter` (maximum reuses of `3 / 4 / 10` across N2/N3/N4 respectively) to preserve balanced topic distribution.

## 3. Takeaways for Benchmark Construction (Builder)

- **Formula-Prior Inverse Problem Design + Programmatic Exact Truth**: Instantiating parameters and computing 8-decimal high-precision ground truth via a deterministic code engine (Groovy/Python/SymPy), restricting the LLM strictly to "narrative wrapping + tabularization + distractor injection" backed by post-hoc regex hard checks, is a gold-standard recipe for contamination-resistant, zero-arithmetic-error computational benchmarks.
- **DAG Compositional Difficulty Ramping + Unit/Modality Perturbations**: Recursively composing atomic items via tree DAGs (N1 → N4) with capped base-item reuse—layered with 50% Markdown table injection, 50% unit-scale shifts (`元` → `万元`), and irrelevant domain distractors—cheaply dials up discriminative power and breaks single-step arithmetic saturation.

### Broader Implications for Closed Loops & Evolution

- **Dynamic Contamination-Free Problem Regenerator**: Combining a formula library, parameter randomization, and DAG composition forms a *Parametric Benchmark Generator* capable of regenerating fresh, uncontaminated items on demand during Auto-Research loops—specifically targeting weak sub-formulas or variable directions (e.g., inverse solving, multi-step chaining) exposed by model failures.

## 4. Primary Sources & Provenance

- Original collection entry: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 2)
- Code & formula assets (primary source-code audit): https://github.com/ant-research/FinMathBench
- Paper (AAAI-26, verified via DOI metadata and public abstract): https://doi.org/10.1609/aaai.v40i37.40358
