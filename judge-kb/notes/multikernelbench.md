---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (Nanjing University; Zhejiang University)
tags:
- Anti-Cheating & Isolation
- Deterministic Verification
category: 09-infra-benchmark
one_liner: 'Cross-platform 285-task kernel benchmark spanning GPU, NPU, and TPU with AST allowlist/blocklist auditing to block library-call cheating.'
links:
  paper: https://arxiv.org/abs/2507.17773
  code: https://github.com/wzzll123/MultiKernelBench
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

**English** | [中文](./multikernelbench.zh.md)

> **Overview**: MultiKernelBench (arXiv 2025, Nanjing University & Zhejiang University) addresses three structural limitations of `KernelBench` and `TritonBench`—tight coupling to the NVIDIA ecosystem, overly coarse categorization, and imbalanced task coverage—by expanding 250 base tasks into **285 tasks across 14 fine-grained functional categories**. The paper evaluates three heterogeneous hardware platforms—**NVIDIA GPU (CUDA)**, **Huawei Ascend NPU (AscendC)**, and **Google TPU (Pallas)** (855 platform × task evaluation points)—while the open-source repository continues to expand with Intel GPU (SYCL), Moore Threads GPU (MUSA), TileLang-Ascend, 15 Attention (MQA/GQA) tasks, and AST-level anti-cheating detection (`utils/cheating_detection.py`). Its core engineering contribution is a **pluggable backend abstraction layer (`@register_backend`)**, while its headline empirical finding is that operator difficulty within the same coarse tier can vary by more than 6× (Activation 88.9% vs. Convolution 13.7%), and low-resource platforms (AscendC/Pallas) nearly collapse under a generic `add` example yet gain **100%–380% relative pass-rate improvements** with **Category-Aware One-Shot** prompting.

---

## 1. Overview

- **Three Diagnostic Critiques of Prior Kernel Benchmarks**:
  1. **Single-Vendor Coupling**: Existing benchmarks hard-code compilation, execution, and timing into the NVIDIA CUDA stack, failing to test kernel synthesis for heterogeneous accelerators (such as the Huawei Ascend NPU's heterogeneous Scalar/Vector/Cube three-unit architecture or Google TPU systolic arrays).
  2. **Coarse Buckets Mask Extreme Variance**: `KernelBench`'s three-level difficulty hierarchy creates severe blind spots—DeepSeek-V3 scores 0% CUDA accuracy on Level-1 Convolution while exceeding 80% on Level-1 Activation.
  3. **Incomplete and Skewed Operator Coverage**: Critical categories such as Optimizer, Broadcast, and Resize were absent, while Index previously had only 2 tasks.
- **Modular Backend Abstraction**:
  - Hardware specifics are isolated inside a unified `Backend` base class requiring only five standard methods (`get_device()`, `get_hardware_name()`, `compile(generated_code, op)`, `correctness_execution(ref_src)`, `time_execution()`, plus optional `cleanup()`) registered via `@register_backend(<name>)`. New hardware backends integrate without touching core evaluation logic (the authors demonstrate integrating a Triton backend in fewer than 20 lines of code).
  - **Multi-Language Output Contract Adaptation**: CUDA and Pallas emit self-contained Python modules (bridged via PyTorch `cpp_extension` and JAX `pallas_call`, respectively) compiled dynamically via `exec`. Because AscendC lacks native Python bindings, the framework defines a structured multi-component output format (host code, tiling configuration, device code, and PyTorch wrapper) paired with glue tooling (`ascend_compile_pipeline.py`) that automatically scaffolds and builds the project directory.
- **Category-Aware One-Shot Prompting**: To mitigate pretraining data scarcity on low-resource platforms (AscendC/Pallas), replacing the generic `add` exemplar with an official representative operator from the same functional category injects category-specific hardware scheduling idioms (e.g., routing matrix multiplication to NPU Cube units versus general math to Vector units).

---

### Key Experimental Findings & Limitations

- **Experimental Hardware Matrix**: NVIDIA L20 GPU (Ada Lovelace, 59.35 FP16 TFLOPS, 48 GB HBM), Huawei Ascend 910B2 NPU (Da Vinci architecture, 400 FP16 TFLOPS, 64 GB HBM), and Google TPU v2-8 (180 FP16 TFLOPS, 64 GB HBM), evaluating 7 LLMs (32B–685B, covering both reasoning and non-reasoning models).
- **RQ1 Cross-Platform Overview (Default `add` One-Shot, Greedy $N=1$: CUDA / AscendC / Pallas)**:
  - **High difficulty across all platforms**: The top overall model, **Claude-Sonnet-4**, passes only **164 of 855** platform-task instances (CUDA Pass@1 47.0% / $SU_1@1$ 20.4%; AscendC 2.1% / 0.4%; Pallas 8.4% / 7.7%; $N=5$ sampling raises total passes to 200).
  - **Reasoning models lead on CUDA but collapse on low-resource platforms**: **DeepSeek-R1-0528** achieves the highest CUDA Pass@1 (**52.6%**) and $SU_1@1$ (**26.0%**), yet performs poorly on AscendC (1.4% / 0.0%) and finishes last on Pallas (2.8% / 1.4%), which the authors attribute to higher hallucination propensity compounding sparse low-resource corpus coverage. **Qwen3-235B (think)** (CUDA 44.2% / Pallas 7.4%) substantially beats its non-thinking counterpart (22.5% / 3.9%), while **Qwen2.5-Coder-32B** ranks last overall with only 63 passes.
- **Platform-Specific Error Anatomy**:
  - **CUDA**: High compilation rates (GPT-4o reaches 97.5%), shifting the bottleneck to **semantic correctness**—among compiled failures, 53.0% are numerical output mismatches, 16.1% shape mismatches, and 15.9% CUDA runtime errors.
  - **AscendC**: Immediate compilation collapse (best model DeepSeek-V3 reaches only 10.2% Comp@1), with **74.8%** of compiler errors containing `"no member named"` (e.g., fabricating `AscendC::Softmax`), exposing acute unfamiliarity with SIMD, tiling, and memory-queue APIs.
  - **Pallas**: Python syntax yields very high Comp@1 (up to 99.6%), deferring nearly all errors to runtime—most commonly `Unexpected Keyword Argument` (22.4%, API argument hallucination) and unsupported scalars during TPU lowering (`rank >= 1`, 5%).
- **RQ2 Category Variance & Speedup Mechanisms**:
  - Top-3 model mean Pass@1 on CUDA: Activation **88.9%**, Reduce **86.7%**, Broadcast **83.3%**, versus only **13.7%** on Convolution and **21.3%** on Full Architecture. On AscendC and Pallas, models score 0% across the board on Reduce, Matrix Multiply, and other complex categories, succeeding only on simple classes like Activation.
  - Observed speedups stem from three mechanisms: (1) measurement noise or reduced framework overhead on ultra-lightweight (~2µs) operators; (2) structural sparsity exploitation (diagonal matrix multiplication); and (3) multi-operator fusion (Pallas automatically fusing the final four ops of `gemm+max+minus+mean+gelu`).
- **RQ3 Substantial Gains from Category-Aware One-Shot (5-Category Subset: Activation / Loss / MatMul / Norm / Reduce)**:
  - **AscendC**: GPT-4o compilation rate surges by **+380%** relative and Pass@1 by **+160%** relative; Claude-Sonnet-4 Pass@1 rises **+133.3%** relative; MatMul climbs from 0% across all models to 23.5%–35.3% (though still 0% speedup). Reduce remains at 0% because the exemplar uses 2D tensors while test tasks include 3D tensors, exposing a **shape-generalization bottleneck**.
  - **Pallas**: Broad gains across all five categories, with relative Pass@1 increases exceeding **+133%–155.6%** (Qwen3-think jumps +80% absolute on Reduce), showing that concise high-level DSLs backed by compiler automation are far easier for LLMs to leverage than low-level AscendC.
- **Core Limitations & Boundaries**:
  1. **Loose numerical tolerances and unlocked clocks/caches**: Setting $atol = rtol = 10^{-2}$ accommodates low-precision variants but can mask subtle FP32 numerical bugs; on 2µs micro-operators, the authors explicitly note that measurement noise can produce spurious speedups.
  2. **Single/few-shot sampling against static PyTorch Eager only**: Excludes multi-turn compiler-feedback repair loops and does not benchmark against vendor-optimized fused libraries (e.g., CANN/XLA) or hardware Speed-of-Light (SOL) ceilings.
  3. **Manual, shape-agnostic exemplars**: Category-aware prompting was validated on only five categories with clean exemplars and still fails across tensor ranks (2D→3D).

---

## 2. Evaluation & Verification Mechanisms

- **Three-Stage Funnel Metrics ($k=1$ greedy / $k=5$ stochastic sampling at $T=0.2, p=0.95$)**:
  1. **`Compilation@k`**: Whether the generated code passes the target platform's compilation pipeline cleanly (C/C++-style CUDA and AscendC catch errors at compile time, whereas Python-embedded Pallas defers many API hallucinations to runtime).
  2. **`Pass@k`**: Functional correctness. $N=5$ random input sets are fed to both the generated and reference modules, checking element-wise $|output_{llm} - output_{ref}| < atol + rtol \cdot |output_{ref}|$ with $atol = 10^{-2}$ and $rtol = 10^{-2}$ (the authors report reproducing consistency between 5 and 100 test trials on AscendC and Pallas as well; the wide tolerance accommodates BF16/FP8 low-precision optimizations).
  3. **`SpeedUp_α@k`**: Fraction of tasks where at least one sample is functionally correct and achieves $\ge \alpha\times$ speedup over the reference baseline (isomorphic to `fast_p@k`; main tables report $\alpha = 1$).
- **Cross-Platform Timing & Baseline Standardization**:
  - Because `torch.compile`/TorchDynamo behaves inconsistently across hardware platforms, **baselines are uniformly locked to PyTorch Eager mode** on every platform for comparability.
  - CUDA and AscendC time kernels via hardware-synchronized events (`torch.cuda.Event` / `torch_npu` sync events). Because Pallas lacked equivalent event APIs at the time of evaluation, Pallas runtimes are measured via profiling utilities, verified for low variance across repeated time windows on the same host.
- **Post-Paper AST Anti-Cheating Audit (Merged 2026-05, `utils/cheating_detection.py`)**:
  - While the initial paper lacked automated anti-cheating checks, the repository subsequently added a Python `ast`-based allowlist/blocklist static auditor: it permits only `ALLOWED_TORCH_FUNCS` (tensor allocation helpers such as `empty`, `zeros`, `ones`, `arange`) and `ALLOWED_TENSOR_METHODS` (shape, metadata, and layout helpers such as `view`, `reshape`, `contiguous`, `data_ptr`), while explicitly forbidding `FORBIDDEN_TENSOR_METHODS` (`matmul`, `sum`, `relu`, `conv2d`, `softmax`, etc.) and `FORBIDDEN_NN_MODULES`. This blocks "wrapper cheating" where generated code silently delegates computation to high-level PyTorch operators, logging an `anti-hack detection` field in per-task evaluation JSON reports.

---

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Fine-Grained Capability Slicing to Prevent Masking**: Empirical results prove that coarse difficulty buckets (e.g., `KernelBench` L1) conflate 88.9% pass rates with 13.7% pass rates. Judges auditing benchmark coverage and discrimination should mandate **functional-semantic slice reporting** so easy subcategories cannot conceal 0% blind spots on hard ones.
- **Spurious-Speedup Audits on Ultra-Short Workloads**: The authors' admission that slight speedups on 2µs activation ops can stem from timing jitter or framework dispatch noise highlights why Judges must enforce minimum workload durations or significance margins (e.g., >1.10×) before crediting performance improvements.
- **Reusable AST Allowlist/Blocklist Auditing**: The pattern in `cheating_detection.py`—allowing only memory allocation and view/layout operations while prohibiting high-level compute primitives—is directly reusable for any coding benchmark requiring hand-written low-level implementations rather than library wrappers.
- **Accounting for Compile-Time vs. Runtime Error Migration**: C++-based targets trap API hallucinations in `Compilation@k`, while Python DSLs defer identical bugs to `Pass@k`. Cross-language benchmarks must never treat compilation rate alone as a fair cross-platform comparison axis.

### Broader Implications for Closed Loops & Calibration

- **High-Abstraction DSLs Amplify Agent Optimization Leverage**: Comparing Category-Aware One-Shot lift across AscendC and Pallas demonstrates that when the target language operates at a higher abstraction level and delegates low-level scheduling to the compiler, minimal domain exemplars yield >130% relative gains across every category. Auto-Research systems targeting systems optimization should prioritize agent-friendly, cleanly constrained mid-to-high-level DSLs or intermediate representations.

---

## 4. Primary Sources & Provenance

- Original survey collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 3)
- Paper (arXiv 2025): [MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation (arXiv:2507.17773)](https://arxiv.org/abs/2507.17773)
- Official code repository: [wzzll123/MultiKernelBench](https://github.com/wzzll123/MultiKernelBench) (including `utils/cheating_detection.py` and subsequent multi-hardware extensions)
