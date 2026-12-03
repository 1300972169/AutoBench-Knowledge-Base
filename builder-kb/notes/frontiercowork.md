---
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
tags:
- Task Design
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: Harbor-containerized benchmark spanning 6 professional domains and 21 task archetypes, vetted by six expert construction gates.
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

## 2. Task, Environment & Data Construction

- **Four-Stage Construction Pipeline**: Solicit recurring workplace pain points and deliverable expectations from domain experts → adapt public real-world source material (statistical/earnings releases, Enron bankruptcy email archive, Apache Kafka mailing lists, EIA 2024 measured natural-gas flow diagrams, ITDP/UN-Habitat CC BY 4.0 guides, open-source 3D animations and CAD parts) into colleague/client briefs and full acceptance contracts → package into Harbor containers → vet every task through six expert gates.
- **21 Task Archetypes Across 6 Domains**:
  - **Office (22)**: O1 Decision analysis (11), O2 Template filing (4), O3 Document repair (4), O4 Report authoring (3);
  - **Communication (26)**: C1 Deal coordination (15), C2 Open-source release coordination (7), C3 Cross-project commitment tracking (4);
  - **Research (16)**: R1 Statistical claim auditing (6), R2 Rule-based metric computation (4), R3 Record linkage & deduplication (3), R4 Pipeline migration & reproduction (3);
  - **Engineering (16)**: E1 Constraint-change design loop (6), E2 Control identification & tuning (5), E3 Engineering system repair (5);
  - **Business (20)**: B1 Financial reconciliation & ERP audit (7), B2 Policy approval decisions (5), B3 Post-review dashboard revision (4), B4 Capacity planning (4);
  - **Media (20)**: M1 Video/motion graphics production (13), M2 Publication layout (3), M3 Design revision (4).
- **Isolated Runtime & Staged Material Injection Architecture**:
  - Standardized Harbor layout (`task.toml`, `instruction.md`, `environment/`, `tests/`, `solution/`, plus `steps/<stage>/` for multi-stage tasks); instructions and materials for stage $k+1$ are mounted into the workspace only upon entering that stage.
  - Domain-specific local services: Communication embeds a turn-delivered archived local Email Workbench; Engineering runs an Operator Service publishing change notices and accepting release sign-offs; Business hosts a cross-stage persistent spreadsheet/ERP service.
  - Outbound internet is blocked everywhere except Communication, routing model calls solely through a whitelisted `environment/model-relay/` gateway; container quotas scale from 1 CPU / 1 GB (Communication) up to 4 CPU / 16 GB (Media video/3D rendering), with images pinned by content digest.

## 3. Takeaways for Benchmark Construction (Builder)

- **Six-Axis Spatiotemporal Challenge Checklist + Counterfactual Necessity Test**: Builders designing tough long-horizon tasks can apply "does removing this property make the task clearly easier?" as a self-check—deliberately combining **inherited WIP + mid-stream changes + cross-system sync + visual-only information (missing from the text layer)** to break single-turn and text-only shortcuts.
- **Staged On-Demand Mounting + Local Service Simulation**: Dynamically injecting mid-stream changes via `steps/<stage>/` alongside local email servers, Operator services, and persistent ERPs faithfully reproduces multi-turn workplace dynamics inside fully offline, reproducible Harbor containers.
- **Cost–Performance Pareto Accounting + Equal-Weighted Multi-Domain Aggregation**: Equal-weighting domains across heterogeneous suites while breaking down uncached input, cache-read, and output pricing establishes a clean template for reporting both discrimination and evaluation economics.

### Broader Implications for Closed Loops & Evolution

- **Regression-Overwrite & State-Sync Guardrails**: Frontier models repeatedly fail long-horizon tasks by leaving structured state out of sync across revisions, skipping rendered visual inspection, overwriting verified baselines during wrap-up checks, or altering raw evidence. Multi-stage task builders and evolving task packs should enforce hash/version write-protection on frozen baselines and mandate post-edit re-verification.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- Code repository: [nf202/FrontierCowork](https://github.com/nf202/FrontierCowork) (includes `tasks.csv` index for all 120 Harbor bundles and per-domain task structure)
- Original collection entries:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/08-long-horizon-benchmark.md`](../../Material-Collection/08-long-horizon-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
