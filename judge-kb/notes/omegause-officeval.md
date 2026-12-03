---
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
tags:
- Rubric Design
- Deterministic Verification
- Open-Ended & Deliverable Grading
category: 07-cowork-multi-turn-benchmark
one_liner: '100-task office benchmark pairing deterministic code graders, multiplicative usability gates, symmetric rework penalties, and labor/price weighting.'
links:
  paper: https://arxiv.org/abs/2607.27155
  code: https://github.com/baidu-frontier-research/OmegaUse-OfficeVal
  blog: https://omegause-officeval.github.io/
  dataset: https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal
---

# OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding

**English** | [中文](./omegause-officeval.zh.md)

> **Overview**: Fully open-sourced by Baidu's Agent Frontier Team (July 2026), OmegaUse-OfficeVal comprises 100 long-horizon office-suite tasks spanning 220 multimodal input files (audio, video, images, DOCX, PPTX, XLSX, and PDF) and 115 final deliverables. Each task is grounded with two task-level economic anchors—**measured human labor time (mean 2.32 h, max 8.35 h)** and a **market price proxy (mean \$6.86)**. Rather than relying on drifting LLM-as-a-Judge evaluators, the benchmark compiles 219 usability gates and 2,009 completion criteria with negative damage penalties into pure deterministic code graders through iterative "Human–Code Discrepancy Resolution." On evaluation, the strongest model (GLM-5.2, 17.91) still trails the junior human baseline (27.79) by ~10 points, economic value weighting flips the leaderboard leader to Qwen3.7-Plus, and pure coding actions (14.41) dramatically outperform pure GUI actions (0.78) on long-horizon deliverable creation.

## 1. Overview

- **Core Problem**: Existing economic-productivity benchmarks (GDPVal, RLI, ALE) often release only partial subsets or withhold reference outputs, estimating economic value coarsely by broad occupation class. Meanwhile, prior office and GUI benchmarks (OfficeBench, OSWorld, etc.) emphasize short-horizon actions or intermediate state checks rather than task-level economic grounding—asking whether the final deliverable is immediately usable and how much human labor or outsourcing spend it represents.
- **Three Design Principles**:
  1. **Authentic Junior-Level Office Requests**: Preserves natural, colloquial high-level delegation prompts requiring ready-to-use complete office files while remaining **trajectory-agnostic**—agents may freely combine GUI actions, scripts, APIs, or hybrid workflows, and are judged solely on the final deliverable files.
  2. **Task-Level Dual Economic Grounding**: Every task binds empirical **Human Labor Time ($H_t$)** and a **Task Price Proxy ($P_t$)**, enabling direct comparison between model inference cost and human outsourcing cost as well as labor- and value-weighted leaderboards.
  3. **Pure Long-Horizon High-Difficulty Filtering**: Explicitly filters out short trivial tasks; the final 100 tasks average **2.32 hours** of human labor (median 2.03 h, range 0.08–8.35 h) and a mean market price of **\$6.86** (median \$5.11, range \$0.88–\$29.20; originally logged in CNY and converted at 1 CNY = 0.14609 USD).
- **Three-Axis Aggregate Metrics (Appendix F)**: Alongside unweighted total score $\mathrm{Score} = \sum_t \mathrm{Score}(t)$, the benchmark reports **time-weighted score** $\mathrm{Score}_{\mathrm{time}} = \sum_t H_t \cdot \mathrm{Score}(t)$ (equivalent human hours covered via partial completion) and **price-weighted score** $\mathrm{Score}_{\mathrm{price}} = \sum_t P_t \cdot \mathrm{Score}(t)$ (equivalent market economic value captured).

### Key Experimental Findings & Limitations

- **Main Leaderboard & Economic-Value Rank Inversion (Table 3, 100 tasks, Ubuntu 24.04.1 Docker + LibreOffice 24.2, 14,400 s per-task timeout)**:
  - **Human Baseline (highest score among $\ge 2$ annotators per task)**: Score **27.79**, Time-Weighted **54.45**, Price-Weighted **144.61**, cost \$6.8560, duration 2.324 h; 21% of tasks score >50 and only 29% score 0 (even junior humans fall far short of 100 under the strict penalty rubric).
  - **GLM-5.2**: Highest unweighted average at **17.91** (14% >50), yet only 30.13 Time-Weighted and 93.51 Price-Weighted, at \$1.4823 and 0.521 h per task.
  - **Qwen3.7-Plus**: Second in unweighted score (17.51), but **ranks first among all LLMs in both Time-Weighted (34.73) and Price-Weighted (106.50) scores**, with the lowest inference cost (**\$0.2152/task**, under 1/30 of human cost) and lowest zero-score rate (38%).
  - **Kimi K2.6** (17.00 / Time-W 31.29 / Price-W 95.96 / \$0.7719), **DeepSeek-V4-Pro** (14.48 / fastest at 0.184 h / 50% zero-score), **MiniMax M3** (13.82 / slowest at 2.275 h / 51% zero-score).
  - **Core Insight**: Leading unweighted average does not equate to leading economic value capture. While current LLMs run several to ten times faster and several to dozens of times cheaper than humans, a ~10-point quality gap persists, and scores drop steeply as human labor time increases (especially beyond 3 hours).
- **Coding Actions vs. GUI Actions Experiment (Section 5.4, three K2.6-based CoAct-1 variants)**:
  - On the **OSWorld office subset**: CoAct-Hybrid (**77.58**) > CoAct-CUA-Only (68.90) > CoAct-Coding-Only (55.62).
  - On **OmegaUse-OfficeVal**, the ranking sharply reverses: CoAct-Coding-Only (**14.41**) > CoAct-Hybrid (13.77) $\gg$ CoAct-CUA-Only (**0.78**). On 2.32-hour tasks with strict deliverable inspection, pure GUI control collapses under grounding ambiguity and compounding horizon errors, whereas programmatic file manipulation is far more robust.
- **Granular Capability Gaps (Appendix G)**: Models perform relatively well on Excel spreadsheets, data extraction (`Extract`), and annotation (`Annotate`), while losing heavily on financial data, mixed multi-file deliverables, visual layout beautification (`Beautify`), and open-ended directives.
- **Limitations & Boundaries**:
  1. The unified internal scaffold in the main evaluation exposes only code, shell, and file tools without a closed-loop GUI visual channel, and evaluation focuses solely on offline deliverables rather than live collaboration state.
  2. 6 tasks (originally 9) depend on Windows + Microsoft Office COM and are skipped automatically in Linux CI environments, introducing extra cross-platform reproduction overhead.
  3. The paper does not report quantitative human–code agreement metrics (such as MAE or Krippendorff's $\alpha$) after discrepancy resolution converges; moreover, the human baseline reflects "best submission from junior staff/interns" (scoring only 27.79), indirectly hinting that the dense penalty rubric may be stricter than intuitive human acceptability.

## 2. Evaluation & Verification Mechanisms

- **Pure-Code Deterministic Grading Philosophy**: Explicitly rejects manual review (expensive, subjective, hard to reproduce) and LLM-as-a-Judge (frontier model churn introduces judge drift and breaks cross-version comparability), opting entirely for executable Python graders following a unified contract (`evaluate(directory: str) -> dict` across `officeval_001` through `officeval_100`).
- **Two-Stage Gating + Symmetric Positive/Negative Penalty Formula (Section 4.3 & Appendix D.1)**:
  - Across the 100 tasks, the suite contains **219 usability criteria** (mean 2.19/task) and **2,009 task-completion criteria** (mean 20.09/task).
  - **Stage 1 — Usability Gate (Usability Rubric)**: Verifies valid modern formats (accepting `.docx`, `.xlsx`, `.xlsm`, `.pptx`, `.pdf` only; rejecting legacy `.doc`, `.xls`, `.ppt`), clean file opening, intact layout without severe corruption, and preserved editability. Failing any criterion triggers an immediate zero-score fuse: $U_t = \prod_{u \in \mathcal{U}_t} I_u \in \{0, 1\}$.
  - **Stage 2 — User-Rework-Centered Completion Scoring**: Positive requirements receive discrete weights **$+1 / +3 / +5$** by human effort. **Negative penalty items** assign symmetric weights **$-1 / -3 / -5$** for destructive side effects that raise user rework costs (such as breaking existing formatting, altering protected content, or rasterizing editable objects). Because negative failure modes cannot be enumerated exhaustively, raw sums are clamped at 0 to prevent negative scores and normalized by maximum positive weight:
    $$\mathrm{Score}(t) = U_t \cdot \frac{\max\left(0, \sum_{c \in \mathcal{C}_t} w_c I_c\right)}{\sum_{c \in \mathcal{C}_t: w_c > 0} w_c}$$
- **Four-Step Iterative Grader Calibration Loop (Appendix D.2–D.3)**:
  1. LLM drafts initial rubric → domain experts revise heavily (pruning subjective/unmeasurable criteria and balancing weights).
  2. Coding agent compiles initial verifier code → rubric and code undergo LLM Reflection → experts audit every check, rewriting vague subjective clauses into concrete observable properties and regenerating code.
  3. **Human–Code Discrepancy Resolution**: Experts manually score real agent deliverables item by item and diff against code grader outputs, routing every discrepancy to one of four root causes for targeted repair—(1) code implementation bug (fix code), (2) rubric ambiguity (clarify rubric), (3) human rater drift (recalibrate manual standard), or (4) multiple valid equivalent solutions (expand code logic to accept valid alternatives)—iterating until strong human–code alignment is reached.
- **Security & Cross-Platform Harness Engineering (GitHub Repository, updated 2026-12-02)**:
  - Submitted ZIP archives pass mandatory pre-extraction security checks (path traversal, encrypted archives, file size limits, file count caps, and compression-ratio ZIP-bomb guards).
  - Each grader executes inside an isolated subprocess with enforced timeouts and concurrency caps, emitting atomic JSON/CSV reports.
  - The latest repository runs **94 tasks purely via cross-platform static parsing**, leaving only **6 tasks** (`001, 021, 023, 024, 025, 039`) requiring serialized Windows Microsoft Office COM automation (`007` includes a COM path but is forced into static mode via `COM_FORCED_NORMAL_VERIFIER_IDS`; Linux/macOS skips these 6 tasks in `auto` mode; note that earlier project website copy still lists 91/9, whereas the repository code is authoritative).

## 3. Takeaways for Benchmark Evaluation (Judge)

- **"Hard Usability Fuse × Symmetric Rework-Cost Scoring" Paradigm**: Isolating "opens cleanly / remains editable / uncorrupted" into a multiplicative gate $U_t$ while pairing $-1/-3/-5$ penalties against layout destruction or unintended edits (clamped at 0) directly fixes traditional additive rubrics' blindness to destructive side effects.
- **Four-Way Human–Code Discrepancy Resolution SOP**: Systematically classifying human–grader mismatches into code bugs, rubric ambiguity, rater drift, and unmodeled equivalent solutions offers a textbook workflow for compiling rich open-ended rubrics into stable, high-alignment deterministic code verifiers.
- **Labor- and Price-Weighted Leaderboards**: The observed rank inversion ("unweighted #1 ≠ economic-value #1", GLM-5.2 vs. Qwen3.7-Plus) demonstrates that Judge KB rankings should incorporate labor-hour or business-value weighting so easy short tasks cannot inflate unweighted averages and mask failures on high-value long-horizon deliverables.
- **Submission Security Hardening Checklist**: Pre-extraction ZIP validation (traversal, encryption, compression ratio), subprocess isolation, and explicit disclosure of cross-platform COM fallbacks establish an industrial baseline for third-party submission evaluation.

### Broader Implications for Closed Loops & Calibration

- **Action-Space Routing Sets the Performance Ceiling**: The dramatic reversal between OSWorld (Hybrid 77.58) and OmegaUse-OfficeVal (Coding-Only 14.41 vs. CUA-Only 0.78) for the exact same model demonstrates that Auto-Research systems evolving agent harnesses must dynamically route between programmatic execution and GUI vision control based on evaluation target (intermediate UI state vs. complex file artifacts) rather than applying a one-size-fits-all scaffold.
- **ROI-Oriented Pareto Optimization**: Tracking the three-dimensional frontier of "cost/task × wall-clock time/task × value-weighted score" prevents Auto-Research loops from evolving brute-force token-burning or ultra-slow policies (such as MiniMax M3 spending 2.28 h for only 13.82 points) in pursuit of marginal accuracy bumps.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- Project homepage & leaderboard: [omegause-officeval.github.io](https://omegause-officeval.github.io/)
- Dataset: [Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- Code repository: [baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal)
- Original survey collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
