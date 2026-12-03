---
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Jiaheng Liu, Ge Zhang et al.)
tags:
- Task Authenticity & Anti-Leakage
- Solvability & Grader Self-Checks
category: 06-code-benchmark
one_liner: "Exposes severe decoupling between test pass rate/coverage and defect detection, as 67.4% of agent-written tests treat buggy code as oracle."
links:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

**English** | [中文](./specengineeringbench.zh.md)

> **Overview**: An autonomous specification engineering benchmark introduced by TokenWave AI et al., comprising **100 instances** drawn from **78 real open-source Python repositories** across **16 application domains**, with **4–15 coexisting real defects** embedded per instance (**531 defect records** in total; median non-documentation source size 80.4 kLOC). Its defining shift is **completely stripping away issue bug descriptions and target file/function hints**, giving agents only a neutral Product Requirements Document (PRD), an unfixed repository snapshot, and an offline Docker environment across two independently evaluated tasks: **Task 1 (Test Generation)** and **Task 2 (Defect Discovery and Reporting)**. Benchmarking 7 frontier coding agents exposes a critical blind spot: **test validity (Head Pass Rate 91.47%) and change-focused coverage (CFG 80.48%) decouple sharply from real defect exposure (Fail-to-Pass 26.36%)**, while cross-file defect localization recall collapses to **2.00%–7.84%**.

## 1. Overview

Prior code-testing and bug-fixing benchmarks rely on two structural shortcuts (Table 1): (1) **pre-scoping the inspection target** (e.g., TestEval, TestBench, TestGenEval, CLOVER, TestExplora, and Active-SWE directly hand over target functions, entry-point APIs, or files to audit), bypassing the core challenge of mapping product requirements onto complex codebases; and (2) **relying on issue reports and a single-bug assumption** (e.g., SWE-bench, SWT-Bench, TDD-Bench Verified), which directly leak failure symptoms or stack traces.

SpecEngineeringBench formalizes each instance as a quadruple $(r_i, d_i, e_i, B_i)$—unfixed snapshot $r_i$, English PRD document $d_i$, isolated Docker runtime $e_i$, and a set of coexisting real defects $|B_i| \ge 4$. Agents observe only $(r_i, d_i, e_i)$ and operate **without issue descriptions, location hints, or exploration scope limits** on two independently evaluated tasks:
- **Task 1 (Test Generation, $\pi_1$)**: Autonomously explore the repository based on the PRD and author an executable Pytest suite $T_i$ (mandatory coverage of all three categories: `unit_test`, `integration_test`, and `acceptance_test`, registering exact `pytest_nodeid` entries in `/workspace/submission/test_cases.json`), without modifying production code or dependency configs.
- **Task 2 (Defect Discovery and Reporting, $\pi_2$)**: Independent of Task 1 (reusing no Task 1 tests), actively write and execute temporary test probes against $r_i$ and emit a structured defect report to `/workspace/submission/report.json` containing exact reproduction commands/scripts (`repro.sh`), raw log evidence, and root-cause locations at three granularities: **File / Function / 1-based Code Line**.

### Key Experimental Findings & Limitations

- **Evaluation Across 7 Frontier Coding Agents (Claude-Opus-5 / Sonnet-5 / Kimi-K3 / DeepSeek-V4.1-Flash / GLM-5.3 via Claude Code; GPT-6-Astra / GPT-5.6-Sol via Codex; all configured at high reasoning effort with no time cap)**:
  - **RQ1 — Severe Decoupling Between Test Validity/Coverage and Defect Detection (Tables 3 & 4)**: Across all 7 models, mean **HP = 91.47%**, **EC = 75.29%**, and **CFG = 80.48%**, yet **F2P is only 26.36%**. Auditing 49,317 registered tests across 500 evaluations from 5 systems reveals that **67.44% pass on both buggy and fixed snapshots (exposing zero defects)**, only 24.17% form valid F2P tests, and 8.39% fail on the fixed snapshot. Even within the **80–100% high change-coverage band**, F2P across models sits at just 24.24%–37.82%. Strategies diverge starkly: GPT-5.6-Sol achieves the highest F2P (**34.09%**) with the leanest suite (Num 32.91), while GPT-6-Astra reaches the highest coverage (CFG 87.01%, Num 162.62) at 27.56% F2P. The root cause is **Implementation-as-Oracle**: agents write assertions matching the current buggy code rather than the PRD specification.
  - **RQ2 — Sharp Drop in Fine-Grained and Cross-File Multi-Defect Localization (Tables 3 & 5)**: Mean Task 2 localization recall falls from **78.11%** at the file level to **51.29%** at the function level and **51.88%** at the hunk level; full distinct-bug localization sits at just **33.14%–49.04%** (peaking at GPT-6-Astra's 49.04%). Most critically, **cross-file bug localization drops to 2.00%–7.84%** (versus 40.63%–59.05% for single-file bugs), and all coexisting bugs in an instance are found in only **4.00%–11.00%** of cases (in **83.00%** of instances where GPT-6-Astra discovers at least one bug, it misses other coexisting defects—reflecting widespread premature stopping after finding an initial failure).
  - **RQ3 & RQ4 — Quantitative Failure-Mode Breakdown**:
    - Incomplete-implementation defects (missing input validation, incomplete output/data processing) form a universal blind spot: even when agents localize the right files, missing input validation still suffers 95.65% missed functions and 93.48% missed hunks.
    - Task 1 test-construction failures stem from **mock configuration errors (37.5%)**, **assertion mismatches (31.6%)**, and API/parameter errors (22.8%). Task 2 localization failures stem from **premature stopping (36.0%)**, underutilized evidence (30.9%), **truncated dependency tracing (25.0%)**, mistaking symptoms for root causes (25.0%), and conservative omission to protect precision (19.9%).
  - **RQ5 — Autonomous Test Authoring Significantly Beats Running Existing Tests Alone (Table 7)**: Comparing GPT-5.6-Sol running only existing repository tests versus writing new PRD-driven tests, autonomous test authoring boosts File / Function / Hunk localization recall by **+4.99 / +2.77 / +2.69 pp** (improving function recall on 31% of instances and hunk recall on 35%), accompanied by 15–16% more reports and modest precision trade-offs (-2.74 / -1.60 / -3.25 pp).
- **Limitations & Boundaries**:
  1. **Single-Language and Dataset Scale**: Currently covers 100 Python-only instances (with 14 replacement instances still awaiting defect-type labels at publication).
  2. **No Independent Replay of Task 2 Reproduction Evidence**: A Table 1 footnote acknowledges that although executable evidence is required, current scoring matches reported localization coordinates without independently replaying each report's reproduction script.
  3. **Ground-Truth Ceiling Bound to Reference Fixes**: Only documented defects resolved by reference PRs are scored; real undocumented PRD violations uncovered by agents (such as `Quoted dictionary keys` failing even on the fixed snapshot in Appendix C.2) can be penalized in HP or lower LP.

## 2. Evaluation & Verification Mechanisms

- **Fully Deterministic Out-of-Band Dual-Snapshot Verification**:
  - Uses **Harbor v0.23.0** container isolation to physically separate the Agent image from an independent Verifier image. The fixed snapshot $r_i^+$, reference patches, defect annotations, and executable coverage ranges remain exclusively accessible to the Verifier, while **Harbor enforces `nftables` egress blocking on Agent containers** (whitelisting only model API domains) to prevent leakage or cheating.
- **Four-Dimensional Execution Metrics for Task 1 (Countering the "Hollow High-Coverage" Illusion)**:
  - **Head Pass Rate (HP)**: Pooled pass rate of submitted tests on the **fixed snapshot $r_i^+$**, $\frac{\sum |H_i|}{\sum |T_i|}$, measuring compatibility with correct behavior and filtering erroneous assertions.
  - **Fail-to-Pass Rate (F2P)**: Instance-averaged fraction of tests that **fail on the buggy snapshot $r_i$ and pass on the fixed snapshot $r_i^+$** (confirmed via repeated dual-snapshot execution against flakiness), $\frac{1}{M}\sum \frac{|F_i|}{|T_i|}$, directly quantifying a test suite's **defect-discriminating power**.
  - **Entry Coverage (EC)** & **Change-focused Coverage (CFG)**: Overlap of the suite's line-coverage union on $r_i^+$ with Verifier-held target-feature reference lines $E_i$ and reference-fix changed lines $\Delta_i$.
  - **Num**: Average number of submitted test cases.
- **Multi-Granularity Localization & Strict Distinct-Bug Scoring for Task 2**:
  - Computes instance-averaged **Localization Recall (LR)** and **Localization Precision (LP)** across **File / Function (including module-level `<module>`) / Hunk ($\tau = 3$ line tolerance in buggy-snapshot coordinates, anchoring additions to source lines)**, measuring both completeness and false-positive discipline.
  - **Distinct Bug Localization**: Each reference PR represents one distinct real bug; credit is awarded only when the report **hits every reference file, every function symbol, and more than 50% of reference edit hunks** for that bug, broken down separately across single-file bugs, cross-file bugs, and 100%-all-bugs-found instances.
- **Strict Completeness & Zero-Submission Accounting (Verified in `eval/specbench.py`)**:
  - `specbench collect` and `specbench score --require-complete` enforce full 100-instance completeness, preventing dropped crashed trials from inflating averages.
  - All three missing-submission states (`no_submission` / `empty-submission.json`) score zero across the 100-instance mean without polluting the pooled HP denominator; code-level assertions verify exact consistency between `HP * Num` and per-case `fixed_exit == 0` counts in `testcase_results`.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Reject the "High Pass Rate + High Coverage = High-Quality Tests" Fallacy**:
  - Refutes the common mistake of using pass rate (HP) or line coverage (EC/CFG) as a proxy for code-verifier quality: **67.44% of agent-written tests are indiscriminate rubber-stamp assertions (Implementation-as-Oracle) that pass on both buggy and fixed code**.
  - Whenever auditing code verifiers or generated unit tests, Judge KB must mandate **differential dual-snapshot verification (Fail-on-Buggy & Pass-on-Fixed F2P checks)** rather than positive-only pass or coverage checks.
- **Network Isolation & Completeness-Enforced Scoring Audits**: Harbor `nftables` egress blocking + separate Verifier containers + `specbench score --require-complete` prohibiting trial skipping + clean pooled-denominator handling for empty submissions should serve as engineering defaults for execution benchmarks.
- **Anti-Clue-Leakage Audits**: Establishes a crisp task-authenticity criterion for software engineering benchmarks—prompts that hand over stack traces, target function names, or single-bug hints test localized code completion rather than genuine specification verification.

### Extended Implications for Closed Loops & Calibration

- **Warning for AutoBench's Own Builder (Spec-to-Oracle Drift)**: Asking a coding agent to auto-write verifiers or unit tests for newly synthesized benchmarks carries a nearly 70% probability that it writes "self-consistent assertions" mirroring the buggy code rather than discriminative assertions grounded in the specification. Any AutoBench verifier-generation loop must jointly validate generated tests against **the specification AND defective negatives (mutants or buggy snapshots)**, enforcing a white-box F2P contract gate.

## 4. Primary Sources & Provenance

- Original Collection Table: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 1)
- Paper (arXiv): https://arxiv.org/abs/2611.32973
- Code & Scoring Harness (`specbench`): https://github.com/TokenWave-AI/SpecEngineeringBench
- Project Page: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face Dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
