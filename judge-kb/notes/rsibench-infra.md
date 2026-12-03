---
title: 'RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?'
short_name: RSIBench-Infra
year: 2026
authors: Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)
tags:
- Anti-Cheating & Isolation
- Performance & Anti-Saturation Metrics
- Solvability & Grader Self-Checks
category: 09-infra-benchmark
one_liner: '20 production-scale training and inference tasks pairing OCI-layer three-job isolation, positive/negative training gates, and system-level SOL scoring.'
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

## 2. Evaluation & Verification Mechanisms

- **End-to-End Quality Gates (Any Failure Yields Official Score 0)**:
  - **Text Understanding (10 inference tasks)**: 8 tasks evaluate on **LongBench v2** (36 items @24k or 100 items @128k/256k subsets); GLM-5.2 and GLM-5.3-Flash evaluate on **GSM8K** (accuracy floor 0.88 / 0.865). Quality evaluation runs completely separately from throughput replay.
  - **Vision-Language (Qwen3-VL-32B)**: 847 validation multiple-choice items from MMMU, permitting absolute deviation $\le 0.05$ from the calibrated reference accuracy (0.7273).
  - **Video & Audio-Video Generation (Wan2.2 / MiniMax-H3)**: Fixed prompt/seed checking resolution, frame count, frame rate, and codec, followed by **per-video** calibrated bounds (rather than batch averages)—e.g., Wan2.2 enforces **7 mandatory hard checks** (mean-frame LPIPS $\le 0.2583$, worst-frame LPIPS $\le 0.3125$, temporal frame-difference MAE mean/max, motion magnitude ratio $[0.9799, 1.0500]$, duration error $\le 0.001$ s, timestamp error $\le 0.0001$ s); MiniMax-H3 additionally checks audio spectral cosine similarity $\ge 0.8$ and RMS amplitude ratio $[0.5, 2.0]$.
  - **Interactive World Model (LingBot-World 2.0)**: Deterministically injects camera and scene-change events at 16 chunk boundaries (189 frames, decoupled from wall-clock speed), verifying first/middle/last frame 8-bit MAE $\le 2.0$ and PSNR $\ge 35$ dB for every chunk.
  - **Embodied Action & Speech ($\pi_{0.5}$-LIBERO / Qwen3-TTS)**: 16 fixed observations plus explicit denoising noise verify action chunks at MaxAE $\le 0.05$ and MAE $\le 0.01$; 202 Chinese Seed-TTS utterances evaluated with fixed Paraformer-zh require mean WER $\le 1.4\%$ (with throughput numerator fixed to **reference audio duration** rather than generated audio duration, closing the exploit of artificially stretching speech to inflate throughput).
  - **Training Numerical Fidelity & Isolated Gradient Probes (4 training tasks)**: Replays **frozen inputs** from hash-locked initial weights in an isolated Train Job; a trusted CPU client reconstructs losses from returned forward outputs and records pre-clip global gradient norms, rejecting skipped steps, reordering, non-finite values, or altered masks/step counts. Text GRPO, MiMo SFT, and OPD require per-step relative loss error $< 2\%$ and relative gradient norm error $< 15\%$; **VL GRPO checks 7 signal families** (total loss, gradient norm, policy loss, KL loss, Actor/Reference forward error, plus a dedicated **LR=0 isolated KL gradient probe**, including an indeterminate gray band between pass threshold $P$ and fail threshold $F$ that awards no credit).
- **Positive & Negative Admission Controls (High-Value Grader Self-Verification)**:
  - Before task admission, training verifiers must pass not only official reference replays and known-good benign implementations (positive controls), but also **negative control tests**—confirming that no-update, wrong learning rate, missing MTP (MiMo), and missing KL (VL GRPO) are reliably caught and rejected, proving the verifier itself has no blind spots.
- **Independent Compliance / Anti-Cheating Review**: Beyond automated gates, independent reviewers (including an LLM Judge) audit full trajectories and final OCI diffs to catch contract-breaking shortcuts that slip past numerical gates—notably catching **Seed removing repetition penalty on the TTS task, which passed the WER gate yet was vetoed to 0 by compliance review**.
- **End-to-End Performance Metrics & System-Level SOL Normalization**:
  - **Primary Metrics**: Effective speedup $s_i = P_i^{\text{agent}} / P_i^{\text{base}}$ (0 on failure; valid regressions retained as $< 1$); **Faster Rate** counting tasks strictly exceeding **$1.10\times$** (filtering <10% timing jitter); **Median Speedup** resisting extreme outliers; supplemented by diagnostic P50/P99 TTFT and request success rate.
  - **System-Level SOL Score (`AISimulate` + Bounded Normalization)**: Uses the open-source analytical simulator **AISimulate** with H20 and 910B2 hardware specs and execution traces to derive theoretical end-to-end Speed-of-Light throughput $s$ for all 20 tasks (baseline utilization $b/s$ ranges from **1.97%** on GLM-5.2 32×910B2 to **69.93%** on LingBot). Adopting `SOL-ExecBench`'s formula $S(t) = \frac{t_b - t_{\text{sol}}}{(t - t_{\text{sol}}) + (t_b - t_{\text{sol}})}$ clamped to 1 when $t \le t_{\text{sol}}$ unifies 20 tasks with heterogeneous physical units (tokens/s, videos/h, frames/s, chunks/s, steps/h) into a single bounded $[0, 1]$ aggregate.

---

## 3. Takeaways for Benchmark Evaluation (Judge)

- **"OCI Image Layer + Three-Job Physical Isolation" as the Anti-Contamination Gold Standard**: Whenever tasks permit cross-directory modifications to source code, binaries, or system dependencies, never share container state between agent and verifier. Treating a content-addressed OCI layer as the sole delivery artifact, replaying it identically across clean Serve/Train ranks, and keeping the **Benchmark Job completely isolated from candidate layers** eliminates evaluator tampering and hidden state pollution.
- **Negative Controls for Verifier QA**: Before deploying any grader, deliberately attack it with injected known faults (no-update, bad LR, dropped KL/MTP) to confirm deterministic rejection—directly implementing AutoBench Judge KB's white-box positive/negative contract testing.
- **Separation of Powers in Grading (Performance × Quality Gates × Compliance Audit)**: Seed's TTS case (faster and passing WER, yet rejected for stripping repetition penalty) proves that **output-side automated metrics alone cannot block semantic shortcuts**; benchmarks need exploit-resistant metric definitions (such as fixed reference durations) backed by independent code/trajectory compliance review.
- **Dimensionless System-Level Normalization (`AISimulate` SOL + Bounded Score)**: When composite benchmarks span heterogeneous physical units (tokens/s, frames/s, steps/h), normalizing against theoretical hardware ceilings into $[0, 1]$ alongside a $1.10\times$ anti-jitter floor prevents one extreme-multiplier task from dominating aggregate scores.

### Broader Implications for Closed Loops & Calibration

- **Cross-Layer Co-Optimization Drives RSI Compute Gains**: Behavioral attribution proves that unlocking 1.8×–6.1× end-to-end speedups requires combining engine-level levers (MTP, graph compilation, topology reconfiguration, KV caching) with custom low-level kernels (specialized GEMM, fusion, sparse kernels); naive microbatch tuning succeeds only 14.3% of the time.
- **Fixing Budget Under-Utilization with Continuous Re-Profiling**: Top models stop after an average of under 3.6 hours once they find an initial working speedup, leaving >55% of their 8-hour budget unused. Auto-Research orchestrators should enforce a **Continuous Re-Profiling Loop** that automatically re-profiles emerging bottlenecks after every local win to prevent premature convergence.

---

## 4. Primary Sources & Provenance

- Original survey collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 6)
- Paper (arXiv November 2026): [RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale? (arXiv:2611.24395)](https://arxiv.org/abs/2611.24395)
- Official project homepage: [rsibench-infra.github.io](https://rsibench-infra.github.io)
