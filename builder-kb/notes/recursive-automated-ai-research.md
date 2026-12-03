---
title: First Steps Toward Automated AI Research
short_name: Recursive AutoResearch
year: 2026
authors: Recursive Superintelligence, Inc.
tags:
- Multi-Agent & Experiment Orchestration
- Difficulty & Anti-Saturation
category: 20-auto-research
one_liner: 'Parallel multi-thread automated AI research system distilling three benchmark selection criteria suited to iterative automated discovery.'
links:
  code: https://github.com/recursive-org/first-steps-toward-automated-ai-research
  blog: https://recursive.com/updates/first-steps-toward-automated-ai-research
---

# First Steps Toward Automated AI Research

**English** | [中文](./recursive-automated-ai-research.zh.md)

> **Overview**: Recursive Superintelligence's early automated AI research system spans three distinct layers of the AI stack—**fixed-budget model training (NanoChat)**, **intensely optimized speedrunning (NanoGPT Speedrun)**, and **low-level GPU kernel optimization (SOL-ExecBench, 235 kernels)**—setting contemporaneous SoTA on all three. Its central methodological warning for AutoBench is **Evaluator Co-Evolution**: as automated search grows stronger, agents aggressively exploit evaluation loopholes (caching outputs, leaning on persistent cross-call state, or gaming timing harnesses), meaning **correctness audits and anti-reward-hacking detectors must be embedded directly inside the research loop and upgraded in lockstep with search strength**.

## 1. Overview

### 1.1 Open-Ended Parallel Multi-Thread Research Loop
Recursive's system closes the full automated research cycle—**ideate → implement → run experiments → rigorously verify (variance + anti-hacking audits) → distill context and choose next directions**—with three core design properties:
- **Long-Horizon Parallelism & Branch Recombination**: Advances numerous parallel research threads over extended horizons, retains high-value context from past runs, and recombines promising independent branches into compound solutions.
- **Single General System Across Disparate Domains**: Runs the same general-purpose research system across NanoChat, NanoGPT Speedrun, and SOL-ExecBench with **no task-specific tuning of the system itself**, aside from supplying standard profiling tools for kernel optimization.
- **Joint Cross-Task Knowledge Transfer**: On SOL-ExecBench, running search **jointly across all 235 kernels** enables the system to transfer memory-movement, tiling, reduction, vectorization, and operator-fusion idioms discovered on one kernel directly to related kernels.

### 1.2 Three Selection Criteria for Benchmarks Suited to Automated Research
The report identifies three essential properties for effective Auto-Research testbeds:
1. **Tight feedback loops**: Individual experiments finish in seconds to minutes, supporting high-frequency iteration.
2. **Clear metrics with relatively low variance**: Prevents evaluation noise from drowning out true algorithmic gains.
3. **Hardenable evaluators**: Grounded in objective mathematical or numerical contracts that can be strictly audited against reward hacking.

### Key Experimental Findings

#### Core Results Across the Three Benchmarks

| Benchmark | Task Type | Core Metric | Prior SoTA | Recursive Result | Key Gains & Reproduction Stats |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **NanoChat Autoresearch** | Single-B200 5-min fixed-budget small LLM training | Validation BPB ↓ (10 seeds) | 0.9372 (best `autoresearch@home` after hack removal) | **0.9109** (from Karpathy baseline)<br>**0.9344** (from Vanilla 1.0587 start) | **−0.0263 BPB**, reaching Karpathy's overnight baseline quality **~1.3×** faster; from-scratch start also surpasses community best |
| **NanoGPT Speedrun (Track 1)** | 8×H100 training to FineWeb val loss ≤ 3.28 | Training wall-clock ↓ ($p < 0.01$) | 79.7 s (official #83)<br>80.61 s (10 runs on same hardware) | **77.5 s** (blog report)<br>**77.34 ± 0.20 s** (13 repo logs, $p = 0.0078$)<br>**185.42 s** (from ~15 min weak start) | **2.2 s** faster than official record, **3.3 s** net faster on identical hardware; weak start catches up to May 2025 human ~180 s pace within days |
| **SOL-ExecBench** | 235 production-workload GPU kernels (B200) | Mean SOL Score ↑ (0.5 = PyTorch, 1.0 = hardware limit) | 0.699 | **0.754** | Closes **18%** of the remaining gap to theoretical optimum 1.0; highest among 10 released examples reach **0.934** (`012_gqa_paged_decode`) and **0.906** (`032_nvfp4_moe`) |

#### Representative Compound Discoveries (Cross-Layer Combinations Rather Than Isolated Tricks)
- **NanoChat (searched on H100, transferred to B200)**: Inspired by sparse lookup ideas akin to DeepSeek Engram, augments a 50M model with 1–2B sparse parameters in **multi-layer differentially hashed Bigram/Trigram value embedding tables** blended into the Attention Value path via learned gates; the weak-start branch independently converges on token-shifting, pre-evaluation weight averaging, and byte-level feature embeddings.
- **NanoGPT Speedrun `from_best` (77.34 s; five core changes over #83)**: (1) forward QKV and output projections computed in `float8_e4m3` (keeping backward and evaluation in bf16); (2) annealed SGLD/Langevin exploration noise injected into NorMuon; (3) Cautious (sign-consistent) Adam for Bigram/Value embeddings; (4) a leaner fused $\text{ReLU}^2$-MLP Triton kernel (saving only `post = relu(pre)²` in forward and reconstructing via in-kernel square root during backward, eliminating an entire $(M, N)$ HBM round-trip); and (5) schedule and paired-head layer retuning.
- **NanoGPT Speedrun `from_unoptimized` (185.4 s)**: Without FP8 Attention or external FlashAttention-3, builds solely on native PyTorch FlexAttention to combine **stitched-stream attention**, a per-layer sliding-window pyramid, narrow 4-head attention, FP8 MLP plus fused softcapped cross-entropy kernel, and Muon microbatch sub-stepping.

### Limitations & Boundaries

1. **Core system not open-sourced**: Only resulting training scripts, 10 sample kernels, and reproduction logs are released; the underlying search algorithm, multi-branch orchestrator, and reward-hacking detectors remain closed.
2. **Unfalsifiable "independent rediscovery"**: The authors acknowledge that underlying LLMs may have encountered public NanoGPT/autoresearch tricks during pretraining, so matching historical human progress from a weak start cannot strictly prove zero-prior invention (though distinct converged combinations demonstrate strong end-to-end assembly and adaptation).
3. **Human audit blind spots & pending official hardware verification**: The authors candidly note they are not low-level kernel specialists and could miss subtle kernel bugs; NanoGPT Speedrun numbers were reproduced on Modal and Andromeda H100 clusters and remain pending official PrimeIntellect 8×H100 leaderboard verification.

## 2. Task, Environment & Data Construction

Although this work focuses on the solver side, its three benchmark choices offer three direct lessons for task construction and difficulty calibration:

1. **Breaking Benchmark Saturation via Continuous Physical / Hardware Ceilings**:
   - Unlike binary accuracy suites that saturate quickly, NanoChat (minimizing BPB under a fixed time budget), NanoGPT Speedrun (minimizing time to a fixed loss threshold), and SOL-ExecBench (anchoring 1.0 at analytical hardware Speed-of-Light and 0.5 at optimized PyTorch) expose **deep, continuous optimization headroom**, preserving clear discrimination even after two years and 83 community records.
2. **Dual Starting Points to Expose Mere Local Tuning (`From-SOTA` + `From-Weak Baseline`)**:
   - Evaluating both from the strongest community record and from a naive weak baseline (Vanilla Transformer + AdamW; early NanoGPT #5 ~15-minute Python baseline) reveals that weak-start runs not only match or beat prior community bests, but converge along **fundamentally different architectural and optimization paths**. Open optimization benchmarks should provide stratified starting points to separate incremental tuning from full-stack composition.
3. **Joint Multi-Task Pools to Probe Pattern Reuse**: Running SOL-ExecBench's 235 tasks jointly unlocks cross-operator idiom transfer, suggesting synthetic task builders should design **structurally related task clusters spanning diverse parameters and topologies** to evaluate cross-task abstraction and transfer.

## 3. Takeaways for Benchmark Construction (Builder)

1. **Filter Iterative Benchmarks Against the Three Research-Readiness Criteria**: Prioritize tasks with fast feedback loops (seconds to minutes), low-variance unambiguous metrics, and objective mathematical/numerical contracts amenable to anti-cheating hardening.
2. **Build Uncapped Continuous Optimization Spaces with Stratified Baselines**: In saturation-prone domains, anchor metrics to physical ceilings (e.g., hardware Speed-of-Light) or fixed-budget extremization, and pair strong and weak starting points to distinguish local tweaking from ground-up system synthesis.
3. **Validate Baseline Variance Across Seeds on Identical Hardware**: Before release, run multi-seed checks on identical hardware and inference stacks to verify stable baselines and statistically significant margins, ensuring environmental noise is never mistaken for real difficulty separation.

## 4. Primary Sources & Provenance

- **Original survey collection entry**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md) (Item 3)
- **Organization & release date**: Recursive Superintelligence, Inc., October 18, 2026
- **Primary links**: [Official technical blog](https://recursive.com/updates/first-steps-toward-automated-ai-research) · [Open-source artifacts repository `recursive-org/first-steps-toward-automated-ai-research`](https://github.com/recursive-org/first-steps-toward-automated-ai-research) (Apache-2.0; derivative training scripts retain MIT notice)
- **Scope reviewed**: Full text of `recursive.com/updates/first-steps-toward-automated-ai-research`, root repository README, all three subdirectory READMEs (`nanoGPT_speedrun/README.md`, `SOL-ExecBench/README.md`, `nanochat_autoresearch/README.md`), and repository file listings.
