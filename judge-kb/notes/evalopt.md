---
title: 'EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)'
short_name: EvalOpt (Microsoft AgentOpt)
year: 2026
authors: Microsoft, Fudan, USC, XJTU, SJTU, Yale (Muzhao Tian, Anzhe Cheng, Zezi Zeng, Yifan Yang, Yan Li, Xin Gao, Zisu Huang, Jingwen Xu, Mingxi Cheng, Bei Liu, Kai Qiu, Qi Dai, Dong Chen, Yue Dong, Xiaoqing Zheng, Chong Luo)
tags:
- Judge Calibration & Alignment
- Rubric Design
- Open-Ended & Deliverable Grading
category: 19-auto-benchmark
one_liner: Evolves pointwise open-ended evaluators via cross-source disagreement mining and split implementation/effectiveness checks, hitting 69.6% agreement across 19 domains.
links:
  paper: https://arxiv.org/abs/2612.02431
  code: https://github.com/microsoft/EvalOpt
  blog: https://microsoft.github.io/EvalOpt/
---

# EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)

**English** | [中文](./evalopt.zh.md)

> **Overview**: EvalOpt (`arXiv:2612.02431`, sibling to [EnvOpt](./envopt.md) in Microsoft's AgentOpt series) targets the central bottleneck of open-ended evaluation: **humans can rapidly judge which of two outputs is better, yet struggle to write executable scoring programs; under tight annotation budgets, random pair sampling wastes labels on ties, while breadth-first prompt search prematurely discards sound ideas whose edits were simply not implemented faithfully**. Keeping base-model weights frozen, EvalOpt converts sparse human pairwise preferences into pointwise-deployable three-layer white-box scoring programs (`Task Sheet → Observations → Preference Program`) via two pillars: (1) **within-dimension cross-source disagreement mining** (plus random anchors to expose shared blind spots—boosting decisive-label yield by **+37.3%** and cutting tie rate from **36% to 13%** on slide decks); and (2) **depth-first diagnostic evolution** (strictly separating implementation checks from effectiveness checks, maintaining `W / R / B` states, **retaining execution diagnostics and structured Lessons even when rolling back code**, and sealing the validation set from the evolving agent). Across 19 domains in 4 task families, EvalOpt raises held-out human-preference agreement from 61.5% (Seed) to **69.6% (+8.0 pp)**, beating the strongest baseline GEPA by **+5.5 pp**, with independent downstream validation in Critique revision (60.8% human win rate) and Qwen3.5-9B reward training (59.1% win rate).

## 1. Overview

- **Core Problem**: Open-ended tasks—slide decks, web design, image/3D generation, long-form text generation, and automated research—lack deterministic unit tests and are costly to label at scale. Existing prompt/program optimization methods suffer two structural weaknesses: random sampling of preference pairs wastes annotation budget on uninformative ties, and abandoning an edit direction the moment a rule change fails to lift score immediately kills complex, valid hypotheses before they are properly realized.
- **Overall Framework**: EvalOpt formalizes an evaluator as an editable, **pointwise-at-deployment** white-box scoring program $E_\theta$: given a single task $x$ and a single candidate output $y$ (text, image, or multimodal), without seeing rival outputs or human labels, it maps through a `Task Sheet → discrete structured Observations → conditional Preference Program` to emit intermediate traces and a scalar score $\bar{s}_\theta(x,y)$ (median across repeated independent runs). Outer-loop cross-source disagreement mining acquires high-information human pairwise labels, driving a depth-first diagnostic evolution loop.

### Key Experimental Findings & Limitations

- **19-Domain Main Benchmark (Table 1, 4 task families, GPT-5.6 Sol, 5 independent search runs)**: Spans **Structured Visuals (SV1–5)** (single slides, full decks, Design2Code, WebDev Arena), **Images & 3D (IG1–6)** (captioning, generation, editing, 3D), **Text Generation (TG1–5)** (summarization, long-form QA, WMT MQM translation, instruction following, dialogue), and **Automated Research (AR1–3)** (research ideation, ablation planning, peer review). Primary metric is **Decisive-Pair Accuracy** (predicted ties count as incorrect), using 3-run medians on Val/Test:

| Optimization Method (Same Seed, Human Feedback & Search Budget) | SV (5) | IG (6) | TG (5) | AR (3) | **19-Domain Mean (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Seed Evaluator (initial domain baseline) | 61.7 | 58.6 | 67.6 | 57.0 | 61.5 |
| Learned Signal Fusion (reweighting fixed signals only) | 63.7 | 60.2 | 69.0 | 57.5 | 63.0 (+1.5) |
| Meta-Harness | 64.2 | 60.9 | 69.9 | 57.8 | 63.7 (+2.2) |
| SkillOpt | 64.8 | 60.7 | 70.3 | 58.3 | 63.9 (+2.4) |
| GEPA (strongest program-optimization baseline) | 64.7 | 61.6 | 69.4 | 59.3 | 64.1 (+2.6) |
| **EvalOpt** | **70.6** | **67.2** | **74.6** | **64.2** | **69.6 (+8.0 vs. Seed, +5.5 vs. GEPA)** |

- **Universal gains across all 19 domains**: Positive improvements on every single domain ranging from **+3.6 to +11.3 pp** (led by SV4 PresentBench +11.3 pp, AR3 AAAR peer review +11.2 pp, IG3 image editing +10.9 pp, IG2 HPDv2 +10.5 pp, and SV3 WebDev +10.2 pp).
- **Search Strategy & Core Component Ablations (4-domain mean: SV3 WebDev, IG1 image captioning, TG1 summarization, AR1 research ideation; 100-unit budget)**:

| Strategy / Single-Component Ablation | 4-Domain Test Accuracy (%) | Delta vs. Full | Mean Revisions per Direction |
| :--- | :---: | :---: | :---: |
| **Full EvalOpt (diagnostic continuation)** | **72.1%** | — | **3.8** |
| Fixed Patience (fixed revision cap) | 68.2% | **-3.9 pp** | 3.6 |
| History-based Search (keeps history, free to switch each step) | 67.4% | **-4.7 pp** | 1.6 |
| Ablation: switch immediately on first unconfirmed edit | 67.1% | **-5.0 pp** | — |
| Ablation: No Retained History (drop failed history) | 67.6% | **-4.5 pp** | — |
| Ablation: remove case-level Trace feedback (score only) | 68.0% | **-4.1 pp** | — |
| Ablation: No Staging (disable staging state) | 68.1% | **-4.0 pp** | — |

- **Key ablation takeaway**: EvalOpt and Fixed Patience average nearly identical revisions per direction (3.8 vs. 3.6), yet EvalOpt scores **+3.9 pp** higher—proving the gain comes from **execution-trace-guided continuation**, not mechanically running more retries.
- **Empirical Annotation Efficiency of Preference Mining (SV1 live human labeling + 4-domain replay)**:
  - **SV1 live slide annotation** (matched budget: 100 slide pairs, 400 questions [100 overall + 300 dimension-level], 900 individual ratings; double-blind with third-annotator adjudication): decisive labels rise from **236 to 324 (+37.3%**; decisive rate **81% vs. 59%**), ties plunge from **144 to 52 (36% → 13%)**, and decisive yield per 100 ratings climbs from **26.2 to 36.0** (overall preferences 78 vs. 54; dimension-level preferences 246 vs. 182).
  - **4-domain labeled replay (100-pair budget)**: Cross-source disagreement mining boosts test accuracy over random sampling from **70.3%** to **72.1% (+1.8 pp)** (total cost 106 vs. 102 units).
- **Independent Downstream Validation (C2 Critique Revision & C3 Reward Training, 4-domain mean)**:
  - **Blind human win rate (ties = 0.5 win)**: In C2 Critique revision (GPT-5.6 Sol generator), EvalOpt-guided revision beats Seed-guided revision at **60.8%** win rate and unguided self-revision at **58.9%**. In C3 frozen-evaluator reward training of Qwen3.5-9B, EvalOpt-trained policies beat Seed-trained policies at **59.1%**.
  - **Out-of-loop objective external metrics improve in tandem (Tables A14–A15)**: Web functional requirement pass rate rises C2 `79.1% → 84.5% (+5.4 pp)` / C3 `68.4% → 74.3% (+5.9 pp)`; image caption VQAScore rises C2 `76.4 → 79.5 (+3.1)` / C3 `70.5 → 75.5 (+5.0)`; summarization faithfulness AlignScore rises C2 `82.5 → 85.1 (+2.6)` / C3 `75.5 → 79.1 (+3.6)`.
- **Limitations & Boundaries**:
  1. **Requires diagnosable intermediate traces**: Removing case-level traces costs 4.1 pp; black-box single-scalar judges cannot directly leverage the implementation-check mechanism.
  2. **Evolution diagnostics remain LLM inference**: Root-cause attribution and continue/terminate decisions are not formal proofs and can misdiagnose failures, requiring independent checks plus step and consecutive-rejection circuit breakers.
  3. **Cross-domain transfer untested**: Each of the 19 domains evolves a dedicated evaluator independently; zero-shot cross-domain reuse is not evaluated.
  4. **Residual validation overfitting & downstream hacking risk**: Even with a sealed validation set, repeated promotion checks still carry adaptive overfitting risk (mitigated in the open-source release via tightening spending thresholds), and higher offline preference agreement does not automatically guarantee immunity to downstream reward hacking—independent external objective probes remain essential.

## 2. Evaluation & Verification Mechanisms

- **Three-Layer Decoupled Pointwise Evaluator Spec (Open-Source JSON Reference Architecture)**:
  1. **Task Sheet**: Generated once per task $x$ and shared across all candidates for that task, extracting task category, target style, required elements, and contextual priors.
  2. **Observations**: Records explicit discrete observable facts for a single candidate (e.g., `missing_major_elements: 0 / 1 / 2 / 3+`), supporting both full-resolution and glance-level inspections.
  3. **Preference Program**: Maps discrete observations to utility scores via global rules and **task-conditioned rules** (e.g., `saturation when category in [landscape_nature]: 0 -1 ... 4 +1`), deployed strictly pointwise and aggregated via median over repeated runs.
- **Pillar 1: Within-Dimension Cross-Source Disagreement Mining**:
  - **Source grouping (de-duplicating correlated proxies)**: Signals sharing the same base model or underlying metric are placed in one source group; on any quality dimension $q$, each source group casts **at most 1 vote** (abstaining if internally contradictory), preventing correlated proxies from stuffing the vote.
  - **Within-dimension conflict ranking**: Counts opposite preferences exclusively between **distinct source groups on the same quality dimension $q$** (cross-dimension conflicts, ties, and missing votes never count):

    $$P(r) = \sum_q I_{\mathrm{within}, q}(r)$$

  - **Random anchors & task-disjoint splits**: Prior to ranking, a random anchor subset is carved out by hashing the raw input ID (keeping all candidate pairs for a given input strictly inside one split to prevent Train/Val/Test leakage), specifically exposing shared blind spots where every existing signal errs identically.
  - **Strict boundary**: Automated signals decide only **which pairs to send to humans**, never the ground-truth winner; target preferences come strictly from blind human annotations or audited protocol-matched historical labels.
- **Pillar 2: Depth-First Diagnostic Evaluator Evolution**:
  - **Split verification (Implementation Check vs. Effectiveness Check)**: Every optimization direction (target error pattern + proposed fix) locks two independent gates upfront:
    - *Implementation Check*: Audits **execution traces** rather than just reading code diffs, confirming the evaluator actually records the intended distinguishing observation on target error cases and consumes it properly in the scoring program. The open-source release adds a **Blind Second Reader** inspecting both outputs side-by-side without knowing the human winner: if the blind reader spots a clear quality gap while the pointwise evaluator scores both in the same bucket, the system immediately diagnoses **Scale Saturation** and directs finer bucket resolution rather than discarding the idea.
    - *Effectiveness Check*: Triggered only after Implementation Check passes; tests whether human-preference agreement improves on Train/CHECK while enforcing zero regression on pre-registered **Contrast Cases** (the open-source implementation splits tasks disjointly into `FIT / CHECK / CONFIRM` and pairs a one-sided sign test with a Cochran–Mantel–Haenszel test stratified by existing score differences to confirm genuine incremental predictive power).

| Implementation Check | Effectiveness Check | Direction-Control Action |
| :---: | :---: | :--- |
| **Failed** | — (do not reject idea on score alone) | **Stay on the same direction and fix implementation** (add missing observation, fix rule consumption, or refine saturated scale) |
| **Passed** | **Passed** | Direction validated; advance via `Confirm / Stage` state machine |
| **Passed** | **Failed** | Faithful implementation still yields no gain → **terminate direction decisively**, archive failure evidence, and restart a new direction from `B` |

- **Three-State Version Machine (`W / R / B`) & "Roll Back Code, Retain Diagnostics"**:
  - `W` (Working): Active mutable draft permitted to explore temporary chains within shared step and loss budgets.
  - `R` (Reference): Local confirmed checkpoint and rollback anchor within the current optimization direction.
  - `B` (Best): Global best selected solely on the sealed validation set `Val / CONFIRM`; every new direction resets `W = R = B`.
  - Candidate verdicts: `Confirm` (supported gain over `R` ∧ non-negative vs. parent ∧ all mechanism and contrast checks pass → `R ← C, W ← C`), `Stage` (executable, no rejection triggers, within staging limit → `W ← C`, `R` unchanged), `Roll back` (material regression, mechanism failure, or staging exhausted → `W ← R`).
  - **Evidence outlives discarded candidates**: Even when candidate `C` is rolled back, its execution traces, paired deltas, CMH test outputs, and distilled structured **Lessons** (supporting cases, applicability scope, exceptions, and protected correct precedents) persist permanently in history $H$; **the controller automatically rejects verbatim re-proposals of previously falsified rules**.
  - **Ladder-style sealed validation**: `Val / CONFIRM` cases and traces stay **completely sealed** from the evolving agent, returning only promotion status plus the current best score; the open-source release tightens promotion thresholds progressively (spending threshold) across repeated checks on CONFIRM to curb adaptive overfitting.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Maximize scarce human calibration budgets with cross-source within-dimension disagreement mining + random anchors**: Prioritize sending pairs where distinct model families disagree on the **same evaluation dimension** for blind expert labeling, while reserving input-ID-hashed random anchors to uncover shared blind spots—boosting decisive-label yield by ~37% and slashing wasted ties.
- **Replace black-box holistic prompts with three-layer white-box specs**: Factoring open-ended grading into `Task Sheet` (task priors) → `Observations` (discrete objective observations) → `Preference Program` (task-conditioned utility scoring) preserves fast pointwise deployment while unlocking inspectable execution traces and incremental statistical tests.
- **Gate evaluator iterations with "Implementation Check first, Effectiveness Check second" plus blind scale-saturation detection**: After editing a rubric, audit error-case traces first to confirm the judge actually observes and uses the new criterion (and apply a blind pair-reader to spot collapsed rating buckets) before judging effectiveness on CHECK and contrast cases—avoiding premature abandonment of valid fixes (switching on first unconfirmed edit costs **-5.0 pp**).
- **Enforce task-disjoint three-way splits and sealed validation**: Group pairs strictly by input ID across `FIT / CHECK / CONFIRM` to eliminate cross-split leakage, seal final validation traces from the optimizer agent (exposing only promotion decisions and aggregate score), and tighten statistical thresholds over repeated promotions.
- **Roll back code while permanently archiving failure diagnostics and Lessons**: Dropping failed history costs **-4.5 pp** and dropping case-level traces costs **-4.1 pp**. Whenever a grader revision is reverted, persist the triggering examples, failure mode (unfaithful implementation vs. falsified hypothesis), and rejected rule signatures so subsequent rounds stop repeating dead ends.

### Implications for Closed Loops & Calibration

- **Cross-check offline preference agreement against out-of-loop objective metrics**: EvalOpt pairs blind human win rates with out-of-loop objective metrics (functional pass rate, VQAScore, AlignScore) in downstream C2/C3 evaluation, showing that automated judge evolution must never rely solely on internal agreement—independent external probes are required to verify real generalization and catch covert reward hacking.

## 4. Primary Sources & Provenance

- Primary collection entry: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 8)
- Paper: [arXiv:2612.02431 — EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback](https://arxiv.org/abs/2612.02431)
- Open-source repository: [microsoft/EvalOpt](https://github.com/microsoft/EvalOpt) (MIT License)
- Project homepage: [microsoft.github.io/EvalOpt](https://microsoft.github.io/EvalOpt/)
- Review scope: Primary-source verified (full close reading of `arXiv:2612.02431v1` HTML, plus official `microsoft/EvalOpt` repository `README.md` and `docs/overview.md`).
