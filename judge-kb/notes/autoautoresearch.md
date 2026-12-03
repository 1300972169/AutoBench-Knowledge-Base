---
title: '(auto)²-research: SoTA on Karpathy''s NanoChat Benchmark'
short_name: AutoAutoResearch (rekursiv.ai)
year: 2026
authors: rekursiv.ai (Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon)
tags:
- Statistical Robustness & Anti-Drift
- Deterministic Verification
category: 20-auto-research
one_liner: Multi-agent research system preserving negative results in an epistemic graph while exposing inherited-recipe confounding.
links:
  code: https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat
  blog: https://rekursiv.ai/blog/autoautoresearch/
---

# (auto)²-research: SoTA on Karpathy's NanoChat Benchmark

**English** | [中文](./autoautoresearch.zh.md)

> **Overview**: An engineering case study in multi-agent autonomous research orchestration (meta-harness) and experimental memory graphs. Its open-source four-part stack (`Trackinizer`, `Priml`, `Configgle`, `sagent`) surfaces critical verification lessons: three-tier deterministic parity checks, strict train/validation shard anti-leakage enforcement, separating isolated microbenchmark speedups from end-to-end gains, decoupling evidence preparation from independent qualification, and stripping out inherited-baseline confounding.

## 1. Overview

### 1.1 Core Insight: Organizing "Intern Savants"

The authors characterize current AI agents as "intern savants"—possessing deep textbook knowledge while struggling to judge what actually matters. Linear single-agent trial-and-error quickly degrades into duplicated effort, forgotten failures, broken handoffs, and inefficient meta-workflows. To counter this, **(auto)²-research (auto-autoresearch)** introduces a wave-based meta-harness operating in 2-hour waves: each wave produces not only improved training recipes, but also **revised research workflows, role divisions, and prompt specifications** for the next wave.

### 1.2 Open-Source Four-Layer Infrastructure Stack

1. **`Trackinizer` (Epistemic Knowledge-Graph Database)**: A centralized research graph built on Postgres/PGlite + FastAPI with just three core tables (`inquiries`, `edges`, `change_log`). Strongly typed nodes cover **`Issue`, `Artifact`, `Experiment`, `Belief`, and `Code change`**, linking hypotheses, implementations, raw job receipts, supporting/refuting evidence, and follow-up inquiries into a traceable graph (accumulating **15,099 nodes** over a 3-day campaign).
2. **`Priml` (Composable ML A/B Testing Backbone)**: Modularly encapsulates models, optimizers, losses, metrics, data pipelines, and training loops so every experiment evolves atop a shared codebase instead of agents rewriting divergent training scripts and breaking reproducibility.
3. **`Configgle` (Type-Safe Hierarchical Configuration Inheritance)**: Expresses experiment recipes as pure Python dataclass factories (`Fig`). Child experiments invoke parent factories directly (e.g., `cfg = exp000()`) and override targeted components or hyperparameters, enabling **runnable handoffs** rather than prose-only summaries.
4. **`sagent` (Self-Mutating Multi-Model Coding Agent)**: Supports asynchronous background tasks, mid-session hot-switching of models and self-editing sessions, and bidirectional recursive subagent spawning.

### 1.3 Research Team Roles & Wave Handoff Protocol

Selected waves explicitly split labor across specialized roles (benchmarked alongside solo-agent configurations):

- **Lead Scientist**: Consults graph history to choose the next experiment and writes a structured **Research Intent** specifying parent recipe, proposed edit, expected effect, controls, and fallback plan on failure.
- **Integrator**: Maintains the shared code package and manages GPU job submission.
- **Evidence Worker**: Audits implementations (causal lookups, zero-initialization, optimizer parameter ownership, etc.) and assembles source versions, configs, job receipts, raw log references, per-seed scores, and runtimes into reviewable evidence panels.
- **Coordinator**: **Independently verifies** matched 3-seed results to grant "Qualified" status, strictly separating "preliminary" from "qualified" findings and **never backdating acceptance timestamps**. Qualified recipes, failure histories, and configs are then packaged as the common starting point for the next wave of 6 parallel campaigns (always randomly reinitializing weights from scratch rather than transferring trained checkpoints).

### Key Experimental Findings

#### Karpathy NanoChat Benchmark Comparison (Single B200 GPU, 300 s Billable Training, 10-Seed Mean BPB ↓)

| System / Team | Mean Validation BPB ↓ | Notes |
| :--- | :---: | :--- |
| Recursive | 0.91087 | Reported reference |
| Aster | 0.90980 | Reported reference |
| Hiloop | 0.90160 | Reported reference |
| Hyra (Tencent Hunyuan) | 0.90154 | Reported reference |
| **rekursiv.ai (`exp024`)** | **0.887791** | **Mean over 10 seeds (42–51); 6,164 experiments & 15,099 graph nodes in 3 days** |

#### Core Recipe Evolution Milestones (Measured in `priml/baselines/nanochat`)

- **Data Outweighed Kernels as the Single Largest Lever**: More steps on B200 initially degraded validation loss due to overfitting repeated passes over a small corpus. Holding architecture and batch size fixed while doubling training shards from 7 to 14 (explicitly excluding validation shard 7) dropped BPB from **0.96140 to 0.92088**. The final recipe uses a 16,384-token Unigram16k vocabulary, a donor-original corpus (relocating 490 documents), and a training packing buffer reduced from 1,000 to 256.
- **Capacity Allocation Beat Blind Scaling**: Under the 5-minute budget, mid-training depth growth consistently lost to full-depth baselines due to transition overhead and trajectory shift. Skewing FFN channels toward late global-attention layers, using a 256-token local window, increasing batch size to 96 sequences (196,608 tokens/step), and applying width/batch-size-adaptive learning-rate scaling produced strong gains.
- **Learned N-Gram Memory & Sparse Optimizer Kernels**: Combining Bigram (0.98840 → 0.96913), full-width Trigram (0.96343 → 0.95987), million-bucket independent regularization groups (0.96913 → 0.96707), a single-warp sparse RMSProp kernel, single FP32 second moments per row, active-row bitmap zeroing, and eager (rather than lazy) momentum decay pushed BPB from 0.89219 to 0.89059.
- **Custom Loss & Execution Kernels**: Exploiting the logit softcap upper bound to eliminate per-token max reductions, recomputing probabilities from Saved-LSE in the backward pass (0.89053 → 0.88979), CUDA Graphs with fused QK-Norm/RoPE (0.89952 → 0.89840), and single-rounding FP32 loss gradients delivered further steady gains.
- **Counterevidence & Bottleneck Audit**: Across 48 launched campaigns, a service outage left **35 completed panels backlogged awaiting verification**, with one candidate waiting **49.7 minutes** after its final run before acceptance. GPU allocation varied widely between **8.80% and 68.14%** (median single-job turnaround 6.00–6.37 min). Among 16 researchers forced to refresh context every 30 minutes, **15 still triggered context compaction**, showing aggressive hard resets do not automatically beat persistent agents.

### Limitations & Boundaries

- **Strong Dependence on Fast, Single-Scalar Evaluation**: NanoChat's 5-minute single-GPU runs offer rapid feedback and an objective continuous metric (BPB). For tasks requiring multi-hour evaluations or lacking a single objective scalar, wave search and 3-seed verification panels scale sharply in cost.
- **Humans Remain Necessary in the Loop**: Setting research priorities (e.g., testing more data instead of continuing to widen the model), orchestrating teams, and recovering from coordinator outages still required human intervention. The authors explicitly caution that human intervention and shared historical summaries prevent drawing universal rankings about which model or team topology is intrinsically best from small cohorts.
- **Validation & Transfer Risks**: Some data-filtering rules that helped H200 recipes hurt B200 recipes (**filtering reversal**), underscoring that filtering heuristics tuned on proxy hardware or sub-distributions cannot be hardcoded blindly.

## 2. Evaluation & Verification Mechanisms

1. **Three-Tier Deterministic Parity & Runtime Tracing**:
   - `priml` ships three deterministic verification scripts anchored to Karpathy's baseline commit (`b11d6f28...`): `karpathy_data_parity` (packed-token-by-token dataloader verification), `karpathy_parity` (parallel stepping asserting `torch.equal` per parameter and per gradient), and `karpathy_race` (full-budget side-by-side comparison).
   - **Runtime Tracing Catches Silent No-Op Experiments**: Meta-iterated instructions required tracing parameters end-to-end from factory → override → consuming op, catching **duplicate optimizer parameter ownership**, **mismatches between requested iteration counts and active coefficients**, and overturning a mistaken rejection.
   - **Generated-Code Audits Over Guesswork**: When a worker saw `pow` in a kernel name and proposed rewriting squaring as multiplication for speed, the Lead Scientist inspected Inductor-generated code, confirmed the compiler had already lowered `pow(2)` to `mul`, and immediately withdrew the pointless benchmark proposal.
2. **Hard Anti-Leakage Checks on Data Shards & Tokenizers**: When expanding training data from 7 to 14 shards, naively widening the range pulled validation `shard 7` into training. The Evidence Worker added explicit train/validation mutual-exclusion checks and locked all tokenizer fitting off validation text. After switching to Unigram16k, the team built a **byte-matched reference evaluation** and transparently noted that historical tokenizer swaps also shifted evaluated byte coverage and therefore cannot be interpreted as pure isolated tokenizer comparisons.
3. **Separating Local Speedups from True End-to-End Gains**:
   - **Isolated Microbenchmarks Mislead**: Standalone FP8 benchmarks showed **1.12–2.05×** throughput gains but failed to improve the full training loop once quantization overhead was included; CUDA Graph capture lowered host overhead yet slowed full step times; a masked optimizer microbenchmarked at 0.58–0.62 ms versus ~0.24 ms for the parent and was terminated early.
   - **Speed Changes Alter Numerical Semantics**: Fused kernels and sparse updates modify floating-point reduction order and optimizer momentum trajectories; the team explicitly forbids **reporting BPB reductions as numerically equivalent**.
   - **Reject Linear Additivity Assumptions**: Merging multiple changes that each passed 3-seed qualification often produces sub-additive gains (e.g., RoPE frequency + nonzero learning-rate tail); combined recipes must be re-evaluated end-to-end on **same-parent matched 3-seed panels**.
4. **Preserving Negative Results Without Writing Off Whole Directions**:
   - *Trigram Timeline Case Study*: A narrow-projection Trigram failed on a single seed (0.9751 vs. parent 0.9686). The Evidence Worker retained both code and negative metrics while explicitly recording that only the projected implementation—not trigram memory itself—had been refuted. Drawing on prior narrow-projection Bigram failures, the Lead Scientist deployed full-width Trigram atop the regularized parent, beating baseline on 3/3 matched seeds (0.96343 → 0.95987) and turning it into the shared starting point for 6 new campaigns within 90 minutes.

## 3. Takeaways for Benchmark Evaluation (Judge)

1. **Decouple Evidence Packaging from Independent Acceptance**: Having an `Evidence Worker` bundle logs, job receipts, and per-seed tables while a separate `Coordinator` performs independent verification without backdating timestamps enforces a hard boundary between "preliminary" and "qualified" results—though verification queue backlogs must be monitored.
2. **Audit for Silent No-Ops and Local-Metric Mirages**: Trace configuration parameters through runtime consumption to verify they actually take effect, and distrust isolated microbenchmark speedups or assumptions of linear additivity—merged changes must always be re-benchmarked end-to-end against an identical parent baseline.
3. **Factor Out Inherited Baselines from Net Incremental Gains**: Because earlier access to upstream qualified recipes explained 97.79%–100% of apparent advantage in controlled cohorts, horizontal evaluation of strategies or iterative edits must separate gains inherited from the baseline from the net marginal contribution of the current intervention.

## 4. Primary Sources & Provenance

- **Provenance in Material Collection**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md) (Entry 2)
- **Authors & Organization**: Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon ([rekursiv.ai](https://rekursiv.ai))
- **Publication Date**: September 14, 2026
- **Primary Links**: [Technical Blog](https://rekursiv.ai/blog/autoautoresearch/) · [NanoChat Recipe Code (`priml`)](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [`trackinizer`](https://github.com/rekursiv-ai/trackinizer) · [`priml`](https://github.com/rekursiv-ai/priml) · [`configgle`](https://github.com/rekursiv-ai/configgle) · [`sagent`](https://github.com/rekursiv-ai/sagent) (full stack Apache-2.0)
- **Access Scope**: Directly reviewed the full text of `rekursiv.ai/blog/autoautoresearch/`, the complete experiment tables and verification script documentation in `rekursiv-ai/priml/baselines/nanochat/README.md`, and the official READMEs of `trackinizer`, `priml`, `configgle`, and `sagent`.
