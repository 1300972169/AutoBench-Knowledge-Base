---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- Automated Synthesis Loops
- Task Design
- Difficulty & Anti-Saturation
category: 19-auto-benchmark
one_liner: A planner–executor synthesis framework that reforges saturated legacy datasets into hard, anti-saturation multimodal benchmarks.
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

**English** | [中文](./benchharness.zh.md)

> **Overview**: BenchHarness (`arXiv:2606.06462`; originally released as *Benchmark Agent* in v1 and renamed *BenchHarness* in the November 2026 v2 release with a feedback-refinement loop) addresses how to turn natural-language evaluation requirements and target quotas into anti-saturation multimodal benchmarks by systematically repurposing existing annotated datasets. Using a brain–cerebellum hierarchical multi-agent architecture—**Benchmark Planner** (requirement decomposition, data-source grounding, and quota allocation), **Benchmark Executor** (per-item proposal, detailed design, parameterized deterministic tool synthesis, quality review, and auto-replenishment), and **Guidance Agent** (contrastive refinement from verified error vs. correct pairs)—the system constructs **16 cross-modal benchmarks totaling 3,200 items** atop `General-Bench` at **0.2–0.3 min/item** (~**20×** faster than human authoring at 5–6 min/item). Reforging legacy samples originally saturated at **80.0%–100.0%** accuracy lowers model scores by **5.8–72.7 pp**, expands inter-model separation by **+2.9 to +27.3 pp**, and achieves a **76.7%** final-review pass rate (versus **18.8%** for a single tool-calling agent).

## 1. Overview

- **Core Problem**: Multimodal benchmarking faces a dual bottleneck—collecting fresh human annotations from scratch is slow and costly (5–6 min/item), yet large volumes of existing public annotated datasets are already saturated for frontier models (80%–100% accuracy). Reliably compiling natural-language evaluation intents into custom, difficulty-controlled, high-yield benchmarks that recycle legacy datasets is a central challenge in automated benchmark construction.
- **Three-Stage Hierarchical Architecture & Empirical Scope**:
  - **Benchmark Planner (Brain)**: A three-agent loop (`Design`, `Grounding`, `Allocation`) with mandatory upstream fallback that compiles broad requirements into verified data-source blueprints and item quotas.
  - **Benchmark Executor (Cerebellum)**: Governed by code-level generation contracts and rule ledgers, executing **Proposal → Design → Deterministic Tool Synthesis → Initial Review / Single-Shot Repair / Final Review + Auto-Replenishment** on each source sample.
  - **Refinement with Feedback (v2 Loop)**: Evaluates initial benchmark drafts with feedback models, contrasts verified genuine errors against structurally similar correct controls, derives subtask-level construction guidelines, and re-synthesizes items from the raw pool.
  - **Main Experimental Scale (v2)**: Defaults to a `GPT-6.1-Sol` backbone over the `General-Bench` pool to build **16 benchmarks × 200 items = 3,200 items**, spanning 7 Image–Text, 5 Audio–Text, and 4 Image–Audio–Text suites (e.g., Visual Answerability, Textual Misdirection, Diagnostic Evidence, Target-Speaker Tracking, Lyric Interference, and Scene Misdirection).

### Key Empirical Findings & Limitations

- **Breaking Saturation & Expanding Discrimination on Reforged Legacy Data (v2 Tables 2–3, Figs. 5–6)**:
  - **Paired Score Drops & Wider Margins**: Across 6 tasks with native accuracies, the same models scored **80.0%–100.0%** on original source samples; after BenchHarness transformation, scores drop by **5.8–72.7 pp** while absolute pairwise model gaps widen by **+2.9 to +27.3 pp**.
  - **High Difficulty & Strict Monotonic Scaling**: Across the 7 Image–Text benchmarks, 8 of 9 open-source models average below 65%, `Qwen3-VL-8B→32B` and `Qwen3.5-9B→27B` scale strictly monotonically across all 7 suites, and `GPT-6.1-Sol` vs. `GPT-5.6-Sol` and `Gemini-3.8-Flash` vs. `3.6-Flash` separate cleanly. Across the 9 audio-bearing benchmarks, all 5 Omni models average below 65% (highest `Qwen3.8-Omni-Flash` at 62.9%), and all 4 Qwen Omni models preserve identical rankings across all 9 suites.
  - **Quality & Throughput**: Human verification across all 16 benchmarks yields **99.1%** evidence correspondence, **99.6%** task alignment, and **98.2%** item correctness, at **0.2–0.3 min/item** (~20× faster than 5–6 min/item manual creation).
- **Pipeline Component Ablation (v2 Tables 4–5, `GPT-6.1-Sol` Backbone, Mean Over 3 Representative Cross-Modal Benchmarks)**:

| Ablation Setting | Task Align. | Answer Valid. | Final Review Pass Rate (%) | Core Pipeline Attribution |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** | **98.9** | **76.7%** | Planning, grounding, structured execution, and refinement yield high alignment and yield |
| w/o Refinement (0 feedback rounds) | 99.6 | 99.5 | 67.7% | Error-contrastive refinement both raises difficulty and boosts final-review yield by +9.0 pp |
| w/o Grounding (raw retrieval only) | 93.8 | 94.6 | 53.2% | Skipping raw-sample assessment and blueprints drops final-review yield by 23.5 pp |
| w/o Design (no decomposition) | 83.9 | 93.6 | 41.0% | Unsplit complex intents fail orthogonality (Scene Misdirection alignment falls to 68.8) |
| **w/o Executor (single tool agent)** | **90.1** | **95.4** | **18.8%** | **Largest yield bottleneck**: removing the 4-stage controlled executor cuts yield below 1/4 |

- **Cross-Backbone Generality**: Across 4 open- and closed-source backbones, BenchHarness lifts mean Task Alignment from **78.2 to 92.1 (+13.9)** and Answer Validity from **91.2 to 95.8 (+4.6)** relative to Direct Generation, with every backbone averaging $\ge 85.4$—showing output quality is driven primarily by harness orchestration rather than a single strongest model.
- **Limitations & Boundaries**:
  1. **Source-Pool & Tool-Library Coverage**: Because the pipeline transforms existing annotated datasets, capability is bounded when a target domain lacks quality dataset cards or requires transformations outside the preset multimodal toolkit (Appendix E).
  2. **Static QA / Multiple-Choice Scope**: Does not yet extend to persistent containerized sandboxes or multi-step stateful environments such as [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) or [EnvAudit](./envaudit.md).
  3. **Single Feedback Model Overfitting Risk**: Refinement relies solely on `Qwen3.8-27B` and `Qwen3.8-Omni-Flash`; running additional rounds would require external held-out models to prevent targeted overfitting.

## 2. Task, Environment & Data Construction

- **Benchmark Planner: Three-Agent Planning Loop with Mandatory Fallback**
  Compiles a natural-language requirement $R$ and total item budget into an executable plan $\mathcal{B} = \{(s_i, \mathcal{G}_i)\}_{i=1}^N$, where each subtask allocation group $\mathcal{G}_i$ consists of source-dataset, blueprint, and quota tuples $(d_{i,j}, b_{i,j}, q_{i,j})$:
  1. **Design Agent (Orthogonal Subtask Decomposition)**: `Proposer` expands candidate subtasks, followed by `Revise` / `Discard` pruning of redundant or ambiguous entries to produce a clean, testable subtask set $\mathcal{S} = \{s_i\}$.
  2. **Grounding Agent (Dual-Channel Retrieval + Sample Inspection + Blueprinting)**: `Preference` specifies ideal modalities, annotation schemas, and domains; `Search` queries local Dataset Cards via **BM25 + TF-IDF cosine similarity**; `Assess` **draws representative raw samples** to test feasibility doubts empirically; and `Plan` drafts dataset-level blueprints $b_{i,j}$ aligned to Executor tool specs (v1 also included 3D Score-and-Filter pruning on alignment, robustness, and signal preservation). A hard fallback rule requires every $s_i \in \mathcal{S}$ to ground to at least one approved $(d_{i,j}, b_{i,j})$, otherwise returning to the Design Agent to revise specs.
  3. **Allocation Agent (Global Quota Solver)**: Iterates `Allocation → Diagnose → Adjustment` to resolve capacity bottlenecks and quota conflicts, falling back upstream to redesign or re-ground whenever source pools fall short.
- **Benchmark Executor: Four-Stage Controlled Synthesis + Parameterized Non-LLM Toolkit**
  Processes every allocated sample strictly under blueprint $b_{i,j}$ and code-level contracts (`generation_contracts.py`, `rule_ledger.py`, `argument_repair.py`), caching intermediate artifacts to disk per substage for resumability:
  1. **Proposal (Multi-Option Exploration + Targeted Evidence Retrieval)**: Generates 2–3 transformation angles per source item and triggers targeted web search when external factual grounding is needed (e.g., historical herding roles of dog breeds or art-movement provenance).
  2. **Design (Item-Level Specification)**: Explicitly defines input media, prompt wording, answer rationale, target-skill dependency path, and separation logic between the gold answer and strong multiple-choice distractors.
  3. **Generation (Deterministic Non-LLM Multimodal Transformations)**: Calls a shared parameterized toolkit to synthesize authentic media assets and retain supporting files:
     - *Audio tools*: TTS with controllable voice, speed, and volume; multi-track speech stitching and overlapping speech segment mixing; low/medium/high ambient noise injection; background music mixing with English vocals (JamendoLyrics); and STT.
     - *Vision & programmatic tools*: 1–5 level image degradation (spatial blur, photometric distortion, compression artifacts, occlusion, noise) alongside deterministic file transcoding, metadata editing, and structured field patching.
  4. **Quality Review & Automatic Replenishment**: Runs `Initial Review → single-shot targeted Repair → independent Final Review` before admission; whenever accepted items fall short of quota $q_{i,j}$, the Executor automatically draws fresh unused source samples until the target quota is met.
- **Refinement with Feedback: Error-vs.-Control Contrastive Re-Synthesis (Added in v2)**
  Evaluates the initial benchmark $\mathcal{E}^{(0)}$ with a feedback model (`Qwen3.8-27B` for image–text; `Qwen3.8-Omni-Flash` for audio-bearing tasks) and runs 0–2 rounds of the **Guidance Agent**: selects correct controls, verifies that each failed item's gold answer and evidence are error-free, **pairs verified genuine errors with structurally similar correct items** to isolate failure-inducing interaction cues, writes subtask-level guidance $g_i^{(t)}$ (outputting `insufficient_evidence` and empty guidance when evidence is thin), and sends $g_i^{(t)}$ back to the Executor to re-synthesize $\mathcal{E}^{(t)}$ from the raw pool through full quality review.

## 3. Takeaways for Benchmark Construction (Builder)

- **Decompose First, Inspect Raw Samples Before Blueprinting, and Fall Back Immediately When Data Fails**: Broad benchmark requests should flow through `Design decomposition → Dataset Card retrieval → real-sample Assess inspection → Blueprint drafting` with hard fallback links; skipping sample inspection and blueprinting (`w/o Grounding`) slashes final-review yield by 23.5 pp.
- **Structured Executor State Machines Are the Lifeline of Synthesis Yield**: Forcing per-item construction through `2–3 Proposal options + web grounding → explicit distractor Design → parameterized tool synthesis → Initial Review / single-shot Repair / Final Review + auto-replenishment` raises final-review pass rates from **18.8%** (single agent) to **76.7%**, while substage disk caching and explicit rule ledgers (`generation_contracts.py`, `rule_ledger.py`) keep large-scale runs resumable and debuggable.
- **Reforge Saturated Legacy Datasets with Deterministic Multimodal Transformations**: Rather than collecting raw data from scratch, deterministic tools—overlapping speaker mixing, vocal music interference, 1–5 level image degradation, and cross-modal misdirection—can transform 80%–100% saturated datasets into challenging benchmarks that drop scores by 5.8–72.7 pp, widen discrimination, and preserve monotonic scaling.
- **Drive Iterative Refinement with Verified Error-vs.-Control Contrasts Rather Than Blind Difficulty Escalation**: Audit failed items for gold-answer correctness before extracting synthesis guidance, contrast matched error and control pairs to derive reproducible mechanisms, and allow abstention (`insufficient_evidence`) rather than inventing noisy rules.

## 4. Primary Sources & Provenance

- Provenance in Material Collection: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 7)
- Paper (v1: 2026-06-04; major v2 update: 2026-11-25): https://arxiv.org/abs/2606.06462
- Official Repository: https://github.com/Shiyun-x/Benchmark-Agent
- Project Homepage: https://benchmarkagent.github.io/
- Access Scope: Primary sources verified directly (full reading of `arXiv:2606.06462v2` and `v1` HTML, plus verification of the GitHub `Shiyun-x/Benchmark-Agent` repository README and core module layout).
