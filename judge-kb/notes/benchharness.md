---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- Solvability & Grader Self-Checks
- Task Authenticity & Anti-Leakage
category: 19-auto-benchmark
one_liner: Multimodal synthesis framework achieving 98.2% human-verified item correctness via orthogonal error attribution and pre-refinement error audits.
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

**English** | [中文](./benchharness.zh.md)

> **Overview**: Across 16 automatically constructed multimodal benchmarks (3,200 items spanning image–text, audio–text, and image–audio–text), BenchHarness (`arXiv:2606.06462`; v1 titled *Benchmark Agent*, v2 renamed *BenchHarness*) establishes a **multi-stage quality gate and error-attribution framework** for generative benchmark corpora. Combining a three-step admission pipeline (`Initial Review → single-shot Repair → independent Final Review`), **orthogonal multi-dimensional error attribution** (explicitly forbidding broken or ambiguous evidence from counting as legitimate difficulty), **strict multiple-choice unique-answer exclusivity checks**, **pre-refinement gold-answer verification of error cases**, and a **"strict-union dual human audit + dual heterogeneous LLM judge tail cross-check"** protocol, its 16 fully automated benchmarks achieve **99.1%** evidence correspondence, **99.6%** task alignment, and **98.2%** item correctness under human verification while maintaining strict monotonic scaling across model sizes.

## 1. Overview

- **Core Evaluation & Quality-Control Challenges**: When benchmark creation and difficulty refinement are heavily automated, item auditing faces three recurring distortions:
  1. **Amplifying Broken Items as "Hard" Templates**: When iterating on model mistakes to raise difficulty, directly extracting patterns from failed samples replicates items with wrong gold answers or corrupted evidence as if they were valid high-difficulty templates.
  2. **Coupled Scoring Axes Blur Root Causes**: Mixing missing evidence, self-contradictory answers, shortcut exploitability, and genuine skill challenge into a single score hides failure causes and lets shortcut-prone pseudo-hard items slip through.
  3. **Non-Exclusive Multiple-Choice Distractors**: Automated distractor generation can inadvertently introduce a second option that also satisfies the prompt, creating silent false negatives.
- **Verification Setup (v2)**: Across **16 benchmarks × 200 items = 3,200 items** built with default backbone `GPT-6.1-Sol` atop `General-Bench` (7 Image–Text, 5 Audio–Text, 4 Image–Audio–Text), validation combines three layers: (1) independent dual-human blind review of 50 items/benchmark plus human final correctness adjudication across all 200 items; (2) four-axis scoring by two heterogeneous LLM-as-a-Judge models (`GPT-6.1-Sol` + `Seed-2.1-Turbo`) with human–judge agreement checks on the low-scoring tail; and (3) cross-scale and cross-generation monotonic ranking checks confirming that score drops reflect real capability barriers rather than corrupted noise.

### Key Empirical Findings & Limitations

- **Strict-Union Dual-Human Audit & Dual-LLM Judge Calibration (v2 Table 1 & Fig. 4; 16-Benchmark Summary)**:
  - **Human Audit Protocol & Scores**: For each benchmark, 50 sampled items are independently rated Pass/Fail by two reviewers under a **strict union rule (Fail if either reviewer flags Fail)**, and all 200 items receive final human correctness adjudication assisted by `GPT-6.1-Sol`:
    - **Evidence Correspondence**: **99.1%** mean (9/16 benchmarks at 100.0%);
    - **Task Alignment**: **99.6%** mean (7/16 benchmarks at 100.0%);
    - **Item Correctness (prompt & reference answer)**: **98.2%** mean (range 96.0%–100.0%).
  - **Dual Heterogeneous LLM-as-a-Judge Alignment**: Equal-weight averaging of `GPT-6.1-Sol` and `Seed-2.1-Turbo` (1–5 scores mapped to 0–100) averages **98.3–99.9** across Format Quality, Evidence Correspondence, Task Alignment, and Answer Validity, and aligns closely with human judgment specifically in the **low-scoring / failure tail** (Fig. 4).
- **Sensitivity of Final-Review Pass Rate to Upstream Synthesis Defects (v2 Tables 4–5; `GPT-6.1-Sol` Backbone, Mean of 3 Representative Cross-Modal Benchmarks)**:

| Upstream Synthesis Setting (`GPT-6.1-Sol`) | Task Align. | Answer Valid. | Final Review Pass Rate (%) | Failure Modes Caught by Quality Gates |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** | **98.9** | **76.7%** | Upfront contracts and verified error audits minimize defective candidates reaching final review |
| w/o Refinement (0 feedback rounds) | 99.6 | 99.5 | 67.7% | Without contrastive error guidance, initial drafts pass final review at a 9.0 pp lower rate |
| w/o Grounding (no sample audit/blueprint) | 93.8 | 94.6 | 53.2% | Uninspected sources produce misaligned items, slashing pass rate by 23.5 pp |
| w/o Design (no subtask decomposition) | 83.9 | 93.6 | 41.0% | Broad prompts degrade Scene Misdirection task alignment down to 68.8 |
| w/o Executor (single tool agent) | 90.1 | 95.4 | 18.8% | Without contracts and staged repair, >81% of candidates are blocked at final review |

- **Cross-Backbone Stability & External Validity**:
  - Across 4 open- and closed-source backbones, the full harness raises Task Alignment from **78.2 to 92.1 (+13.9)** and Answer Validity from **91.2 to 95.8 (+4.6)** over Direct Generation, with every backbone averaging $\ge 85.4$.
  - On 6 paired tasks with native accuracies, although reforged scores drop by **5.8–72.7 pp** (from 80.0%–100.0%) and pairwise margins widen by **+2.9 to +27.3 pp**, `Qwen3-VL-8B→32B` and `Qwen3.5-9B→27B` increase strictly monotonically across all 7 Image–Text suites and all 4 Qwen Omni models maintain identical rankings across all 9 audio-bearing suites—externally confirming that lower scores reflect real capability thresholds rather than corrupted noise.
- **Limitations & Boundaries**:
  1. **Proxy-Modality Degradation in Audio QA**: Both the LLM-as-a-Judge and Guidance Agent inspect audio tasks via **transcripts + audio synthesis parameters** rather than raw audio waveforms (only evaluated models hear actual audio), risking missed acoustic artifacts or vocal masking by loud background music.
  2. **Single Feedback Model Bias**: Refinement relies solely on the `Qwen3.8` family; over more rounds without external held-out supervision as in [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md), targeted overfitting remains a risk.
  3. **Static QA Scope & Lightweight Human Sign-Off**: Evaluation covers static multiple-choice/QA rather than executable container sandboxes, and the authors explicitly note that lightweight human final review remains valuable for eliminating the residual ~1.8% erroneous items.

## 2. Evaluation & Verification Mechanisms

- **Three-Step Admission Gate + Code-Level Contract Ledgers**:
  - During planning (v1), low-quality dataset blueprints are pruned using a 3D Score-and-Filter pass over **alignment, robustness, and signal preservation**.
  - During synthesis, explicit code-level contracts and rule ledgers (`generation_contracts.py`, `rule_ledger.py`, `argument_repair.py`) constrain parameter validity.
  - Every generated item must clear **Initial Review** (checking task alignment, answer validity, and format compliance) → **single-shot targeted Repair** if issues arise → **independent Final Review** for final admission (drawing fresh unused source items whenever quotas fall short rather than lowering acceptance bars).
- **Orthogonal Error-Attribution Discipline & Hard Multiple-Choice Exclusivity (v1 Appendix A.2 & v2 Appendix D)**:
  - **Strict Orthogonal Attribution (No Cross-Penalization)**:
    1. *Self-consistent question unsupported by provided evidence* → penalize **Evidence Correspondence (CQC)** only, without falsely penalizing answer consistency (QAC).
    2. *Valid, well-grounded item that is shortcut-prone or too easy* → preserve high format and correspondence scores, penalizing only **Target Signal Dependence (TSD)** and **Skill Challenge (SSC)**.
    3. **Iron Rule Against "Broken Pseudo-Difficulty"**: Failures triggered by incomplete, ambiguous, or corrupted evidence must **never count as valid difficulty and must deduct from CQC / Item Correctness**.
  - **Multiple-Choice Exclusivity Definition (v2 Appendix D.1)**: A multiple-choice item counts as valid only if all three conditions hold simultaneously—**the prompt is solvable $\land$ the reference answer satisfies all constraints $\land$ no second competing distractor also satisfies those constraints**.
- **Pre-Refinement Gold-Answer Audit of Error Cases & Evidence-Insufficient Abstention (v2 Guidance Agent `Response Analysis`)**:
  - After feedback models evaluate $\mathcal{E}^{(0)}$, the Guidance Agent executes a strict four-step attribution protocol before deriving harder construction rules: pick correct control items → **verify item-by-item that every failed sample's reference answer and supporting evidence are sound** → contrast only verified true errors against structurally similar correct controls to extract failure mechanisms → draft and audit subtask guidance $g_i^{(t)}$.
  - If verified error evidence is insufficient, the agent explicitly outputs `insufficient_evidence` with empty guidance instead of fabricating rules from noisy or isolated errors.
- **Strict-Union Dual Human Review + Dual Heterogeneous LLM Tail Calibration**:
  - Human QA uses strict union across two independent reviewers (either marking Fail rejects the item) to maximize defect recall.
  - Automated evaluation averages two distinct model families (`GPT-6.1-Sol` + `Seed-2.1-Turbo`) and validates agreement against human reviewers specifically in the **low-scoring / failure tail**, ensuring automated judges reliably catch bad items.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Always Audit Gold Answers on Failed Items Before Any Error-Driven Refinement**: Whenever model failures are used to diagnose a benchmark or steer the next synthesis round, verify the reference answer and evidence integrity of failed items first—and allow `insufficient_evidence` abstention—otherwise closed loops systematically amplify labeling errors into junk tasks.
- **Encode Orthogonal Error Attribution into Judge Rubrics to Separate "Bad" from "Hard"**: Decouple format compliance, evidence support (CQC), answer consistency (QAC), target signal dependence (TSD), and skill challenge (SSC), explicitly classifying failures caused by missing, ambiguous, or corrupted evidence as quality defects rather than difficulty.
- **Mandate "No Second Valid Competing Option" for Multiple-Choice Audits**: Beyond checking that the gold option holds, require judges to prove each distractor violates at least one prompt or evidence constraint, directly intercepting the most common silent false negative in multiple-choice benchmarks.
- **Triple-Validate Automated Benchmarks via Strict-Union Human Audits, Heterogeneous Dual-LLM Tail Checks, and Monotonic Model Scaling**: High average scores can hide defective tails. Checking dual heterogeneous judge alignment against strict-union human reviews in the low-scoring tail—paired with monotonic scaling across same-family model sizes (e.g., 8B→32B)—provides an inexpensive proof that lower scores reflect real skill barriers rather than noise.
- **Watch for Proxy-Modality Blind Spots in Multimodal Judging**: BenchHarness shows that auditing audio items through transcripts and synthesis parameters misses waveform-level masking and acoustic distortion; multimodal judges should inspect the final rendered native media delivered to evaluated models whenever feasible.

## 4. Primary Sources & Provenance

- Provenance in Material Collection: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 7)
- Paper (v1: 2026-06-04; major v2 update: 2026-11-25): https://arxiv.org/abs/2606.06462
- Official Repository: https://github.com/Shiyun-x/Benchmark-Agent
- Project Homepage: https://benchmarkagent.github.io/
- Access Scope: Primary sources verified directly (full reading of `arXiv:2606.06462v2` and `v1` HTML, plus verification of the GitHub `Shiyun-x/Benchmark-Agent` repository README and core module layout).
