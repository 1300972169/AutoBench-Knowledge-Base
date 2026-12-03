---
title: 'EvoCowork: A Benchmark for Real-World Office Tasks'
short_name: EvoCowork
year: 2026
authors: PKU (OpenDCAI), SYSU, SJTU, MUC, Beihang, USTC (Zhou Liu, Xingyan Chen, Wentao Zhang et al.)
tags:
- Solvability & Grader Self-Checks
- Open-Ended & Deliverable Grading
- Judge Calibration & Alignment
category: 07-cowork-multi-turn-benchmark
one_liner: 240-task office deliverable benchmark revealing that white-box grader audits and blind human error rank the four modalities in exact reverse order.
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

## 2. Evaluation & Verification Mechanisms

- **Artifact-Aware Hybrid Grading Architecture**:
  - Every task runs a task-specific deterministic programmatic grader checking file validity, native editable structure, factual values, live formulas, cross-file consistency, source provenance, and protected-region integrity.
  - For visually formatted PPTX/PDF tasks (all 60 PPT tasks plus 36/60 Cross-office tasks), a fixed Codex–VLM visual rubric evaluates hierarchy, spacing, balance, fidelity, and polish (supplying reference renders for exact-replication tasks and withholding them for open generation), combined via $r_{i,a,s} = 0.7\,r^{\mathrm{det}}_{i,a,s} + 0.3\,r^{\mathrm{vis}}_{i,a,s}$ while storing both sub-scores independently; Word, Excel, and the remaining 24 Cross-office tasks use purely deterministic grading ($r = r^{\mathrm{det}}$).
  - **Strict infrastructure-fault isolation**: Renderer, VLM, or provider outages are tagged separately as evaluation infrastructure errors and never silently converted into 0 agent scores.
- **720-Run Exhaustive White-Box Implementation Audit (`Ref / Empty / Corrupt`)**: Replays three probes across all 240 tasks inside offline frozen Docker images (tolerance $10^{-6}$):
  - **Reference solutions (expected 1.0)**: **1.00 (240/240)** across all four modalities.
  - **Empty output directory / corrupted byte payloads (expected 0.0)**: **1.00** on both PPT and Cross-office, but only **0.88 / 0.88** on Document (7 tasks retain positive credit: 6 earn 0.10 for untouched protected regions, 1 earns 0.25 for lacking placeholders) and only **0.45 / 0.43** on Spreadsheet (15/16 tasks keep 0.05–0.20 positive credit on harmless checks, while 18 fall into negative scores from -0.20 to -0.10 via penalties). A spot check on 7 revised Excel tasks confirms replacing live formulas with constants cuts scores to 0.75–0.79.
- **240-Sample Blind Human Alignment Audit**: Stratified by modality × difficulty × four auto-score bands (`0`, `(0, 33]`, `(33, 67]`, `(67, 100]`) across 1,440 static outputs (60 per modality), graded double-blind by 3 independent office experts per modality on a 3-level ordinal scale (`satisfied / partially / not`) with third-expert adjudication (480 independent ratings):
  - Inter-annotator agreement is exceptionally high: ordinal Krippendorff's $\alpha$ reaches **0.969 (PPT) / 0.994 (Word) / 0.981 (Excel) / 0.983 (Cross-office)**.
  - Automated-vs.-human-consensus Score MAE (0–100 scale): **Excel 3.779 < Cross-office 7.393 < Word 8.501 < PPT 9.576**—**exact reverse order of the white-box audit above**, proving empirically that programmatic implementation hygiene and alignment with human business judgment are orthogonal, non-interchangeable dimensions.
- **Stratified Human Audit of Task Packages (96 tasks, Appendix E)**: 24 tasks per modality stratified by difficulty and upstream source were double-blind reviewed by 3-person panels for instruction unambiguity, reference completeness, and requirement satisfaction (192 ratings; Krippendorff's $\alpha = 0.86$, 92/96 two-reviewer agreement), catching 10 Flags + 2 Rejects (7 ambiguous instructions, 5 reference-solution omissions), all revised and re-verified prior to release.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Adopt the dual-axis "white-box triad × blind human MAE" calibration protocol**: EvoCowork's data proves that passing `Ref=1 / Empty=0 / Corrupt=0` does not guarantee human alignment (PPT: 1.00 white-box vs. 9.58 MAE; Excel: 0.43 white-box vs. 3.78 MAE). Evaluation pipelines must mandate both **implementation-robustness checks** (preventing positive credit on broken negatives or negative-score drift) and **stratified blind human alignment checks** (including zero-score strata and 3-rater adjudicated Krippendorff's $\alpha$) as independent gates.
- **Verify native editability and anti-flattening invariants**: For office deliverables, explicitly test that live formulas are not replaced by constants (deducting 21%–25% empirically), protected regions remain intact, embedded images lack residual artifacts, and cross-file summaries reconcile numerically—while never turning renderer/VLM outages into 0 scores.
- **Audit rubrics against playbook gaming**: ACE's evolved tactic of duplicating key figures in both tables and text boxes to boost text-extractor hits warns evaluators to inspect rubrics for redundant-dumping or format-duplication loopholes.

### Implications for Closed Loops & Calibration

- **Reserve an OOD compositional holdout against single-axis overfitting**: When optimizing evaluators or agent workflows, never judge progress on a single dev split or overall mean alone; report in-domain generalization (ID) separately from multi-component compositional transfer (OOD).
- **Gate code-level edits with regression tests and fault-tolerance smoke checks**: AHE spent 4.6× more update tokens only to crash 25.8% of runs on an untested `list`-vs.-`str` `AttributeError`; any modification to grading or harness code must pass malformed-message smoke tests before deployment.
- **Guard against small-validation-set selection noise**: On a 30-task Selection set, noise caused AHE to drop -7.03 on Selection while ticking up +0.46 on Final; version-selection decisions should always incorporate empirical rerun noise scale and crash attribution.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2610.14828 — EvoCowork: A Benchmark for Real-World Office Tasks](https://arxiv.org/abs/2610.14828)
- Code repository: [DeepThinkingZhouLiu/cowork-evolution-benchmark](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark) (Release `cowork-evo-240-v0.5`)
- Primary collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
