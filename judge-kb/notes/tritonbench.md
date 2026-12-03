---
title: 'TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators'
short_name: TritonBench
year: 2025
authors: "Jianling Li, Shangzhan Li, Zhenye Gao, Qi Shi, Yuxuan Li, Zefan Wang, Jiacheng Huang, Haojie Wang, Jianrong Wang, Xu Han, Zhiyuan Liu, Maosong Sun (Tsinghua University; Tianjin University; Harbin Institute of Technology; HKUST (Guangzhou))"
tags:
- Performance & Anti-Saturation Metrics
- Deterministic Verification
category: 09-infra-benchmark
one_liner: Dual-channel Triton operator benchmark introducing multi-branch correctness checks and hardware-peak GPU Efficiency metrics.
links:
  paper: https://arxiv.org/abs/2502.14752
  code: https://github.com/thunlp/TritonBench
  dataset: https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a
---

# TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators

**English** | [中文](./tritonbench.zh.md)

> **Overview**: Published at ACL 2025 Findings (Tsinghua University, Tianjin University, Harbin Institute of Technology, and HKUST (Guangzhou)), TritonBench is the first systematic benchmark evaluating LLM generation of **Triton DSL GPU operators** (`@triton.jit` kernels paired with Python wrappers). To overcome single-source distribution bias, it pioneers a **dual-channel complementary architecture**: **TritonBench-G** (**184 real-world operators** manually curated and debugged from >100-star GitHub repositories, skewed toward high-frequency core kernels) and **TritonBench-T** (**166 PyTorch v2.6.0-aligned operators** frequency-stratified from The Stack v2 and validly composed to cover long-tail and fused kernels). Beyond standard functional correctness, the evaluation distinguishes **Call Accuracy (Call Acc)** from **Execution Accuracy (Exec Acc)** and computes **GPU Efficiency** (utilization of theoretical hardware peak) using HPC-expert-annotated byte/FLOP formulas and tensor-size sweeps via `triton.testing.do_bench`.

---

## 1. Overview

- **Research Motivation**: Triton's block-based Pythonic abstraction has been widely adopted by major frameworks such as vLLM, LightLLM, Liger-Kernel, and Unsloth, yet developers still must reason carefully about pointer arithmetic, memory coalescing, and parallel scheduling. While general code LLMs approach human proficiency in standard Python, DSL scarcity and complex GPU parallel semantics leave Triton generation severely underexplored and unbenchmarked.
- **Dual-Channel Complementary Architecture (G + T)**:
  - **TritonBench-G (GitHub Real-World Channel, 184 tasks)**: Reflects real industrial demand, but concentrates heavily on a handful of hot operators (Attention 20.0%, MatMul 10.9%, LayerNorm 6.5%, SoftMax 3.8%) with high overall difficulty (`d3` 35.3%, `d4` 45.7%).
  - **TritonBench-T (PyTorch-Aligned Channel, 166 tasks)**: Targets long-tail operators underrepresented in public repos, aligns directly with PyTorch v2.6.0 interfaces and docs, yields a smoother difficulty profile (`d1` 13.3%, `d2` 22.3%, `d3` 32.5%, `d4` 29.5%, `d5` 2.4%), and explicitly probes operator-fusion potential via valid multi-operator chains.
- **Multi-Granularity Instructions & 8k Training/RAG Corpus**:
  - The repository supplies both Simple and Complex Alpaca-format prompts (`*_simp_alpac_v1.json` / `*_comp_alpac_v1.json`) and intentionally adopts detailed specifications far longer than HumanEval/MBPP (G-channel prompts average ~297–470 tokens) to mirror realistic engineering specs.
  - Accompanied by an **8k Triton corpus** for SFT and BM25 one-shot retrieval: 4,024 deduplicated GitHub-crawled examples (`train_crawl.json`, strictly deduplicated against the test set via CodeBertScore) plus 4,133 valid Triton programs synthesized automatically by the high-level compiler **Ninetoothed** (`train_synth.json`).

---

### Key Empirical Findings & Limitations

- **Evaluation Setup**: Single **NVIDIA A100** (`triton=3.1.0`, `torch>=2.5.1`) under both zero-shot and BM25 one-shot retrieval settings; small open code models (Qwen2.5-Coder-7B, DeepSeek-Coder-6.7B) are additionally evaluated after SFT on the 8k corpus (3 epochs, `lr=5e-5`).
- **TritonBench-G Main Results (Zero-shot / One-shot)**:
  - Untuned small code models completely fail (both Qwen2.5-Coder-7B and DeepSeek-Coder-6.7B score **0.00% / 0.00%** execution accuracy); SFT on the 8k corpus lifts them to 4.89% / 10.87% and 9.87% / 11.96%, respectively (with Qwen-sft reaching a 1.56× average speedup on its passing subset because those solved tasks are simpler).
  - Frontier reasoning models lead, yet absolute accuracy remains very low: **GPT-o1** achieves **14.23% / 23.91%** execution accuracy (SpeedUp 0.92× / 1.14×, GPU Eff 54.25% / 46.37%); **DeepSeek-R1** achieves **13.05% / 22.83%** (SpeedUp 1.11× / 1.22×); **Claude-3.5-Sonnet** reaches **9.79% / 19.57%** (one-shot SpeedUp 1.54×); and **GPT-4o** scores 10.33% / 16.84%.
  - One-shot retrieval yields roughly a **+10%** accuracy jump on G (concentrated in Attention/Softmax-heavy `d4` tasks), and Call Acc stays very close to Exec Acc, showing that once generated kernels compile and execute without runtime crashes, numerical mismatches are rare.
- **TritonBench-T Main Results (Zero-shot / One-shot)**:
  - Substantially easier than G: **DeepSeek-R1** leads zero-shot execution accuracy at **53.01%** (dropping to 45.78% under one-shot, though average SpeedUp climbs to **1.91×** primarily via multi-operator fusion reducing global memory traffic); **GPT-o1** scores **32.53% / 43.37%** (SpeedUp 1.21× / 1.10×); **Claude-3.5-Sonnet** scores 29.52% / 37.95%; and **GPT-4o** scores 36.75% / 32.53%.
  - **Cross-Source Retrieval Negative Transfer**: Because the retrieval corpus comes from GitHub while the T channel aligns with PyTorch, one-shot retrieval actually degrades accuracy on T for DeepSeek-R1 (-7.23%), GPT-4o, Qwen2.5-72B, and several other models. Error-taxonomy analysis confirms one-shot reduces `Run&Logc` failures while sharply increasing `Name&Ref` and `Syntax` errors caused by imperfectly matched exemplars.
- **Core Limitations & Boundaries**:
  1. **Single Hardware Target & Single DSL**: All measurements run exclusively on NVIDIA A100 and cover only the Triton DSL.
  2. **No Hardware-Level Anti-Cheating & Selection Bias**: SpeedUp and GPU Efficiency are averaged strictly over each model's own passing subset (the paper explicitly notes that the 7B SFT model's 1.56× SpeedUp reflects solving only simple kernels), creating survivorship bias across models; the harness also lacks isolated subprocess execution, clock locking, L2 cache flushing, and PyTorch-fallback anti-cheating checks.
  3. **Limited Multi-Operator Fusion Granularity**: Compared with `KernelBench` L3 or production inference engines, tasks cover only single operators and small PyTorch chains rather than full model- or system-level workloads.

---

## 2. Evaluation & Verification Mechanisms

- **Staged Serial Evaluation Pipeline (4-Step Repository Harness)**:
  1. **Code Similarity (Channel G Only)**: Computes **CodeBLEU** (equal 0.25 weights across N-gram, weighted N-gram, AST syntax, and dataflow) as an auxiliary similarity signal against the reference implementation.
  2. **Call Accuracy (`0_call_acc.py`)**: Checks whether generated Triton code compiles and executes cleanly without throwing exceptions.
  3. **Execution Accuracy (`1_exe_acc.py`)**: Generates random GPU test tensors via PyTorch and checks output equivalence against the reference operator across all test branches. **Key Design**: For operators with multiple control-flow branches, LLM-assisted and manually debugged test scripts explicitly cover every execution branch (Channel G averages **3.6 test branches per operator**, capped at ≤4 branches with each branch's output saved in a `test_case_n` dictionary for individual verification), preventing happy-path blind spots.
  4. **Performance & Hardware Efficiency (`2_efficiency.py`)**: Computed exclusively over functionally passing operators via two metrics:
     - **Relative Speedup**: $\text{SpeedUp}(gen) = t_{ref} / t_{gen}$.
     - **GPU Efficiency (Early Hardware-Peak Anchor, Appendix B)**: HPC experts manually annotate analytical formulas for **total memory bytes transferred (Bytes)** and **total floating-point operations (FLOPs)** as functions of input tensor dimensions for every Channel G operator. Using `triton.testing.do_bench`, warmup and repetition counts are increased dynamically until runtime variance stabilizes (often hundreds of thousands of runs) while sweeping **progressively larger tensor shapes**; measured throughput (GB/s and TFLOPS) is divided by NVIDIA A100 Tensor Core theoretical peak specs, and the **peak utilization** across the sweep is reported as the operator's GPU Efficiency score.
- **Benchmark Self-Audit on Reference Solutions**: The authors first scored all 184 human reference operators in Channel G with GPU Efficiency, revealing an average human efficiency of **43.0%** with **19.6%** of professional GitHub kernels falling below 10%—quantitatively exposing uneven quality in open-source reference code and motivating subsequent hardware-ceiling-anchored benchmarks.
- **Fine-Grained Error Attribution (16 Subtypes → 4 Categories)**: Classifies compiler and runtime exceptions across 16 error types grouped into `Syntax`, `Attr&Type`, `Name&Ref`, and `Run&Logc` (including `CompilationError` and output mismatch `ResultsError`) to diagnose failure shifts across prompting and retrieval settings.

---

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Enforce Multi-Branch Coverage in Unit Tests**: Never validate complex operators or tool interfaces on a single default happy path; mandate explicit control-flow branch coverage (with bounded branch budgets and keyed dictionary output verification) during automated test-suite audits.
- **Audit Reference Ground Truth Before Treating It as a Ceiling**: Run hardware-efficiency or quality diagnostics on human reference implementations before release (here uncovering 19.6% of references below 10% efficiency) so benchmarks do not treat weak references as an absolute optimum.
- **Guard Against Survivorship Bias in Conditional Performance Averages**: Averaging performance metrics strictly over each model's passing subset lets weaker models score artificially high speedups by solving only easy tasks (e.g., 7B SFT 1.56× vs. GPT-o1 1.14×). Judge audits must enforce zero-imputation for failures or full-set composite metrics (such as `fast_p` or SOL Score).
- **Use Multi-Scale Sweeps & Convergence-Based Timing Protocols**: Sweep increasing input tensor sizes to trace the saturation curve while dynamically extending warmup and repeat counts until latency stabilizes, avoiding launch-overhead distortion on tiny inputs.

### Extended Implications for Closed Loops & Calibration

- **Cross-Source RAG Negative Transfer**: The TritonBench-T results show that when a retrieval bank is out-of-distribution relative to target tasks, one-shot exemplars inject `Name&Ref` and `Syntax` hallucinations that degrade even frontier reasoning models (DeepSeek-R1 drops 7.23%). In Auto-Research loops, Experience Retrieval must use distribution- and category-matched routing rather than indiscriminate global BM25 recall.

---

## 4. Primary Sources & Provenance

- Collection index: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Entry 2)
- Paper (ACL 2025 Findings): [TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators (arXiv:2502.14752)](https://arxiv.org/abs/2502.14752)
- Official repository: [thunlp/TritonBench](https://github.com/thunlp/TritonBench)
- Official dataset collection: [HuggingFace TritonBench Collection](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)
