---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (Nanjing University; Zhejiang University)
tags:
- Difficulty & Anti-Saturation
- Sandbox & Runtime
category: 09-infra-benchmark
one_liner: 'Heterogeneous hardware kernel benchmark across 14 fine-grained operator categories with a pluggable backend exposing wide inter-category difficulty variance.'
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

## 2. Task, Environment & Data Construction

- **Four-Stage Operator Taxonomy & Gap-Filling Pipeline**:
  1. **Legacy Reclassification**: Remap all 250 `KernelBench` tasks by computational pattern and deep-learning pipeline semantics.
  2. **Native Library Gap Audit**: Systematically audit PyTorch's native ATen CUDA kernel library to identify operators absent from existing categories as new-category candidates.
  3. **Expert Consensus Refinement**: Three kernel engineers with three years of experience reconcile and finalize category boundaries.
  4. **Low-Value Pruning**: Remove trivial categories with negligible performance significance (e.g., pure comparison operators).
- **Fine-Grained 14-Category, 285-Task Composition (Paper Release)**:
  - Retained & refined: Fusion (100), Full Architecture (50), Convolution (34), Matrix Multiply (17), Activation (15), Normalization (8), Loss (7), Math (6), Pooling (6), Reduce (5).
  - Three newly added categories + one expanded category: **Broadcast (10)**, **Resize (10)**, **Optimizer (5, e.g., `adam_update`, `sgd_momentum`)**, and **Index** expanded from 2 to **12 tasks** (e.g., `gather`, `scatter_update`). Every new reference implementation was manually reviewed and verified through compilation and execution.
- **Ongoing Repository Extensions (Verified Repo Extensions)**: Beyond the paper's 285 tasks and 3 platforms, the GitHub repository adds **15 Attention tasks (including MQA and GQA)** and expands backend support from 3 to **7 language/hardware combinations** (CUDA, Triton, Moore Threads MUSA, AscendC plus AscendC direct-launch `<<<>>>`, TileLang-Ascend, Pallas TPU, and Intel SYCL).

---

## 3. Takeaways for Benchmark Construction (Builder)

- **Pluggable Backend Registration Abstraction**: Encapsulating hardware/runtime details behind a minimal five-method interface (init / compile / correctness / timing / cleanup) with decorator registration cleanly decouples execution infrastructure from task suites and scoring—a strong blueprint for extensible AutoBench sandboxes.
- **Native-Library Gap-Audit Methodology**: The four-step pipeline (reclassify legacy suites → audit underlying native libraries like ATen for blind spots → prune low-value classes by expert consensus) transfers directly to any domain requiring balanced, comprehensive task taxonomies.
- **Rank/Shape-Aware Stratification**: The AscendC Reduce failure ("2D exemplar fails to generalize to 3D test tensors") warns Builders that multi-dimensional tensor or structured-input tasks should treat input rank and shape topology as explicit difficulty axes rather than grouping solely by operator name.

### Broader Implications for Closed Loops & Evolution

- **High-Abstraction DSLs Amplify Agent Optimization Leverage**: Comparing Category-Aware One-Shot lift across AscendC and Pallas demonstrates that when the target language operates at a higher abstraction level and delegates low-level scheduling to the compiler, minimal domain exemplars yield >130% relative gains across every category. Auto-Research systems targeting systems optimization should prioritize agent-friendly, cleanly constrained mid-to-high-level DSLs or intermediate representations.

---

## 4. Primary Sources & Provenance

- Original survey collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 3)
- Paper (arXiv 2025): [MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation (arXiv:2507.17773)](https://arxiv.org/abs/2507.17773)
- Official code repository: [wzzll123/MultiKernelBench](https://github.com/wzzll123/MultiKernelBench) (including `utils/cheating_detection.py` and subsequent multi-hardware extensions)
