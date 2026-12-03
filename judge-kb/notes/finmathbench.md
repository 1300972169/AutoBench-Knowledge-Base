---
title: 'FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs'' Math Reasoning Capabilities in Finance'
short_name: FinMathBench
year: 2026
authors: Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu
tags:
- Solvability & Grader Self-Checks
- Deterministic Verification
category: 01-finance-benchmark
one_liner: Six build-time computability and format hard-validation gates in a formula-driven financial math generator.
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

## 2. Evaluation & Verification Mechanisms

- **Open-Source Boundary Clarification**: The GitHub repository `ant-research/FinMathBench` releases only the **Java data generator (`Data-Generator/`)**, Excel formula libraries, and `paper_samples/` (30 N1, 30 N2, 20 N3, and 10 N4 sample problems). It **does not include** the full 946-item test set or a standalone model evaluation/scoring harness, and therefore should not be mistaken for a turnkey evaluation framework.
- **Build-Time Deterministic Solvability Verification (6 Hard-Coded Gates)**: The generator embeds an engineering-grade validity chain for every synthesized item:
  1. **Formula Symbol Completeness Check (`Formula.check()`)**: Verifies that every parameter symbol and result symbol appears in the formula expression.
  2. **Executability Verification (`Formula.checkExp()`)**: Runs `ExpRunner.evaluate` on the Groovy engine to filter out `ScriptException` failures or `null` outputs (only formulas flagged `expPass=true` proceed to synthesis).
  3. **Value-Range & Cross-Variable Constraint Validation**: A random sampling loop (up to 500 retries) rejects zero values, out-of-bounds draws, and parameter combinations violating `constraintList` (Groovy boolean expressions), while requiring the computed output to satisfy `result.withinRange`.
  4. **Post-Generation LLM Text Back-Check (`getSampleV2`)**: After the LLM rewrites the formula and numerical values into a scenario stem, deterministic post-checks enforce: (i) `judgeDisplayInQuestion` to block the LLM from silently converting decimal ratios into `%`; (ii) exact presence of all `元` (yuan) values (or their thousand-separated formats) verbatim in the stem; and (iii) **a hard block on stems containing `"保留"` ("keep/round to N decimal places")**, preventing the LLM from injecting rounding directives that conflict with ground-truth precision (global precision `Config.ROUND_SIZE = 8`, `BigDecimal` `HALF_DOWN` with trailing zeros stripped).
  5. **Ambiguity-Free Exact Replacement Check (`synthesis`)**: During multi-formula composition, verifies via `actualValue.getInQuestion()` that the substituted numeric value appears **exactly once** in the primary problem text; zero or multiple occurrences cause the candidate to be skipped, preventing accidental overwrites of unrelated numbers.
  6. **Post-Synthesis Recomputation & Constraint Re-Verification**: Substitutes the sub-problem ground truth back into the primary formula `context`, re-executes `ExpRunner.evaluate`, and re-validates both `result` range and every rule in `constraintList` before emitting the final `groundTruth`.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Build-Time Computability Gate Checklist**: Translates directly into automated verification rules for numerical and computational benchmarks: (1) per-value existence and unit-consistency verification in the problem stem (blocking silent decimal-to-`%` or scale mutations by the rewriting LLM); (2) prohibiting prompt-injected rounding instructions that clash with ground-truth precision; and (3) re-running cross-variable physical or business constraint assertions.
- **Anti-Shortcut Diagnostic Axes**: Its reverse-masking of non-canonical variables (Mask-for-Solve) and preservation of valid extreme-boundary values can be adopted as Judge KB audit checks for detecting whether math items allow models to rely on memorized training priors instead of genuine calculation.

### Broader Implications for Closed Loops & Calibration

- **Dynamic Contamination-Free Problem Regenerator**: Combining a formula library, parameter randomization, and DAG composition forms a *Parametric Benchmark Generator* capable of regenerating fresh, uncontaminated items on demand during Auto-Research loops—specifically targeting weak sub-formulas or variable directions (e.g., inverse solving, multi-step chaining) exposed by model failures.

## 4. Primary Sources & Provenance

- Original collection entry: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 2)
- Code & formula assets (primary source-code audit): https://github.com/ant-research/FinMathBench
- Paper (AAAI-26, verified via DOI metadata and public abstract): https://doi.org/10.1609/aaai.v40i37.40358
