---
title: 'EvoCowork: A Benchmark for Real-World Office Tasks'
short_name: EvoCowork
year: 2026
authors: PKU (OpenDCAI), SYSU, SJTU, MUC, Beihang, USTC (Zhou Liu, Xingyan Chen, Wentao Zhang et al.)
tags:
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: 240-task, four-modality Harbor office benchmark showing single-modality self-evolution gains fail to transfer to cross-file collaboration.
links:
  paper: https://arxiv.org/abs/2610.14828
  code: https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark
---

# EvoCowork: A Benchmark for Real-World Office Tasks

**English** | [中文](./evocowork.zh.md)

> **Overview**: Built by PKU OpenDCAI and collaborating universities (2026-10; repository `CoworkEvoBench` v0.5), EvoCowork is a 240-task office deliverable and harness-level recursive self-improvement (RSI) benchmark spanning four balanced modalities—PPT, Word, Excel, and cross-file collaboration (60 tasks each, 59 task families, 11 open-source upstream sources). Packaged in Harbor 0.21.0 containers and graded via deterministic native-file checks plus VLM visual rubrics (70/30), it enforces leakage-group-disjoint splits across Feedback (90), Selection (30), Final ID (60), and Final OOD Cross-office (60). Headline finding: while ACE and AHE improve in-domain single-modality scores by +4.90 / +2.64, transfer to cross-file OOD tasks is only +0.03 / -1.72; moreover, white-box positive/negative grader checks and blind human agreement rank the four modalities in exact reverse order.

## 1. Overview

- **Core Scientific Question**: With model weights frozen, do harness-level recursive self-improvement updates (editing a context playbook or rewriting harness code) learned from single-modality office feedback translate into reusable general workflows—or merely overfit feedback tasks? Specifically, do those gains transfer to Cross-office workflows demanding multi-file numerical consistency and native editability?
- **Four-Modality Balanced Matrix & Work-Centered Design**:
  - **240 tasks** total (60 Presentation + 60 Document + 60 Spreadsheet + 60 Cross-office) covering 59 deduplicated task families, 11 license-compatible public sources, **625 input files**, and **532 required deliverables** (the 60 Cross-office tasks alone account for 343 deliverables, averaging 5.7 coordinated output files per task).
  - Deliverables must simultaneously satisfy **factual accuracy**, **native editability** (preserving live formulas and native chart/table objects rather than static screenshots or hardcoded constants), and **cross-file consistency**.
- **Leakage-Safe Controlled RSI Protocol**:
  - Partitioned strictly by **leakage groups** (connected components sharing source files, templates, entities, or near-duplicate workflows stay locked in the same split):
    - **Feedback (90 tasks)**: 30 PPT / 30 Word / 30 Excel, 0 Cross-office—exposes full trajectories, deliverables, scores, and rubric diagnostics to the evolver.
    - **Selection (30 tasks)**: 10 per single modality—exposes only metered aggregate validation scores (capped at 4 queries, up to 3 candidates, 24 hours, and 100M update tokens).
    - **Final ID (60 tasks)**: 20 per single modality (in-domain generalization).
    - **Final OOD (60 tasks)**: All 60 Cross-office tasks (compositional cross-file transfer).
  - The chosen candidate is strictly frozen before entering Final and evaluated head-to-head against the shared seed harness $H_0$ (an office-adapted mini-SWE-agent 2.4.6) under identical model (GLM 5.3) and budgets (80 API calls, 2M tokens/task, 600–3,600 s timeout).

### Key Experimental Findings & Limitations

- **Static Evaluation (Table 3, 240 tasks, 100× mean reward)**:
  - Best static setup is **GLM 5.3 + Claude Code** (Overall **42.25**: PPT 49.16, Word 42.48, Excel 46.76, Cross-office **30.62**); under Sonnet 5, rankings are MSA (38.08), OpenHands (36.73), Claude Code (33.85), and OpenCode (32.47). Every system scores far lower on Cross-office than on single modalities; on the 48-task Expert slice, five frontier models (including GPT6 Astra and Kimi K3) score only **3.54–6.06** on Cross-office.
  - Swapping harnesses for the same model causes huge swings: GLM 5.3 drops from 42.25 on Claude Code to 22.21 on OpenHands, with missing-deliverable rates surging to 56.3% (OpenHands) and 55.2% (OpenCode), underscoring tight coupling between harness engineering and model capability.
- **Harness RSI & Cross-Modal Transfer (Table 4, GLM 5.3 + MSA $H_0$, 120 Final tasks)**:
  - **Frozen $H_0$**: Selection 47.44, Final ID 45.83, Final OOD Cross-office 28.68, All 37.25 (single-rerun noise scale: 0.37 pts).
  - **ACE** (updates only `playbook.md` to 72 rules / 48.9 KB; **2.75M** update tokens): Selection **+7.55**, Final ID **+4.90**, but Cross-office only **+0.03** (within noise), All +2.46.
  - **AHE** (edits `agent.py`, `environment.py`, and `systemprompt.md`; **12.66M** update tokens—4.6× ACE): Selection **-7.03**, Final ID **+2.64**, Cross-office **-1.72**, All +0.46.
- **Failure Root-Cause Anatomy (Table 6 & Appendix H)**:
  - Across static and evolved systems alike, the top error source is **factual/calculation errors** (15.4%–55.8%), followed by **native-structure corruption** (5.0%–22.1%, e.g., lost live formulas or cropped images retaining promotional watermarks) and **missing deliverables**.
  - Engineering root cause of AHE's negative transfer: newly injected completion-check code called `content.split("\n")` on list-typed messages, triggering an `AttributeError` that crashed **31/120 (25.8%, including 17 Cross-office)** runs (mean score on crashed runs: 6.04 overall, 0.45 Cross-office). On the 89 clean non-crashing runs, post-hoc diagnostics show AHE beating $H_0$ by **+6.41** (ID +7.84 / OOD +4.87)—though the authors stress this post-hoc split is strictly diagnostic, not a substitute for repaired evaluation.
  - Meanwhile, ACE's 72 playbook rules include a tactic of writing key numbers redundantly in both tables and text boxes to satisfy text extractors, edging toward mild specification gaming.
- **Limitations & Boundaries**:
  1. Purely offline file-sandbox evaluation without live collaborative SaaS state or internet interaction.
  2. Most configurations run once per task without multi-seed or leakage-group-clustered confidence intervals.
  3. Spreadsheet and Document graders do not yet converge cleanly to 0 on empty/corrupted outputs (mixing penalties with positive credit for untouched protected regions), and Document Expert exhibits a 20-task all-zero floor effect.

## 2. Task, Environment & Data Construction

- **Source-Grounded Adaptation Across 11 Public Sources**:
  - Draws from PPTArena (31), OfficeBench (61), AutomationBench (50), OmegaUse-OfficeVal (32), SpreadsheetBench-2 (19), Cowork-Bench (20), Spreadsheet-RL (12), TheAgentCompany (6), Workspace-Bench-Lite (4), llm-docx-editing (3), and FORTE (2).
  - Rather than porting prompts verbatim, every task undergoes five transformations: freezing input files with content hashes and upstream commits (`metadata/provenance.json`), converting implicit requests into explicit verifiable deliverable contracts, stripping volatile network/app state, manually verifying AI-assisted reference solutions and atomic rubrics item-by-item, and rewriting or hardening weak upstream graders.
- **Standardized Harbor 0.21.0 Task Packaging**: Each task resides in an isolated directory (`instruction.md`, `task.toml`, `rubric.json`, `environment/Dockerfile`, `data/input_files/`, `solution/`, `tests/`, `metadata/`), accompanied by `validate-public-tasks`, `freeze_benchmark_release.py --check` (verifying content locks, splits, and leakage groups), and streaming JSONL manifests; at runtime agents see only instructions and inputs, with reference solutions and judge internals strictly isolated.
- **Dual-Track Structural Taxonomy + Empirical Difficulty Calibration**:
  - Structural classes (`S1–S4 / D1–D4 / X1–X4 / C1–C4`) encode workflow complexity (never raw page or row count) and serve solely as boundary tie-breakers.
  - Difficulty tiers come from a frozen calibration panel (Sonnet 5 × Claude Code / OpenCode / OpenHands): tasks are ranked by empirical mean score $\bar{r}_i$ and split by pre-committed **20/30/30/20** quantiles into **12 Easy / 18 Medium / 18 Hard / 12 Expert** per modality (48/72/72/48 total), validated for monotonic transfer on held-out GLM 5.3 across four harnesses (the sole inversion occurs at the Document Hard–Expert boundary, caused by 20/60 tasks tying at 0 on the calibration panel and forcing tie-breaker splits).

## 3. Takeaways for Benchmark Construction (Builder)

- **Partition strictly by leakage connected components**: Lock all tasks sharing source files, templates, or near-duplicate workflows into the same split (`Feedback / Selection / Final`) to block subtle leakage during benchmark construction or self-evolution.
- **Apply a five-step upstream porting checklist with release locks**: Whenever adapting public sources, commit `provenance.json` (exact commit, license, hashes), standalone `Dockerfile`, explicit deliverable contracts, hardened graders, and immutable `freeze_benchmark_release` checks.
- **Watch for zero-score floor ties during probe-based difficulty calibration**: Pre-committed quantiles (20/30/30/20) require a discriminating probe panel; when a large block of tasks scores identically at 0 (e.g., 20/60 Document tasks), Hard/Expert boundaries collapse into arbitrary tie-breaks that invert on stronger models—use stronger or more diverse probe panels to break floor ties.

### Implications for Closed Loops & Evolution

- **Always reserve an OOD compositional holdout against single-axis overfitting**: When evolving builder guidelines or agent harnesses, never rely solely on one dev split or grand mean; report in-domain generalization (ID) separately from multi-component compositional transfer (OOD).
- **Gate code-level self-evolution with regression unit tests and malformed-input smoke checks**: AHE spent 4.6× more update tokens only to lose its entire gain to an untested `list`-vs.-`str` `AttributeError` crashing 25.8% of runs. Any automated code or prompt ratchet must pass heterogeneous message-format and error-recovery smoke tests before adoption—otherwise stick to lower-risk playbook updates.
- **Account for Selection–Final divergence on small validation splits**: Small validation splits (30 tasks) introduce enough variance for AHE to drop -7.03 on Selection yet edge up +0.46 on Final; ratchet decisions must factor in empirical rerun noise scale and crash attribution.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2610.14828 — EvoCowork: A Benchmark for Real-World Office Tasks](https://arxiv.org/abs/2610.14828)
- Code repository: [DeepThinkingZhouLiu/cowork-evolution-benchmark](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark) (Release `cowork-evo-240-v0.5`)
- Primary collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
