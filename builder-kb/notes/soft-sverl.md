---
title: 'Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards'
short_name: Soft-SVeRL (Cohere Labs)
year: 2026
authors: Cohere Labs & Cohere (Saurabh Dash, Pierre Clavier, John Dang, Matthias Galle, Marzieh Fadaee, Ahmet Üstün, Beyza Ermis)
tags:
- Ground Truth & Reference Solutions
category: 19-auto-benchmark
one_liner: "Replaces strict binary grading with offline atomic checklist soft rewards and stabilizes self-verified RL using a conservative replay buffer."
links:
  paper: https://arxiv.org/abs/2605.28561
  blog: https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27
  social: https://x.com/Cohere_Labs/status/2125269188172464243
---

# Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards

**English** | [中文](./soft-sverl.zh.md)

> **Overview**: Targeting "partially verifiable" instruction-following tasks that lack complete rule-based verifiers, Cohere Labs (Dash et al., May 2026) proposes using a strong reasoning model to **offline decompose natural-language instructions into frozen checklists of atomic necessary conditions** as a computable ground-truth representation, turning item-level satisfaction fractions into continuous soft rewards (Soft-RLVR). Across 56,339 instructions—without invoking any rule scripts during training—offline checklists paired with an external soft judge raise Command R7B on IFEval from **73.89%** to **85.00% (+11.1 pp)** while yielding positive transfer to out-of-domain math benchmarks (MATH500 90.20%, AIME 2024 40.00%), avoiding the forgetting suffered by strong-model SFT distillation. On the data and ground-truth construction side, the paper empirically decouples checklist quality from judge strength: holding a 20B judge fixed, upgrading checklist generation from a weak base model to DeepSeek-R1 adds **+7.34 pp**, and switching to ground-truth metadata constraints lifts performance further to **85.90%**. In the self-verified setting (Soft-SVeRL), it demonstrates how an immutable `Gold Buffer` paired with an asymmetric, high-confidence `Replay Buffer` protects ground-truth integrity.

## 1. Overview

- **Core Problem**: Realistic open and semi-open tasks often bundle multiple implicit or explicit constraints that cannot easily be covered by hand-crafted deterministic scripts as in coding or math. Falling back on SFT distillation from a stronger model risks noticeable forgetting on out-of-domain reasoning. This work instead decomposes each complex instruction offline into a structured, reusable atomic checklist, providing smooth, learnable supervision without handwritten rule verifiers.
- **Two Progressive Schemes**:
  1. **Soft-RLVR (Frozen Offline Checklist + External Soft Judge)**: A strong reasoning model offline decomposes each instruction into an importance-ordered set of atomic Yes/No necessary conditions $C(x)$ that stays frozen throughout training, yielding continuous soft rewards based on the fraction of satisfied items.
  2. **Soft-SVeRL (Policy Self-Verification + Dual-Buffer Data Anchoring)**: When no larger external model is used and the policy serves as its own verifier, an external `Gold Buffer` must anchor grading standards alongside conservatively filtered on-policy `Replay Buffer` samples and a mixed-vote penalty to prevent noisy pseudo-labels from corrupting the data distribution.

### Key Experimental Results & Limitations

- **Experimental Setup**: Base model `Command R7B` (post math/code SFT), trained on **56,339** instruction-following prompts from `Llama-Nemotron-Post-Training` RL using GRPO + DAPO asymmetric clipping ($\epsilon_{\text{low}}=0.1, \epsilon_{\text{high}}=0.2$, no KL penalty, batch size 256, group size 8, max length 16,384). **No rule-based verifier is called during training.** Evaluation uses IFEval (541 prompts, 25 deterministic rule constraint categories) plus OOD math benchmarks (MATH500, AIME 2024, AIME 2025).
- **Offline-Checklist RL Substantially Outperforms Strong-Model SFT Distillation (Table 1 & Appendix A.2, 500 steps)**:

| Training Scheme / Supervision Source | IFEval (%) | MATH500 (%) | AIME 2024 (%) | AIME 2025 (%) |
| :--- | :---: | :---: | :---: | :---: |
| No RL (initial Command R7B policy) | 73.89 | 87.60 | 35.67 | 27.33 |
| SFT (distilled from 6× larger GPT-OSS-120B) | 81.93 | 83.60 (-4.0) | 31.83 (-3.8) | — |
| **Soft-RLVR (R1 checklist + 20B judge, single sample)** | **84.20 (+10.3)** | 89.60 | 39.33 | 28.67 |
| **Soft-RLVR (R1 checklist + 120B judge, single sample)** | **85.00 (+11.1)** | **90.20** | **40.00** | 28.50 |
| Oracle Rule Verifier (upper-bound reference) | 88.92 | 87.80 | 36.83 | 28.00 |

- **RL vs. Distillation Finding**: A 20B soft judge with offline checklists beats 120B SFT distillation by **+2.3 pp** on IFEval while completely avoiding SFT's regressions on MATH500 (-4.0 pp) and AIME 2024 (-3.8 pp), delivering positive transfer instead.
- **Dominant Impact of Checklist Ground-Truth Quality (Section 6.1, step 200)**:
  - **Fixed 20B judge, varying checklist source**: initial 7B self-generated checklists **75.07%** → DeepSeek-R1 checklists **82.41% (+7.34 pp)** → ground-truth metadata constraint checklists **85.90%**.
  - **Fixed 120B judge, varying checklist source**: initial 7B self-generated checklists **80.97%** → DeepSeek-R1 checklists **84.00% (+3.03 pp)** → ground-truth metadata constraint checklists **86.58%** (approaching the rule Oracle's 87.20%).
  - **Control constraint**: Holding high-quality DeepSeek-R1 checklists fixed while using the frozen initial 7B policy as judge yields **73.83%** IFEval (virtually zero gain), proving that high-quality checklists still require a sufficiently reliable verifier.
- **Role of Dual-Buffer Anchoring in Self-Verification Stability (Section 4.1 & 6.2)**:
  - Naive self-verification without external anchoring collapses over 400 steps from **73.89% down to 55.1% (-18.8 pp)** on IFEval.
  - Adding an external `Gold Buffer`, mild penalty ($\lambda_p=0.1$), asymmetric conservative `Replay Buffer` ($\tau_+=0.75, \tau_-=0.375$), and $J=8$ vote sampling steadily lifts IFEval to **77.02%** within 100 steps (with On-Policy Replay contributing a consistent 75.56% → 76.27% gain).
- **Limitations & Boundaries**:
  1. **Single Model Scale and Rule-Mappable Domain**: Experiments focus on a 7B base model and instruction-following tasks mappable to explicit constraints, leaving highly subjective writing, long-horizon multi-turn collaboration, and larger scales untested.
  2. **Atomic Decomposability Assumption**: Assumes objectives can be factored into discrete, approximately independent Yes/No checks; holistic aesthetics, layout harmony, or cross-dimensional trade-offs (such as slide and web design in [EvalOpt](https://arxiv.org/abs/2612.02431)) hit an expressiveness ceiling.
  3. **Relaxation Bias from Uniform Averaging**: Assigning equal weight to every checklist item allows responses that miss a critical constraint to still collect high partial credit (e.g., omitting the author yet scoring 0.8).
  4. **Reliance on Stronger External Models and Gold Sets**: Offline checklists rely on a strong reasoning model (DeepSeek-R1), and self-verification still depends on an external `Gold` set for anchoring; moreover, 100-step self-verified performance (77.02%) remains well below the 84–85% reached by 500 steps with external judges.

## 2. Task, Environment & Data Construction

- **Frozen Offline Atomic Checklist Generation Pipeline**:
  - For each of the 56,339 raw instructions $x$, a strong reasoning model (`DeepSeek-R1-05-28`) is queried offline to decompose $x$ into an atomic Yes/No checklist $C(x) = \{c_1, \dots, c_K\}$ ordered by **descending importance**, typically containing **5–8 items**.
  - The generation prompt enforces a **minimal necessary set constraint**: extract only objective requirements strictly necessary to fulfill the instruction, explicitly forbidding unstated subjective criteria such as "vivid expression."
  - Checklists are generated once before training and **frozen throughout**, eliminating online decomposition overhead and rubric drift while aligning all candidate trajectories to a single static ground-truth contract.
- **Four Frequent Checklist Construction Defects (Appendix A.3.4)**:
  1. **Under-decomposition**: Bundling multiple independent constraints into a single item, obscuring attribution of localized errors.
  2. **Over-decomposition**: Splitting minor details into overly fine items, diluting hard core constraints under equal-weight averaging and inflating the relaxation gap $\Delta^* := \bar{S}^* - S^*$.
  3. **Spurious Criteria**: Injecting stylistic or extra requirements absent from the original instruction, distorting the task objective.
  4. **Omitted Constraints**: Leaving out core hard constraints so no amount of downstream compute can produce supervision for them.
- **Soft Reward Mapping and Partial-Credit Discounting**:
  - Given $J$ repeated binary judgments $d_{kj} \in \{0,1\}$ for checklist item $c_k$, compute the empirical pass rate $\hat{p}_k(x,y) = \frac{1}{J}\sum_{j=1}^J d_{kj}$ and thresholded decision $\rho_\phi(x,y,c_k) = \mathbf{1}[\hat{p}_k \ge \tau]$.
  - Standard soft reward averages satisfied items as $s_i = \frac{1}{K}\sum_{k=1}^K \rho_\phi(x,y,c_k)$. To curb inflated partial credit on incomplete outputs, Soft-SVeRL applies a discount factor $\beta$: $R_i = \mathbf{1}[s_i=1] + \beta s_i \mathbf{1}[s_i<1]$, balancing smooth signal with strict completeness.
- **Dual-Buffer Curation ("Static Gold Anchor + Conservative On-Policy Replay")**:
  - `Gold Buffer`: An offline-curated, frozen pool of externally labeled `(x, y, c, ℓ)` tuples anchoring objective grading standards and breaking correlated priors between policy and self-judge.
  - `Replay Buffer`: Samples on-policy trajectories with **asymmetric high-confidence filtering**—admitting only items with $\hat{p}_{ik} \ge \tau_+ = 0.75$ as positives and $\hat{p}_{ik} \le \tau_- = 0.375$ as negatives while discarding the ambiguous middle band to stop noisy pseudo-labels from poisoning the training distribution.

## 3. Takeaways for Benchmark Construction (Builder)

- **Generate and Freeze Offline Ground-Truth Checklists with the Strongest Reasoning Model**: Upgrading checklist generation alone from a weak base to DeepSeek-R1 adds **+7.34 pp**, and approaching true metadata constraints adds another **+3.49 pp**. When constructing atomic acceptance checklists for open or semi-open benchmark items, use top-tier reasoning models offline, order items by descending importance, cap item count tightly (e.g., 5–8), and freeze versions prior to release.
- **Codify Appendix A.3.4's Four Defect Modes as Ingestion QA Rules**: Before merging checklists into a benchmark dataset, inspect every item for under-decomposition, over-decomposition, spurious criteria, and omitted constraints—especially checking against the raw prompt for dropped hard constraints or over-fragmented trivia that dilutes core requirements.
- **Use Repeated-Vote Empirical Pass Rates $\hat{p}_k$ to Flag Ambiguous Items and Prompts**: Run $J$ independent grading samples (e.g., $J=3$ or $8$) on candidate checklist items; items that persistently fall into high-disagreement gray zones (such as $0.375 < \hat{p}_k < 0.75$) usually signal vague criteria or ambiguous prompts and can be routed straight back for rewriting.
- **Bootstrapped Data Loops Require an Immutable Gold Anchor and Asymmetric High-Confidence Admission**: Any synthetic or self-training loop that recycles model-generated data must retain a read-only external gold pool against distribution drift, apply strict asymmetric confidence thresholds to pseudo-labels, and discard uncertain gray-zone samples.

### Extended Implications for Closed Loops & Evolution

- **Isolate "Checklist Bottlenecks" from "Execution/Verification Bottlenecks" First**: Before iterating on a benchmark or training set, run a crossed ablation (as in Section 6.1) holding one side fixed to diagnose whether losses stem from omitted/spurious checklist items or weak downstream capability—avoiding blind increases in checklist length $K$ or wasted compute over defective rubrics.

## 4. Primary Sources & Provenance

- Original Collection Table: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 6)
- Paper: [arXiv:2605.28561 — Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards](https://arxiv.org/abs/2605.28561)
- Official Blog: [Cohere Research — Soft-SVeRL (2026-05-27)](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27)
- Official Announcement: [X (@Cohere_Labs)](https://x.com/Cohere_Labs/status/2125269188172464243)
- Source Coverage: Verified against primary source (full-text read of `arXiv:2605.28561v1` HTML including all theorem proofs and appendix checklist-generation prompts, cross-checked with Cohere's official blog).
