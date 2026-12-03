---
title: 'RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?'
short_name: RSIBench-Infra
year: 2026
authors: Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)
tags:
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 09-infra-benchmark
one_liner: 'Cross-stack training and inference optimization benchmark scaling up to 32 accelerators and multimodal models, with a 5-task single-GPU Lite set.'
links:
  paper: https://arxiv.org/abs/2611.24395
  blog: https://rsibench-infra.github.io
---

# RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?

**English** | [中文](./rsibench-infra.zh.md)

> **Overview**: RSIBench-Infra (arXiv November 2026, ByteDance Seed & Tsinghua AIR with SIA-Lab) pushes infrastructure benchmarking from single-device single kernels to **production-scale, multi-node multi-accelerator (up to 32 accelerators across NVIDIA H20 GPUs and Huawei Ascend 910B2 NPUs), full-stack (engine/scheduling + kernel + instruction-layer) end-to-end training and inference optimization**, directly targeting the compute-efficiency bottleneck of Recursive Self-Improvement (RSI). The suite includes **20 production-grade tasks** (16 inference + 4 full-parameter BF16 training, spanning 1.7B–2.8T parameters, 6+ modalities, and 7 serving/training engines) formulated under Harbor's $T = (I, E, V)$ abstraction. Moving beyond git patches, it introduces an **OCI filesystem image-layer submission protocol (`submit_oci.tar.gz`)** and **three-job physical isolation (Agent / Serve-Train / Clean Benchmark)**, enforces rigorous **end-to-end quality gates, positive/negative admission controls, and independent compliance audits**, extends `SOL-ExecBench`'s SOL Score to full-system throughput via `AISimulate`, and ships a **5-task single-H20 Lite Set** to lower community reproduction barriers.

---

## 1. Overview

- **Motivation (Closing the "Single-Layer Local Optimum ≠ End-to-End Gain" Gap)**: Production LLM serving engines typically achieve only 22%–38% of theoretical end-to-end throughput, directly throttling rollout generation and parameter updates in RSI loops. Existing single-layer benchmarks (`KernelBench`, `FlashInfer-Bench`, `SOL-ExecBench` at the kernel layer; `PTXBench`, `KernelCraft` at the instruction layer; `VibeServe`, `InferenceBench` at the engine layer) lock edits to one abstraction tier and fail to test global bottleneck diagnosis and cross-layer co-optimization across distributed stacks.
- **Harbor-Style Task Abstraction $T = (I, E, V)$ with Open Cross-Stack Boundaries**:
  - **Instruction $I$**: Optimization target (end-to-end throughput), baseline configuration, hard constraints (forbidding changes to model weights, loss objectives, effective batch size, context limits, or external service contracts), and submission specs; inference tasks also provide `e2e-infer-opt` engineering guidance (establish baseline → classify bottleneck → trace hotspots → verify via isolated microbenchmarks → iterate end to end).
  - **Environment $E$**: Runnable baseline environments, weights, datasets, and fixed hardware allocations (1 card up to 4×8 = 32 cards) grounded in official deployment cookbooks and training docs. Inside the sandbox, agents may **freely modify engine source code, compile custom operator libraries, reconfigure parallel topology (TP/PP/EP), enable graph compilation or speculative decoding, or rewrite kernels and installed packages**.
  - **Verifier $V$**: Isolated verification code, fixed quality-gating assets, and performance load-testing drivers.
- **OCI Filesystem Layer Protocol & Three-Job Physical Isolation (Core Architectural Innovation)**:
  - Because full-stack optimizations span multiple repositories, system libraries, and compiled binaries, traditional `git diff`/`patch` submissions break down. Agents must package all permitted edits plus `launch.sh` into a single **OCI Filesystem Layer (`submit_oci.tar.gz`)**.
  - **Three Fully Decoupled Execution Jobs**:
    1. **Agent Job**: Profiles, edits, self-tests, and exports the OCI layer within an 8-hour budget.
    2. **Serve / Train Job**: Boots fresh from the clean base image, verifies engine baseline and layer digest, and applies the **exact same OCI layer across every distributed rank** (eliminating residual agent runtime state).
    3. **Benchmark Job**: **Never mounts the candidate OCI layer**, driving quality gates and throughput timing solely through exposed service APIs or a trusted CPU Tinker client—physically preventing any tampering with evaluation scripts or timers.

---

### Key Experimental Findings & Limitations

- **Main Experimental Setup**: Evaluates 7 frontier model–harness pairs (GPT-6 Astra + Codex, Claude Opus 5.5 + Claude Code, and GLM-5.3, Qwen3.8-Max, DeepSeek V4 Flash, Kimi K3, and Seed Evolving on OpenCode), standardized at `reasoning=max`, 1M context, **8-hour per-task budget**, and single-run point estimates. (Note: Claude Opus 5.5 encountered HTTP 400 API safety-policy aborts on 10 tasks; per the paper's protocol, its metrics are reported over its 10 valid tasks rather than counting aborts as zero.)
- **Full Suite & Lite Leaderboard Summary (130 official submissions; 86, or 66.2%, exceed the $1.10\times$ faster threshold)**:

| Model + Harness | Valid Tasks | Faster Rate (>1.10×) | Median Speedup | Mean SOL | Lite Mean | Avg. Duration | Total Tokens (M) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra** (Codex) | 20 | **80%** (16/20) | **1.3335×** | **0.667** | 0.641 | 3:36 | 493.12 |
| **Claude Opus 5.5** (Claude Code) | 10† | 80% (8/10) | 1.3431× | 0.711† | 0.798‡ | **3:25** | 1,135.86 |
| **GLM-5.3** (OpenCode) | 20 | 70% (14/20) | 1.2772× | 0.626 | 0.643 | 5:26 | 1,231.40 |
| **Qwen3.8-Max** (OpenCode) | 20 | 70% (14/20) | 1.2107× | 0.577 | **0.670** | 6:53 | 835.37 |
| **DeepSeek V4 Flash** (OpenCode) | 20 | 60% (12/20) | 1.2846× | 0.614 | 0.508 | 6:29 | 947.11 |
| **Kimi K3** (OpenCode) | 20 | 60% (12/20) | 1.1277× | 0.627 | 0.597 | 5:09 | 755.89 |
| **Seed Evolving** (OpenCode) | 20 | 50% (10/20) | 1.0933× | 0.570 | 0.602 | 5:42 | 719.61 |

- **20-Category Optimization Behavior Spectrum & High-Yield Attribution (Figure 3 & Appendix D Tables 7–8)**:
  - High-frequency, high-win-rate global levers span both engine configuration and custom kernels: **Speculative Decoding / MTP** (22/23 Faster, **95.7%**), **Specialized GEMM/GEMV** (15/15, **100%**), **Quantization / Weight Layout** (6/6, **100%**), **Attention Backend** (16/17, **94.1%**), **Graph / Compilation** (31/35, **88.6%**), **Parallel Topology** (15/17, **88.2%**, e.g., Astra and Seed reconfiguring Kimi K3 from TP32 to TP8/PP4), **Cache / Memory** (31/39, **79.5%**), and **Operator Fusion** (15/20, **75.0%**).
  - Conversely, **Batch / Microbatch Tuning** (1/7, 14.3%) and **Communication / Overlap** (4/9, 44.4%) rarely translate reliably into end-to-end gains.
  - **Representative Cross-Stack Breakthroughs**: Claude achieved **6.1062×** on LLaDA text diffusion by combining block-causal prefill, vectorized decoding, and state reuse; Qwen reached **3.3276×** on Inkling by combining native MTP, an expanded GPU KV pool, and tiered host caching; Astra reached **1.7958×** on GLM-5.3 by hand-writing a small-head sparse attention kernel.
- **Failure Anatomy & Cost Frontier**:
  - The 44 non-Faster submissions break down into 35 low-gain runs ($\le 1.10\times$) and **9 official zeros** (4 deployment failures, 4 quality-gate failures such as Qwen on MiMo SFT achieving 1.2540× speedup at the cost of accuracy, and 1 compliance rejection where Seed altered repetition penalty on TTS).
  - **Premature Stopping Wastes Budget**: Astra and Claude consumed under 45% of their 8-hour allowance (~3.5 h) before submitting early, suggesting continuous re-profiling loops could push ceilings higher. DeepSeek, GLM, Kimi, and Astra trace the API cost Pareto frontier.
- **Core Limitations & Boundaries**:
  1. **Single-run point estimates and unreleased code**: Each model–task pair ran once without multi-run confidence intervals, and models were paired with differing harnesses (Codex / Claude Code / OpenCode). Only the paper and project homepage are currently public; the full GitHub evaluation repository has not yet been released.
  2. **Short-window and local proxy verification boundaries**: Training gates check local numerical curve fidelity on frozen inputs rather than full long-horizon convergence or downstream generalization; $\pi_{0.5}$ verifies action output equivalence without closed-loop physical robot execution; TTS checks WER intelligibility without voice-timbre similarity.
  3. **Steep hardware barrier**: Running all 20 tasks requires up to 32×H20 GPU and 32×Ascend 910B2 NPU clusters, leaving most academic groups limited to the 5-task single-GPU Lite Set.

---

## 2. Task, Environment & Data Construction

- **Three-Stage Industrial Task Pipeline (Baseline Preparation → Task Specification → Calibration & Admission)**:
  1. **Official Cookbook Baselines**: Inference tasks instantiate official deployment cookbooks for vLLM, SGLang, SGLang-Diffusion, vLLM-Omni, and TensorRT-LLM; training tasks adopt official `verl` recipes exposed as controlled server endpoints via SkyRL-Tinker / verl-tinker.
  2. **High-Fidelity Production Workload Synthesis**: Long-context text inference replays real **Terminal-Bench 2.1** agent trajectories (20 sessions, 894 requests) converted into **Mooncake Trace** format, deterministically reconstructing sequence lengths and authentic **prefix-sharing** trees at 128-token block granularity under ASAP dispatch to stress long-context prefill, KV caching, and inter-node communication. Training workloads strictly account for complete work steps (including rollout, weight synchronization, old-policy/reference forward passes, teacher scoring, and completion of all optimizer futures) while logging workload manifests to block "fewer steps / fewer samples" pseudo-speedups.
  3. **Full 20-Task Matrix + 5-Task Single-GPU Lite Set**:
     - **16 Inference Tasks**: SGLang (7: GLM-5.2 744B on 2×16 NPU, GLM-5.3 744B on 2×8 GPU, Inkling 975B on 8 GPU, Kimi K3 2.8T on 4×8 GPU, LLaDA2.1-mini 16B text diffusion, Qwen3.8 27B, Qwen3-VL 32B), SGLang-Diffusion (2: LingBot-World 2.0 14B on 8 GPU, $\pi_{0.5}$-LIBERO 3.3B), vLLM (3: Muse-Glimmer 30B, DeepSeek V4 Flash 284B on 8 NPU, GLM-5.3-Flash 320B on 2×8 NPU), vLLM-Omni (3: MiniMax-H3 64B on 2 GPU, Wan2.2 TI2V 5B, Qwen3-TTS 1.7B), and TensorRT-LLM (1: Nemotron 3 Ultra 550B on 8 GPU).
     - **4 Full-Parameter BF16 Training Tasks**: SkyRL (2: Qwen3-30B-A3B DAPO-GRPO on 8 GPU, MiMo-7B-RL MTP-SFT on 8 GPU) and VeRL (2: Qwen3-8B/32B On-Policy Distillation on 2×8 GPU, Qwen3-VL-8B Geo3K GRPO on 8 GPU).
     - **5-Task Single-H20 Lite Set**: Qwen3.8-27B, Muse-Glimmer-30B, Qwen3-VL-32B, LLaDA2.1-mini-16B, and Wan2.2-TI2V-5B—preserving multi-engine and multimodal breadth at accessible compute.

---

## 3. Takeaways for Benchmark Construction (Builder)

- **Official-Cookbook-to-Harbor Task Pipeline**: Anchoring tasks directly to official production deployment cookbooks and freezing them into `launch.sh` plus hash-locked $(I, E, V)$ asset bundles guarantees 100% alignment with high-value production bottlenecks.
- **Full Suite + Representative Single-GPU Lite Tiering**: Publishing a companion 1-GPU Lite subset that preserves engine and modality diversity alongside a cluster-scale flagship suite bridges "industrial ceiling measurement" with "high-frequency low-cost iteration probing."
- **Deterministic Prefix & Event-Boundary Replay**: Reconstructing real agent trajectories into length- and prefix-sharing-preserving Mooncake traces—and injecting interactive events at logical chunk boundaries rather than wall-clock timestamps—makes high-concurrency and long-horizon interactive systems evaluation strictly reproducible.

### Broader Implications for Closed Loops & Evolution

- **Cross-Layer Co-Optimization Drives RSI Compute Gains**: Behavioral attribution proves that unlocking 1.8×–6.1× end-to-end speedups requires combining engine-level levers (MTP, graph compilation, topology reconfiguration, KV caching) with custom low-level kernels (specialized GEMM, fusion, sparse kernels); naive microbatch tuning succeeds only 14.3% of the time.
- **Fixing Budget Under-Utilization with Continuous Re-Profiling**: Top models stop after an average of under 3.6 hours once they find an initial working speedup, leaving >55% of their 8-hour budget unused. Auto-Research orchestrators should enforce a **Continuous Re-Profiling Loop** that automatically re-profiles emerging bottlenecks after every local win to prevent premature convergence.

---

## 4. Primary Sources & Provenance

- Original survey collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 6)
- Paper (arXiv November 2026): [RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale? (arXiv:2611.24395)](https://arxiv.org/abs/2611.24395)
- Official project homepage: [rsibench-infra.github.io](https://rsibench-infra.github.io)
