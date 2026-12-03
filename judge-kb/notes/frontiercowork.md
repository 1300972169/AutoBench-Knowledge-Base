---
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
tags:
- Solvability & Grader Self-Checks
- Open-Ended & Deliverable Grading
- Task Authenticity & Anti-Leakage
category: 07-cowork-multi-turn-benchmark
one_liner: 120-task 6-domain workplace benchmark verifying deliverables via in-place Excel recalculation, hash receipts, and blind active-inspection VLM review.
links:
  paper: https://arxiv.org/abs/2611.41685
  code: https://github.com/nf202/FrontierCowork
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

**English** | [中文](./frontiercowork.zh.md)

> **Overview**: Released by Tsinghua University (2026-11), this 120-task professional collaboration benchmark systematically characterizes six Cowork challenges along **temporal** (work continuation, long-horizon execution, dynamic adaptation) and **spatial** (requirement discovery, cross-resource dependency, multimodal grounding) axes—interweaving an average of 3.9 challenges per task. Covering 6 domains and 21 task archetypes (Office, Communication, Research, Engineering, Business Operations, and Media Design), every task is packaged as a Harbor container and vetted through six expert construction gates. Across ten frontier model–harness systems, the top performer (GPT-6.2 Astra + Codex) scores only **58.2 / 100**.

## 1. Overview

- **Core Problem**: Existing agent benchmarks typically start from a blank slate, end after a single turn, state every requirement upfront, confine activity to one application or short-text answer, and rely on uncalibrated LLM or human preference scoring for open deliverables. They fail to capture the defining difficulty of real workplace collaboration: picking up a colleague's half-finished artifacts, maintaining consistency across multiple systems amid mid-stream requirement changes, and delivering professional outputs that remain editable downstream.
- **Six-Dimensional Spatiotemporal Cowork Challenge Framework (with Counterfactual Tagging Criteria)**: A challenge label is assigned only when removing it makes the task manifestly easier:
  - **Temporal Axis**:
    1. **Work continuation (55% / 66 tasks)**: Extending or repairing inherited work-in-progress without breaking preserved elements (counterfactual: starting from scratch).
    2. **Long-horizon execution (95% / 114 tasks)**: Preserving usable intermediate state across stages—e.g., a 14-stage business task withdraws a temporary data source at stage 3, forcing later stages to depend entirely on earlier retained evidence (counterfactual: re-fetching raw inputs anytime).
    3. **Dynamic adaptation (46% / 55 tasks)**: Revising already-submitted work in response to mid-stream policy updates, corrections, or environment shifts arriving after a baseline handoff (counterfactual: giving all requirements upfront).
  - **Spatial Axis**:
    4. **Requirement discovery (58% / 69 tasks)**: Inferring active rules and scope from vague briefs and scattered materials that may conflict, expire, or exceed authority (counterfactual: a single fully specified prompt).
    5. **Cross-resource dependency (97% / 116 tasks)**: Maintaining synchronization across distinct files, apps, and deliverables—multi-sheet links inside a single workbook do not count (counterfactual: merging into one file).
    6. **Multimodal grounding (38% / 45 tasks)**: Interpreting visual evidence (diagram arrow geometry, annotated screenshots, video frames) and re-rendering visual deliverables for self-inspection (counterfactual: substituting plain text for images).
- **Formal Task Model**: $\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$, where an agent operates within time budget $B$ (20–180 minutes for single-stage tasks; per-stage budgets for multi-stage business tasks) to produce terminal state $s_T$ and execution history $h_T$, scored $r = V(s_T, h_T) \in [0,1]$ by a hidden verifier inside an isolated container. Overall scores take the **equal-weighted mean across all 6 domains** so uneven task counts cannot skew the leaderboard.

### Key Experimental Findings & Limitations

- **Ten Frontier Systems Leaderboard (Table 2; 1 run per task, maximum reasoning effort per system)**:
  - **GPT-6.2 Astra (Codex)** leads at **58.2** (Office 59.1 / Comm 44.4 / Research 73.3 / Eng 62.5 / Business 57.0 / Media 53.0), yet still scores below 60 in 4 of 6 domains; no system exceeds 74 in any domain.
  - Subsequent rankings: **Claude Opus 5.5** (49.5), **Claude Fable 5.1** (44.9), **Claude Sonnet 5.5** (41.8), **DeepSeek V4.1 Flash** (39.7), Tencent Hy4 (30.5), Kimi K3.1 Pro (30.2), GLM-5.3 Flash (27.6), Doubao Seed Evolving (25.4), and Qwen3.8 Max (18.1).
  - **Domain spread & rank reshuffling**: Communication records the lowest overall mean (24.5, with long-transaction single-thread email coordination hardest at 21.3), whereas Research achieves the highest mean (51.7) and widest spread (53.5 points; Office spread 50.0 points). System rankings shuffle sharply across domains (e.g., Opus places 2nd in four domains yet drops to 4th in Media behind Fable's 45.3 and DeepSeek's 39.3).
- **Token & Cost Pareto Frontier (Section 3.5 & Table 7)**:
  - Token consumption does not scale monotonically with score: Astra, Opus, Sonnet, and Qwen average 4.4–4.8M tokens/task, whereas DeepSeek, GLM, and Kimi consume 14.6–18.5M tokens/task.
  - The inference cost Pareto frontier runs **DeepSeek V4.1 Flash** (39.7 / **\$0.34/task**) → **Sonnet 5.5** (41.8 / \$2.13) → **Opus 5.5** (49.5 / \$3.78) → **Astra** (58.2 / **\$8.58/task**, ~\$1,029 for all 120 tasks). Fable spends virtually the same as Astra (\$8.60) while trailing by 13.3 points.
- **Four Deep-Dive Case Studies of Long-Horizon Failure Modes**:
  1. **Structured status lags behind prose notes (`cd036`)**: When a Turn-9 email reopened a closed issue, Opus and Sonnet documented the new concern in free-text remarks while leaving the structured status column frozen at its Turn-5 value (leaving 5/9 stale entries across 37 revisions), breaking downstream field-based filtering.
  2. **Blind trust in script extraction without inspecting rendered output (`streets_team_reading_edition`)**: 8/10 systems scored 0 on factual fidelity—Opus scrambled a three-column layout by sorting lines on y-coordinate, Sonnet cropped out diagram scale bars, and Kimi mismatched figure captions while its self-check reported `"0 missing"`.
  3. **"Full re-run sanity check" destroys frozen baselines (`engineering 33`)**: After modifying code at a checkpoint, GLM ran a wrap-up check to confirm both old and new versions worked—inadvertently overwriting 15/28 draft files locked by hash receipts and crashing its score from 100 to 0.
  4. **Over-rationalizing away visual evidence (`CB4-MM-012`)**: Branch flow direction in an EIA natural-gas diagram existed solely in visual geometry (absent from the text layer). DeepSeek initially read the negative outflow accurately but talked itself into deleting the entry ("a zero residual would make the ticket meaningless"), while Qwen planned a minus sign yet coded a plus sign—both scoring 0.
- **Limitations & Boundaries**:
  1. Evaluates end-to-end "(model + harness)" pairs (Astra on Codex; the other 9 on Claude Code) without disentangling independent model vs. harness contributions.
  2. Runs a single rollout per task, leaving multi-sample variance unestimated.
  3. The Media domain lacks deterministic ground truth and relies on a single closed VLM judge (GPT-6.1 Sol) without reporting judge–human agreement rates in the public paper; some prebuilt container images ship with placeholder registries, requiring local image builds and a Model Relay for reproduction.

## 2. Evaluation & Verification Mechanisms

- **Deliverable-Specific Verification Across Domains (5 Programmatic Domains + 1 Independent VLM Domain)**:
  - **Office (22 tasks, programmatic Pass/Fail)**: Opens deliverables inside native applications (such as LibreOffice), **mutates input cells in place and forces formula recalculation** to verify live formula logic, alongside checking numerical values, structure, layout, and protected regions; requires all checks to pass for score 1.
  - **Engineering (16 tasks, programmatic Pass/Fail)**: Replays deliverables through native toolchains (layout flows, EnergyPlus simulators, CAD kernels, build systems); enforces checkpoint hash receipts against tampering—modifying the workspace after final replay or corrupting frozen drafts zeroes the task.
  - **Research (16 tasks, 1–2 stages, programmatic)**: Mostly strict Pass/Fail, with a subset scored by fraction of passed checks (excluding items undecidable from delivered evidence from the denominator); multi-stage tasks score only the final stage because the final release must incorporate prior revisions.
  - **Communication (26 tasks, 5–9 turns, continuous row-level matching)**: Each turn must save a structured table snapshot and a handoff brief of at least 200 characters (missing either scores 0). Primary keys are normalized (case, whitespace, aliases) to match reference rows: exact full-field match earns full credit, key-fields-only match earns half credit, missing/duplicate rows earn 0. Typed comparisons handle enum synonyms, UTC timestamps, and commit prefixes. **"Blank-beats-hallucination" rule**: unknown values are recorded as empty and only empty matches empty, rewarding honest abstention over guessing; extra unmatched rows inflate the denominator ($\text{credit} / (N_{\text{ref}} + N_{\text{unmatched}})$), averaged across turns.
  - **Business (20 tasks, 3–16 stages, per-stage Pass/Fail mean)**: Independently verifies analytical workbooks, handoffs, and ERP records at each stage; failing an earlier stage does not abort execution, allowing recovery and credit in subsequent stages.
  - **Media (20 tasks, no deterministic ground truth, independent model rubric grading)**: Reserved strictly for artistic/design quality that cannot be judged programmatically. Each task defines a bespoke 5-dimension rubric (0–3 per dimension, normalized out of 15, **mandatorily reserving 1 dimension for "faithfulness to brief and source facts"** alongside visual polish, native-project editability, etc.). An independent judge model—GPT-6.1 Sol (high effort, fresh context per task, blinded to system identity)—directly inspects exported outputs, **renders its own evidence frames**, and **opens, edits, saves, and reopens a copy of the native project file** to verify editability; missing, corrupted, or unopenable files immediately score 0.
- **Six Expert Release Gates (Construction Gates)**, all mandatory before release:
  1. **Authenticity Gate**: Logs full provenance for every real source asset and explicitly flags any synthetically injected change or approval events as `constructed`.
  2. **Challenge Presence Gate**: Every assigned challenge tag must pass its counterfactual-variant test.
  3. **Completeness Gate**: Every hidden verification check and permitted equivalent must be derivable from the brief, contract, or stage-visible materials—strictly banning undisclosed hidden obligations.
  4. **Solvability Gate**: The reference solution must succeed within budget using strictly the inputs and tools visible to the agent.
  5. **Verifier Validity Gate**: Four-way validation suite—the reference solution earns full marks, an untouched empty workspace earns 0, **permitted equivalents must pass**, and **deliberately broken negative variants must fail**, with multi-stage verifiers validated stage by stage.
  6. **Reproducibility Gate**: Content-digest-pinned images, byte-identical initial state across runs, and physical isolation of hidden materials (`tests/`, `solution/`, `private/`) from the agent container.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Six Release Gates (Especially the Completeness Gate & Four-Way Verifier Test)**: Goes well beyond "reference passes + empty fails" by requiring proof that **permitted equivalents are not falsely rejected (anti-false-negative)** and **deliberately corrupted variants are caught (anti-false-positive)**, while anchoring every hidden check to visible task material to eliminate author "unspoken rules."
- **In-Place Input Mutation Recalculation & Post-Edit Hash Integrity**: Office verification closes hard-coded-answer loopholes by mutating inputs in place and recalculating inside native apps; Engineering locks prior-stage outputs with hash receipts and forbids post-replay workspace tampering.
- **"Blank-Beats-Hallucination" Structured Matching & Spurious-Row Penalty**: Adding extra unmatched rows to the denominator while matching empty values strictly against empty values naturally suppresses recall-gaming via exhaustive guessing or fabricated fields in extraction/coordination tasks.
- **Minimal-Scope VLM Judging + Active Evidence Inspection**: Confine VLM judging exclusively to truly non-programmatic design qualities, equip the blinded judge to render its own verification frames and execute live "open → edit → save → reopen" editability tests, and mandate factual faithfulness as a fixed rubric dimension.

### Broader Implications for Closed Loops & Calibration

- **Audit Cross-Stage Anti-Tampering and Baseline Preservation**: Because frontier agents frequently leave structured fields stale across revisions, skip rendered visual checks, overwrite verified baselines, or alter source evidence, multi-stage evaluators should lock prior-stage artifacts with hash receipts and verify terminal fidelity to raw inputs.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- Code repository: [nf202/FrontierCowork](https://github.com/nf202/FrontierCowork) (includes `tasks.csv` index for all 120 Harbor bundles and per-domain task structure)
- Original collection entries:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/08-long-horizon-benchmark.md`](../../Material-Collection/08-long-horizon-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
