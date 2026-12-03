---
title: '(auto)²-research: SoTA on Karpathy''s NanoChat Benchmark'
short_name: AutoAutoResearch (rekursiv.ai)
year: 2026
authors: rekursiv.ai (Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon)
tags:
- Multi-Agent & Experiment Orchestration
- Automated Synthesis Loops
category: 20-auto-research
one_liner: Open-source multi-agent research stack (Trackinizer, Configgle, sagent) running 6,164 experiments in 3 days to set NanoChat SoTA.
links:
  code: https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat
  blog: https://rekursiv.ai/blog/autoautoresearch/
---

# (auto)²-research: SoTA on Karpathy's NanoChat Benchmark

**English** | [中文](./autoautoresearch.zh.md)

> **Overview**: An engineering case study in multi-agent autonomous research orchestration (meta-harness) and experimental memory graphs. Its core idea is letting agent teams **concurrently run experiments and evolve the instructions, handoff protocols, and verification workflows governing how research is done**. Its four-component open-source stack (`Trackinizer`, `Priml`, `Configgle`, `sagent`) and operational practices—preserving negative results, using runnable recipe handoffs, and separating inherited gains from net new contributions—provide direct design patterns for large-scale iterative task synthesis and environment evolution.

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

## 2. Task, Environment & Data Construction

1. **Low-Cost Proxy Hardware Search + High-Cost Target Transfer (Proxy-to-Target Scaling)**:
   - Because final evaluation required a single NVIDIA B200 (300 s budget), the team ran 2.5 days of large-scale exploration on an **H200 cluster**, calibrating an H200 525 s budget as a tight proxy for B200 300 s (`exp022` H200 525 s at 0.887457 vs. `exp024` B200 300 s at 0.887791), before spending the final half-day verifying on B200—dramatically cutting search compute costs.
2. **Empirical Lessons & Cautions from Meta-Campaign Self-Rewriting**:
   - **Make Permissions Explicit**: One researcher mistakenly believed it could only modify configs and not add new modules; once corrected, it submitted hashed-bigram within minutes, dropping BPB from 0.98543 to 0.97990 (and later 0.97110).
   - **Replace Hard Cutoffs with Feasibility Decisions**: Replacing a fixed 105-minute stop rule with a dynamic check of whether remaining time sufficed for staging + training + evaluation + logging yielded 4 extra completed valid experiments.
   - **Atomic Publishing & Receipt-First Recovery**: Assigning a dedicated publisher to perform parse checking, atomic publishing, and read-back verification lowered median publish latency from **187 s to 142 s**, while receipt-first recovery avoided duplicate job submissions.
   - **Counterintuitive Lesson (Workflow Optimization ≠ Higher Final Score)**: Each process fix improved valid job throughput, caught false claims, or cut publishing latency, yet **did not automatically yield the best terminal score** in its controlled cohort. Similarly, a Trigram team running 65 jobs beat a solo agent running 112 jobs, whereas in another wave a solo agent beat a large team and a 2-person squad outperformed larger, more expensive teams—proving that raw experiment volume, team expansion, or local workflow speedups do not equate to discovering breakthrough recipes.
3. **Critical Confounder Warning: Inherited Advantage Masks True Research Skill**: In a controlled retrieval-strategy cohort, **how early an agent gained access to already-qualified inherited recipes explained 97.79%–100% of area-under-improvement over baseline**. Without explicitly separating inherited progress from net new contributions, horizontal comparisons across agents or strategies become severely distorted.

## 3. Takeaways for Benchmark Construction (Builder)

1. **Use Runnable Inherited Recipes for Cross-Round Handoffs**: `Configgle`'s Python configuration inheritance (`cfg = exp000()` with targeted overrides) replaces prose handoffs with diffs that are reproducible, inspectable, and rollback-safe across iterative task-synthesis and environment-evolution rounds.
2. **Explore on Cheap Proxy Environments Before Transferring to Target Stacks**: Validate broad search directions in cheaper proxy configurations (analogous to H200 525 s proxying B200 300 s) before verifying on expensive target infrastructure—while guarding against cross-distribution **filtering reversal**.
3. **Preserve Negative Results and Distinguish "Implementation Failure" from "Dead Direction"**: Log structured failure causes for every task-construction experiment so subsequent rounds neither repeat broken attempts nor prematurely abandon promising ideas after a single flawed implementation.

## 4. Primary Sources & Provenance

- **Provenance in Material Collection**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md) (Entry 2)
- **Authors & Organization**: Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon ([rekursiv.ai](https://rekursiv.ai))
- **Publication Date**: September 14, 2026
- **Primary Links**: [Technical Blog](https://rekursiv.ai/blog/autoautoresearch/) · [NanoChat Recipe Code (`priml`)](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [`trackinizer`](https://github.com/rekursiv-ai/trackinizer) · [`priml`](https://github.com/rekursiv-ai/priml) · [`configgle`](https://github.com/rekursiv-ai/configgle) · [`sagent`](https://github.com/rekursiv-ai/sagent) (full stack Apache-2.0)
- **Access Scope**: Directly reviewed the full text of `rekursiv.ai/blog/autoautoresearch/`, the complete experiment tables and verification script documentation in `rekursiv-ai/priml/baselines/nanochat/README.md`, and the official READMEs of `trackinizer`, `priml`, `configgle`, and `sagent`.
