---
title: 'TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators'
short_name: TritonBench
year: 2025
authors: "Jianling Li, Shangzhan Li, Zhenye Gao, Qi Shi, Yuxuan Li, Zefan Wang, Jiacheng Huang, Haojie Wang, Jianrong Wang, Xu Han, Zhiyuan Liu, Maosong Sun (Tsinghua University; Tianjin University; Harbin Institute of Technology; HKUST (Guangzhou))"
tags:
- Difficulty & Anti-Saturation
- Ground Truth & Reference Solutions
category: 09-infra-benchmark
one_liner: Dual-channel benchmark pairing 184 real GitHub Triton kernels with 166 PyTorch-aligned operators to cover high-frequency and long-tail workloads.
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

## 2. Task, Environment & Data Construction

- **TritonBench-G Three-Stage Construction Pipeline (Filtering → Manual Refinement → Spec & Test Generation)**:
  1. **High-Quality Source Screening**: Crawled 95 Triton GitHub repositories with >100 stars (845 Python files) and applied a strict Filtering Prompt (extracting `@triton.jit` kernels with their wrappers while discarding third-party custom decorators and false positives nested inside function bodies or string literals) to retain 250 candidate files.
  2. **Deep Manual Refactoring & Deduplication**: Manually completed missing dependencies, split multi-operator files, authored Python wrappers for standalone kernels, debugged each operator individually, and deduplicated via **CodeBertScore** to finalize **184 self-contained executable operators**.
  3. **Two-Dimensional Difficulty Rubric & Dual-Expert Verification**: Scored each operator from 1 to 5 using a Difficulty Prompt across **memory-layout complexity** (tiling, transposes, address alignment, cache utilization, global memory transactions) and **compute-scheduling complexity** (instruction-level parallelism, compute–memory pipelining, thread-block layout, inter-thread communication, branch divergence), taking the ceiling of the mean (`d1`–`d5`) and verifying with two domain experts. Structural metrics scale monotonically across `d1`–`d5` (lines of code 26 → 250, tokens 369 → 4,581, plus parameter count).
- **TritonBench-T Frequency-Stratified & Valid-Composition Pipeline**:
  1. Filtered PyTorch v2.6.0 operators requiring GPU interaction and split them into high-frequency (`common`) and low-frequency (`uncommon`) pools using real-code frequency in **The Stack v2** (45% threshold), sampling **40 operators** from each stratum.
  2. Constructed type- and shape-compatible fused chains across `common+common`, `common+uncommon`, and `uncommon+uncommon` pairs to obtain **166 operators**, reusing official PyTorch documentation to assemble specifications at low manual cost.
- **Anti-Leakage Isolation**: Applied CodeBertScore systematically to strip samples highly similar to TritonBench-G from the accompanying 8k training/retrieval corpus.

---

## 3. Takeaways for Benchmark Construction (Builder)

- **Dual-Channel Complementary Sampling (Organic Mining + Distribution Gap-Filling)**: Mining real repositories (Channel G) secures industrial fidelity but suffers from long-tail sparsity; frequency-stratified programmatic composition (Channel T) systematically fills rare and fused-operator blind spots. Pairing both channels offers a general blueprint for balancing realism against uniform coverage.
- **Domain-Semantic Difficulty Rubrics with Structural Monotonicity Checks**: Drive LLM pre-scoring with explicit, domain-grounded complexity axes (memory layout + compute scheduling), calibrate with human experts, and verify rubric validity by checking monotonic scaling against objective code-structure statistics (LOC, parameters, operator count).
- **Compiler-Synthesized Corpora Paired with Semantic Deduplication**: Use domain compilers (such as Ninetoothed) to mass-produce syntactically and semantically valid training/retrieval data, then enforce bidirectional CodeBertScore deduplication to guarantee zero train/RAG-to-test leakage.

### Extended Implications for Closed Loops & Evolution

- **Cross-Source RAG Negative Transfer**: The TritonBench-T results show that when a retrieval bank is out-of-distribution relative to target tasks, one-shot exemplars inject `Name&Ref` and `Syntax` hallucinations that degrade even frontier reasoning models (DeepSeek-R1 drops 7.23%). In Auto-Research loops, Experience Retrieval must use distribution- and category-matched routing rather than indiscriminate global BM25 recall.

---

## 4. Primary Sources & Provenance

- Collection index: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Entry 2)
- Paper (ACL 2025 Findings): [TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators (arXiv:2502.14752)](https://arxiv.org/abs/2502.14752)
- Official repository: [thunlp/TritonBench](https://github.com/thunlp/TritonBench)
- Official dataset collection: [HuggingFace TritonBench Collection](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)
