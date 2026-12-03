---
title: 'KernelBench: Can LLMs Write Efficient GPU Kernels?'
short_name: KernelBench
year: 2025
authors: Anne Ouyang, Simon Guo, Simran Arora, Alex L. Zhang, William Hu, Christopher Ré, Azalia Mirhoseini (Stanford University; Princeton University)
tags:
- Difficulty & Anti-Saturation
- Sandbox & Runtime
category: 09-infra-benchmark
one_liner: Organizes PyTorch-to-GPU kernel optimization tasks across four difficulty tiers with execution- and profiler-driven multi-turn refinement.
links:
  paper: https://arxiv.org/abs/2502.10517
  code: https://github.com/ScalingIntelligence/KernelBench
  blog: https://scalingintelligence.stanford.edu/blogs/kernelbench/
  dataset: https://huggingface.co/datasets/ScalingIntelligence/KernelBench
---

# KernelBench: Can LLMs Write Efficient GPU Kernels?

**English** | [中文](./kernelbench.zh.md)

> **Overview**: KernelBench (ICML 2025, Stanford & Princeton) is the foundational benchmark for LLM-driven GPU kernel optimization. The initial paper release covers **250 PyTorch ML workloads** (100 Level 1 single operators, 100 Level 2 fused operator sequences, and 50 Level 3 full model architectures; the repository later evolved to v0.1, adding Level 4 HuggingFace models plus multi-DSL and AMD ROCm support). Its core contributions are the tunable joint correctness-and-speed metric $\text{fast}_p$ and empirical proof that multi-turn execution/profiler feedback loops (Iterative Refinement) substantially lift performance in low-resource languages (CUDA accounts for only 0.073% of The Stack v1.2). Because v0 anchored only on a shifting PyTorch Eager software baseline without hardened anti-cheating sandboxing, subsequent repository updates (`kernel_static_checker.py`, Modal isolation, Harbor/RLVR adapters) and follow-on community work have been closing those engineering gaps.

## 1. Overview

- **Research Motivation**: Modern ML architectures (e.g., Transformers, Mamba) and AI accelerators evolve far faster than human kernel-engineering throughput (FlashAttention arrived 5 years after the Transformer and took another 2 years to port to Hopper). Conventional coding benchmarks judge only functional correctness or asymptotic complexity, missing hardware-level **real wall-clock efficiency**.
- **Task Formulation (Free-Granularity PyTorch-to-Kernel Translation)**:
  - **Input**: A reference PyTorch program containing `Model(torch.nn.Module)` (defining `__init__` and `forward()`) plus `get_inputs()` and `get_init_inputs()` (explicitly pinning tensor shapes and precisions to eliminate specification ambiguity).
  - **Output**: A drop-in replacement class `ModelNew(torch.nn.Module)` letting the model freely choose which operators to optimize, at what granularity (fusion, tiling, shared memory, Tensor Cores), and in which backend/DSL (main paper experiments use PyTorch inline CUDA-C extensions; the repo adds `triton`, `cute`, `tilelang`, `thunderkittens`, and AMD `hip`).
- **Evaluation-as-Ground-Truth Without Static Reference Kernels**: KernelBench is an evaluation-only benchmark that intentionally omits fixed ground-truth kernels because optimal implementations vary dynamically across GPU generations, shapes, and precisions. Instead, the PyTorch `Model` serves as a **hardware-portable executable semantic oracle**, enabling fully automated verification.
- **Test-Time Scaling Feedback Loops**: Systematically compares two search paradigms: (1) high-temperature repeated sampling ($\text{fast}_p@k$); and (2) multi-turn iterative refinement ($\text{fast}_p@N$), feeding back the prior code $G$, NVCC compile/runtime errors and correctness status $E$, and PyTorch Profiler operator timing breakdowns $P$. The repository packages these loops into the high-throughput multi-turn engine `Caesar`, the RLVR pipeline `kernelbench-tinker`, and Harbor / OpenEvolve integrations.

### Key Findings & Limitations

- **Main Hardware & Software Baseline**: Bare-metal NVIDIA L40S (48 GB HBM, 300W, Ada Lovelace), Python 3.10, PyTorch 2.5.0+cu124, CUDA 12.4, primarily FP32 (later extended to FP16/BF16 in the repo).
- **One-Shot Greedy Baseline ($\text{fast}_1$ vs. PyTorch Eager, L1 / L2 / L3)**:
  - Frontier reasoning models lead yet remain far below proficiency (<20% average): **DeepSeek-R1** (12% / 36% / 2%) and **OpenAI o1** (10% / 24% / 12%).
  - Non-reasoning models trail further: **Claude 3.5 Sonnet** (10% / 7% / 2%), **DeepSeek-V3** (6% / 4% / 8%), **GPT-4o** (4% / 5% / 0%), **Llama 3.1-405B** (3% / 0% / 2%), and **Llama 3.1-70B** (3% / 0% / 0%).
  - Reasoning models primarily reduce compilation and runtime crashes (<55% total failure rate vs. >70% for non-reasoning models), yet all models struggle heavily with **functional numerical correctness**.
- **Test-Time Scaling Gains (Budget = 10 Iterative Turns vs. 100 Samples)**:
  - **Repeated sampling**: On Level 2, $k=100$ boosts DeepSeek-V3's $\text{fast}_1$ from 4% to 37%, but on subcategories where base capability is zero (e.g., 34 convolution variants in L1), 100 samples still yield 0 solutions.
  - **Iterative refinement ($N=10$, $G+E+P$)**: Beats equal-budget repeated sampling in 5 of 6 model × level comparisons; **DeepSeek-R1** jumps from 12% / 36% / 2% to **43% / 72% / 18%** on L1 / L2 / L3, reaching >90% functional correctness on L1/L2. Feedback gains remain strongly gated by base model strength (Llama 3.1-70B and DeepSeek-V3 do not reliably benefit from profiler feedback).
- **Hardware Context & Emergent Optimizations**:
  - Hardware-optimization few-shot exemplars prompt o1 to attempt tiling on 77% of GEMM variants, yet aggressive optimizations raise compile/runtime errors and actually reduce overall $\text{fast}_1$.
  - Injecting GPU hardware specs leads R1 to attempt `wmma` instructions on ~50% of L1 matmuls, yet nearly all fail to compile—**not a single correct solution using Tensor Core instructions was observed across all experiments**.
  - Weak cross-hardware transfer: R1's L2 $\text{fast}_1$ shifts from 36% on L40S to 47% on A10G.
  - Notable bright spots: skipping zeros in sparse/diagonal matmul reached **13×** speedup; fused GELU achieved 2.9×; shared-memory cosine similarity achieved 2.8×.
- **Core Limitations & Evolution Boundaries**:
  1. **Shifting software baseline without hardware-ceiling anchoring**: Comparing solely against PyTorch Eager conflates "the baseline itself is terribly slow (e.g., diagonal matmul ignoring sparsity)" with "approaching silicon limits"—later addressed by `SOL-ExecBench`'s hardware Speed-of-Light metric.
  2. **Aging workloads and coarse tiering**: Level 3 leans toward older architectures (AlexNet, VGG, ResNet, MiniGPT), defaults to FP32, and omits backward passes and modern FP8/FP4; Level 1 mixes trivial activations with convolutions in the same tier, masking huge intra-tier variance (later critiqued and subdivided into 14 categories by `MultiKernelBench`).
  3. **Insufficient v0 sandbox isolation and anti-cheating**: Initial release did not lock GPU clocks, flush L2 caches, or guard against async-stream and caching exploits, making raw v0 vulnerable to reward hacking in RL and evolutionary search.

## 2. Task, Environment & Data Construction

- **Progressive Four-Tier Difficulty Ladder (250 Paper Tasks + Repo Level 4)**:
  - **Level 1 (100 tasks, single primitive operators)**: Matrix multiplications, convolutions, activations, normalizations, losses, etc. Difficult because PyTorch already dispatches to closed-source vendor libraries (cuBLAS/cuDNN), so beating the baseline means finding a competitive open implementation.
  - **Level 2 (100 tasks, 3–6 operator sequences)**: Chains such as `Conv + Bias + ReLU` or `Matmul + Scale + Sigmoid`, directly testing operator fusion to reduce HBM traffic against rule-based compilers like `torch.compile`.
  - **Level 3 (50 tasks, end-to-end model architectures)**: Full networks curated from GitHub (`pytorch`, `huggingface/transformers`, `pytorch-image-models`), including AlexNet, VGG, MobileNet, MiniGPT, and Mamba, demanding algorithmic restructuring (akin to FlashAttention) beyond compiler heuristics.
  - **Level 4 (repo extension, 20 HuggingFace models)**: Modern full-ecosystem open models raising real-world architectural complexity.
- **Environment & Specification Engineering**:
  - Self-contained `Model` + `get_inputs()` + `get_init_inputs()` packaging makes tasks naturally portable across GPUs (tested primarily on L40S, with cross-GPU sweeps on A10G, H100, etc.).
  - Engineering architecture decouples CPU compilation (parallelized with `build_cache=True`) from GPU timing via a multi-GPU asynchronous orchestrator (Appendix H), supporting high-throughput batch evaluation and RLVR reward computation.
- **Modular Prompt Context Injection**: Supports composable injection of (1) a minimal `add` one-shot formatting example; (2) hardware-optimization few-shot exemplars (fused GeLU, tiled matmul, minimal FlashAttention shared-memory staging); and (3) target GPU hardware specs (model, bandwidth, TFLOPS, SM/warp/thread-block topology).

## 3. Takeaways for Benchmark Construction (Builder)

- **Replace Static Reference Answers with Executable Oracles**: For open-ended optimization tasks whose optimal solution depends on hardware generation, compiler version, or runtime environment, use a clean reference program plus explicit input constructors (`get_inputs()` / `get_init_inputs()`) as the single semantic source of truth so ground truth never goes stale.
- **Build Atomic → Compositional → End-to-End Ladders Paired with Tunable Thresholds**: The L1 primitive / L2 fused-chain / L3 full-architecture hierarchy creates a crisp difficulty gradient, while raising the metric threshold $p$ lets the same task bank ratchet up difficulty automatically against saturation.
- **Decoupled High-Throughput Evaluation Architecture**: Separating CPU compilation from GPU timing—paired with build caching and serverless containers (Modal/Harbor)—forms a reusable infrastructure template for large-scale agent benchmarks and RL reward environments.

### Extended Implications for Closed Loops & Evolution

- **Feedback Granularity Caps Self-Improvement Gains**: KernelBench shows that "compiler errors + profiler operator breakdown ($G+E+P$)" decisively beats blind repeated sampling, yet once runs hit functional numerical mismatches—where numerical error feedback is far coarser than compiler diagnostics—refinement gains stall. Auto-Research closed loops must therefore supply **diagnostic-grade fine-grained feedback** rather than bare scalar pass/fail flags.
- **Decouple Aggressive Exploration from Execution Ratchets**: Injecting advanced optimization exemplars triggers tiling and WMMA exploration but depresses single-shot scores via higher compilation failures, indicating that Auto-Research loops should pair exploratory mutations with a strict **execution-verified ratchet** that retains only verified improvements.

## 4. Primary Sources & Provenance

- Collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 1)
- Paper (ICML 2025): [KernelBench: Can LLMs Write Efficient GPU Kernels? (arXiv:2502.10517)](https://arxiv.org/abs/2502.10517)
- Official repository: [ScalingIntelligence/KernelBench](https://github.com/ScalingIntelligence/KernelBench) (including `EVAL.md` and `src/kernelbench/kernel_static_checker.py`)
- Dataset & blogs: [HuggingFace Dataset](https://huggingface.co/datasets/ScalingIntelligence/KernelBench) · [Stanford Blog](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [v0.1 Release Blog](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01/)
