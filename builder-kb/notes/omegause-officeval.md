---
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
tags:
- Task Design
- Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: '100 long-horizon office tasks filtered from 1,715 practitioner proposals via a four-stage expert funnel, averaging 2.32 human labor hours each.'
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

## 2. Task, Environment & Data Construction

- **Four-Stage Expert Filtering Funnel & Privacy-Preserving Reconstruction (Section 4.1)**:
  - Funnel: **1,715** daily practitioner proposals → initial expert screening for realism, clear intent, and concrete deliverables yields **595** → independent review by three senior experts for non-triviality, long horizon, and routine human feasibility ($\ge 2/3$ approval) yields **282** → **100** curated tasks selected for the final suite.
  - **De-Identification & Asset Reconstruction**: Prompts are rewritten to strip private details while retaining authentic colloquial phrasing and constraints. LLMs reconstruct input files from templates, after which annotators manually audit every file for privacy/copyright risks, strip generated repetition, independently recreate audio/video/image assets, and inspect text-image layout to prevent occlusion. Admission requires **unanimous (3/3) senior-expert sign-off**.
- **Realistic Non-Uniform Task Distribution**:
  - 220 input files (Image 77 / DOCX 63 / PPTX 31 / XLSX 25 / PDF 14 / Video & Audio 10), deliberately embedding unstated requirements inside images and media; 115 output deliverables (DOCX 48 / PPTX 40 / XLSX 24 / PDF 3).
  - Domain mix: Education & Exams (25%), Business Operations (20%), Other (18%), Academic Papers (14%), Engineering & Technology (10%), Administration (9%), and Financial Data (4%). Operational intents span seven categories: `Reformat`, `Restructure`, `Annotate`, `Extract`, `Compute`, `Beautify`, and `Other`.
- **High-Fidelity Economic Signal Collection Protocol (Section 4.2 & Appendix C)**:
  - **Quality-Gated Incentive Protocol for Labor Time (Algorithm 1)**: 20 vetted annotators (strictly barred from using LLMs) are randomly assigned with $\ge 2$ workers per task. Submissions failing expert QC must be reworked; **rework duration is added to total time, while the task's incentive score drops to 0**. Zero-rework completions earn speed-based bonuses (top 25% daily rank earns 1.5× daily pay; 25%–50% earns 1.25×). Whenever two annotators' durations differ by more than `1.3×`, a third annotator is assigned, and $H_t$ is defined as the **mean of the two shortest passing times**—simultaneously deterring corner-cutting and sandbagging.
  - **Hybrid Consensus Pricing Protocol**: Roughly 20% of tasks use real practitioner outsourcing quotes directly; the remaining 80% are priced independently by three domain experts (ordered $\min \le \mathrm{mid} \le \max$, with $A = \max - \mathrm{mid}$ and $B = \mathrm{mid} - \min$: if $A/B \ge 2$, drop the max and average low/mid; if $B/A \ge 2$, drop the min and average mid/high; otherwise average all three).

## 3. Takeaways for Benchmark Construction (Builder)

- **Four-Stage Expert Funnel & Compliance Reconstruction Pipeline**: Filtering 1,715 → 595 → 282 → 100 with $\ge 2/3$ admission and 3/3 final approval—paired with preserving natural colloquial prompts while rebuilding and manually auditing multimodal input assets—effectively balances workplace authenticity with safe open-source release.
- **Anti-Shirking, Anti-Padding Human Baseline Incentives**: Combining "rework time counted with zero incentive credit + 3rd-annotator arbitration at >1.3× spread + mean of two shortest passing runs" with "three-expert range-ratio $\ge 2$ outlier trimming" yields low-noise empirical difficulty scales ($H_t$ correlates consistently negatively with model scores).
- **Implicit Multimodal Constraint Design**: Embedding essential task details naturally inside 77 images and 10 audio/video attachments rather than spelling everything out in text faithfully mirrors real-world "short brief + rich attachments" office workflows.

### Broader Implications for Closed Loops & Evolution

- **Action-Space Routing Sets the Performance Ceiling**: The dramatic reversal between OSWorld (Hybrid 77.58) and OmegaUse-OfficeVal (Coding-Only 14.41 vs. CUA-Only 0.78) for the exact same model demonstrates that Auto-Research systems evolving agent harnesses must dynamically route between programmatic execution and GUI vision control based on evaluation target (intermediate UI state vs. complex file artifacts) rather than applying a one-size-fits-all scaffold.
- **ROI-Oriented Pareto Optimization**: Tracking the three-dimensional frontier of "cost/task × wall-clock time/task × value-weighted score" prevents Auto-Research loops from evolving brute-force token-burning or ultra-slow policies (such as MiniMax M3 spending 2.28 h for only 13.82 points) in pursuit of marginal accuracy bumps.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- Project homepage & leaderboard: [omegause-officeval.github.io](https://omegause-officeval.github.io/)
- Dataset: [Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- Code repository: [baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal)
- Original survey collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
