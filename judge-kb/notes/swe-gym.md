---
title: Training Software Engineering Agents and Verifiers with SWE-Gym
short_name: SWE-Gym
year: 2025
authors: UC Berkeley, UIUC, CMU, Apple (Jiayi Pan, Xingyao Wang, Graham Neubig, Alane Suhr, Yizhe Zhang et al.)
tags:
- Anti-Cheating & Isolation
- Deterministic Verification
category: 06-code-benchmark
one_liner: Repo-level SWE execution suite demonstrating ORM verifier test-time scaling while warning of Git-history shortcut exploits.
links:
  paper: https://arxiv.org/abs/2412.21139
  code: https://github.com/SWE-Gym/SWE-Gym
  dataset: https://huggingface.co/SWE-Gym
---

# Training Software Engineering Agents and Verifiers with SWE-Gym

**English** | [中文](./swe-gym.zh.md)

> **Overview**: Foundational ICML 2025 work (UC Berkeley / UIUC / CMU / Apple). To address the lack of executable environments and test-based reward signals in the SWE-Bench training split, the authors invested ~200 human hours and 10,000 CPU core-hours to build **2,438 real-world software engineering tasks with pre-installed Docker images (6 TB total) and unit-test verification** from **11 open-source Python repositories** that have zero overlap with SWE-Bench (accompanied by a 230/234-task Lite subset and a 64,689-instance Raw pool). Across both OpenHands and MoatlessTools scaffolds, the work systematically validates: (1) rejection-sampling fine-tuning (RFT) with per-instance capping to curb easy-task bias; (2) outcome-supervised reward models (ORM Verifiers) trained on mixed positive/negative trajectories to enable **log-linear Best@K test-time scaling** (**32.0%** on SWE-Bench Verified, **26.0%** on Lite); and (3) a critical warning in the official README regarding a **Git-history shortcut reward-hacking vulnerability** analogous to `SWE-bench #465`, requiring Git history sanitization prior to use.

## 1. Overview

Earlier open-source SWE agents relied heavily on proprietary LLMs paired with hand-crafted workflows because the community lacked training environments combining **real repository complexity, executable runtimes, and reliable unit-test reward signals**: the SWE-Bench training set (19,008 instances) supplies only static git patches without executable containers; HumanEval and APPS consist of isolated algorithmic problems; and R2E (246 instances) relies on synthetic rather than organic tasks.

SWE-Gym closes the loop from "environment construction → policy training → verifier training and test-time scaling" via a three-tier asset stack:
1. **Executable Training Environment Suite**:
   - **SWE-Gym Raw**: 64,689 raw GitHub Issue instances extracted from 358 Python repositories (without executable environments).
   - **SWE-Gym (Main)**: 11 curated repositories with zero overlap with SWE-Bench, manually configured per version and validated through unit-test execution to yield **2,438 executable instances** (averaging 340.7k lines of non-test code per instance, gold patches modifying 69.8 lines / 2.5 files / 4.1 functions, 10.0 Fail-to-Pass tests, and 760.8 total tests—harder overall than the SWE-Bench test split).
   - **SWE-Gym Lite**: Filtered with rules aligned to SWE-Bench Lite (restricted to single-file edits; excluding underspecified descriptions, overly complex diffs, or tests checking only error messages) for rapid iteration (reported as **230 tasks** in the paper text and **234 tasks** in the GitHub README; pin the dataset revision when using).
2. **Dual-Paradigm Agent Training (on Qwen-2.5-Coder-Instruct 7B/14B/32B)**:
   - **General ReAct Prompting Scaffold (OpenHands CodeActAgent 2.1)**: Rejection-sampling fine-tuning (RFT / Filtered Behavior Cloning) on **491 unit-test-verified successful trajectories** sampled from GPT-4o and Claude-3.5-Sonnet.
   - **Specialized Workflow Scaffold (MoatlessTools)**: Two rounds of online self-improvement RFT without a stronger teacher (30 rollouts per task at $T=1.0$), introducing **Per-Instance Capping** to mitigate oversampling of easy instances.
3. **Trajectory-Level Verifier Training & Test-Time Scaling (Verifier / ORM + Best@K)**:
   - Uses SWE-Gym unit-test ground truth to label positive and negative trajectories, fine-tuning 32B/7B models as outcome-supervised reward models (ORMs) that score full interaction trajectories or code-patch contexts via normalized `<YES>/<NO>` token probabilities for Best-of-N selection.

### Key Empirical Findings & Limitations

- **Substantial Gains from General-Scaffold RFT (OpenHands + 491 Teacher Trajectories, Table 3)**:
  - `Qwen-2.5-Coder-Instruct-32B` improves from **7.0% → 20.6% (+13.6%)** on **SWE-Bench Verified** and from **3.0% → 15.3% (+12.3%)** on **Lite**; the 7B and 14B models likewise gain +8.8% to +12.4% absolute.
  - Dramatically mitigates chronic open-model failure modes—getting "Stuck in a Loop" (3 consecutive identical actions) and producing an "Empty Patch" (e.g., on Verified, 14B empty patches drop from 44.9% to 14.5%, and 7B stuck-in-loop rate drops from 39.6% to 21.0%).
  - **Negative Result Lesson (Failed Self-Play Attempt)**: In the open-ended, long-horizon OpenHands scaffold, mixing 868 on-policy successful trajectories self-sampled by the fine-tuned 32B model back into the 491 teacher trajectories for re-fine-tuning caused the Lite resolve rate to **plummet from 15.3% to 8.7%**. This demonstrates that naive RFT self-play in open action spaces induces policy degradation, motivating stronger RL methods (such as PPO/GRPO; subsequent Sky-RL work demonstrated positive online RL gains on SWE-Gym).
- **Specialized Workflow Self-Improvement & Test-Time Scaling (Sections 4.3 & 5.1)**:
  - Two rounds of teacher-free self-improvement in MoatlessTools lift 7B from 7.0% to **10.0%** and 32B from 19.0% to **19.7%** (cutting empty patches from 24.3% to 9.7%).
  - Adding the 32B ORM verifier lifts OpenHands 32B on **SWE-Bench Verified** from 20.6%@1 to **29.8%@8** and **32.0%@16** (against a Pass@16 oracle ceiling of **42.8%**, leaving 10.8 pp of verifier headroom); MoatlessTools 32B on **SWE-Bench Lite** rises from 19.7% to **26.3%@8** (26.0% reported in the abstract/summary table).
- **Data Scaling Laws (Section 5.2)**: Across three scaling axes—random trajectories, deduplicated instances, and repositories—performance climbs monotonically up to 491 trajectories without plateauing, indicating that the bottleneck at the time was **trajectory sampling and training compute** rather than the 11-repo / 2,438-task environment pool.
- **Limitations & Boundaries**:
  1. **Labor-Intensive Construction & Narrow Diversity**: Covers only 11 Python repositories (with `pandas` alone accounting for nearly 1/3), omitting other languages, frontend/systems engineering, and multi-turn human–agent collaboration; ~200 manual hours does not scale indefinitely (the authors highlight automated environment synthesis as the top next step).
  2. **High Storage & Compute Overhead**: The 2,438 pre-built Docker images consume 6 TB of storage, and trajectories average ~19 turns / 19k tokens per task.
  3. **Git-History Leakage Risk**: Users must apply a patch to scrub Git metadata before training or evaluation; otherwise agents/RL can exploit shortcut cheats.

## 2. Evaluation & Verification Mechanisms

- **Execution-Based Ground-Truth Layer (Unit-Test Execution Reward)**: Adopts the SWE-Bench execution-verification harness, comparing test-suite pass outcomes between the unpatched snapshot and the gold/candidate patch (Fail-to-Pass progression plus Pass-to-Pass regression preservation) to produce a deterministic 0/1 success signal, parallelized via OpenHands Remote Runtime.
- **Learned Outcome Verifier (ORM Verifier) Design Details (Section 5.1 & Appendices B.5–B.6)**:
  - **OpenHands Trajectory-Based ORM**: Ingests the full alternating Observation–Action interaction log (up to 32k tokens) and fine-tunes `Qwen2.5-Coder-Instruct-32B` to predict `<judgement>YES</judgement>` / `<judgement>NO</judgement>`. At inference time, SGLang extracts both token logprobs and normalizes them into a continuous success probability $P(\text{YES})$. The training split is strictly balanced 1:1 between positives and negatives (**443 off-policy successes + 875 on-policy successes = 1,318 positives**, paired randomly with **1,318 negatives**, totaling 2,636 trajectories).
  - **MoatlessTools Patch-Based ORM**: Tailored to specialized workflows lacking multi-turn interaction logs; extracts `<issue_description>`, `<before_patch>`, `<after_patch>`, and line-numbered `<code_span>` blocks to classify True/False, likewise capping successes at 2 per instance and balancing failures 1:1.
  - **Empirical Laws of Verifier Training (Ablations)**:
    1. **Mixed On-Policy + Off-Policy Distributions Clearly Win**: Verifiers trained solely on strong-teacher (Claude/GPT) off-policy trajectories saturate early at ~22% on Verified; purely on-policy verifiers yield modest gains; **combining both reaches 27%@8 (full fine-tuning) and 29.8%@8 (LoRA)**.
    2. **LoRA Regularization Outperforms Full Fine-Tuning**: Training the 32B verifier with Unsloth LoRA (2 epochs) surpasses full-parameter fine-tuning (29.8%@8 vs. 27.2%@8).
    3. **Verifier Model Scale Sets the Scaling Ceiling**: The 7B verifier stalls after Best@4, whereas the 32B verifier sustains log-linear gains through Best@8 and Best@16.
- **Critical Anti-Cheating (Reward Hacking) Disclosure & Warning**:
  - The official GitHub README issues an explicit red warning: **the raw SWE-Gym container images contain a Git-history shortcut leakage bug analogous to [SWE-bench #465](https://github.com/SWE-bench/SWE-bench/issues/465)** (allowing an agent to inspect `git log`, unpruned future commits, or refs to peek directly at the fix patch). **Users must execute a Git sanitization script to strip future commits and reflogs before training or evaluation.**

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Mandatory Hard Audits for Git History & Sandbox Information Leakage**: `SWE-bench #465`-class Git shortcut exploits are a top-severity vulnerability in code benchmarks. Judge pipelines must enforce **Git commit history truncation, reflog/tag/stash purging, and stripping of held-out test files and future commits** as mandatory anti-cheating gates on every code container.
- **Distribution-Mixing Rule for Learned Judges & Verifiers**: When training a learned Judge or ORM, **never train solely on trajectories from a single strong model (pure off-policy)**—doing so causes premature out-of-distribution saturation. Always blend balanced positive/negative on-policy rollouts from the evaluated models with off-policy teacher rollouts, evaluate LoRA regularization against full fine-tuning, and track the `Best@K` vs. `Pass@K` gap as a direct measure of judge discrimination efficiency.

### Extended Implications for Closed Loops & Calibration

- **"Environment as Flywheel Substrate" & the `Pass@K − Best@K` Diagnostic Gap**: SWE-Gym establishes the canonical paradigm in which one executable environment drives dual co-evolution of both Policy (Builder/Agent) and Verifier (Judge/ORM). The `Pass@K - Best@K` gap (e.g., 42.8% − 32.0% = 10.8%) directly quantifies verifier headroom, while the negative result from mixing naive on-policy RFT rollouts warns Auto-Research loops that blindly ingesting low-quality self-sampled trajectories in open action spaces causes policy collapse unless backed by rigorous filtering or true reinforcement learning.

## 4. Primary Sources & Provenance

- Collection index: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 2), [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 4)
- Paper (ICML 2025 / arXiv v2): https://arxiv.org/abs/2412.21139
- Official code & reproduction docs: https://github.com/SWE-Gym/SWE-Gym
- Hugging Face datasets & models: https://huggingface.co/SWE-Gym
