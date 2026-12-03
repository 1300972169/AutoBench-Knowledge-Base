---
title: 'EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training'
short_name: EnvOpt
year: 2026
authors: Microsoft Research Asia & Fudan University (Zisu Huang, Zicong Zhang, Jingwen Xu, Rui Wang, Yifan Yang, Xiaoqing Zheng, Chong Luo et al., AgentOpt Series)
tags:
- Automated Synthesis Loops
- Sandbox & Runtime
- Behavioral Probing & Filtering
category: 21-data-synthesis
one_liner: Closed-loop environment synthesis using a World→Scene→Task single source of truth and behavior probes, lifting learnable task rate from 21.4% to 58.5%.
links:
  paper: https://arxiv.org/abs/2611.41901
  code: https://github.com/microsoft/EnvOpt
  blog: https://microsoft.github.io/EnvOpt/
  social: https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40
---

# EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training

**English** | [中文](./envopt.zh.md)

> **Overview**: A flagship environment-optimization study from Microsoft's AgentOpt series, EnvOpt demonstrates that without a structured closed loop, even a strong coding agent (Codex + GPT-6 Astra) stalls or degrades across multi-round data evolution due to **incomplete analysis**, **unfaithful realization**, and **disconnected feedback**. Combining **Traceable Behavioral Map (TBM)**, **Iterative Environment Construction (IEC)** (featuring a `World → Scene → Task` single source of truth, state-first checkers, `validation_cases` white-box positive/negative contracts, 8-rollout behavior probes, and two-way routed independent review), and **Target-Conditioned Context Refinement (TCR)**, EnvOpt enables sustained data-driven environment iteration.

## 1. Overview

### 1.1 Formalizing Data-Centric RSI Loops
Executable environments for tool-calling agents are modeled as partially observable interactive processes $e = (\mathcal{S}, \mathcal{A}, \mathcal{T}, \mathcal{O})$ (structured state space, executable tool actions, state transition, observation function). In round $t$:
1. **Data construction**: $D_t = \operatorname{DataAgent}(C_t) = \{(e_j, x_j, v_j)\}_{j=1}^{n_t}$, starting from an empty environment pool and targeting $n_t = 96$ task instances per round (960 across 10 rounds), each packaging an executable environment $e_j$, initial task specification and goal $x_j$, and verifier $v_j$.
2. **Online training & evaluation**: $(\pi_{t+1}, F_t) = \operatorname{TrainEval}(\pi_t, D_t)$, where a fixed external service runs online GRPO (`rollout_batch_size=8`, `n_samples_per_prompt=8`, `lr=3e-6`, `kl_loss_coef=0.005`) and evaluates on public dev splits, continuously carrying over model weights and optimizer state across rounds.
3. **Research-context update**: $C_{t+1} = \operatorname{UpdateContext}(C_t, D_t, F_t)$.

### 1.2 Three Failure Modes of a Naive Frontier Agent (Codex-Vanilla, GPT-6 Astra)
1. **Incomplete Analysis**: On 1,860 initial trajectories across three benchmarks (620 tasks × 3 repeats: 1,200 BFCL + 417 $\tau^2$-Bench + 243 AppWorld), blind evaluation by an out-of-family judge (Gemini 3.8 Flash) shows Codex-Vanilla covers only **78.1%** of task patterns and **58.8%** of failure mechanisms (routinely missing recovery dependencies like authorize–delete–retry or mislabeling plain-text answers that skip a completion tool as `turn_limit`).
2. **Unfaithful Realization**: Running without crashes does not mean faithful alignment with the training objective. Empirical audits uncover three recurring defects:
   - *Missing task mechanics* (e.g., a user callback leaking a private pickup time on turn 1 that the agent was supposed to ask for, bypassing the clarification objective).
   - *Broken interaction logic* (e.g., after an irreversible erroneous post, a scripted user fails to match a hardcoded refusal string and endlessly demands retries, breaking the termination contract).
   - *Misaligned verifiers* (e.g., inspecting only final state while ignoring interaction order, awarding full credit to a rollout that lies about completing delivery and delivers only afterward, or letting pre-satisfied initial states award 0.2 free score for zero tool calls).
3. **Disconnected Feedback**: Inability to connect generated tasks ↔ RL within-group reward dynamics ↔ validation performance. Even after audio-delivery tasks saturate at 100% reward, Codex-Vanilla keeps sampling identical difficulty and directory sizes; across rounds, only **21.4%** of Codex-Vanilla's generated tasks retain non-zero GRPO within-group reward variance (dropping near 0% late in $\tau^2$-Bench and BFCL-v4).

### 1.3 Three Core Modules of EnvOpt
- **TBM (Traceable Behavioral Map)**: Decouples persistent raw evidence from compact reading views. First runs per-trajectory `ExtractReview` to extract trajectory-anchored mechanism records $\mathcal{M}_t$, performs bounded hierarchical merging `FactorMerge` (fan-in $\le 10$, 120k-character budget, intermediate summaries $\le 2,500$ words) into a draft $R_t^{\text{draft}}$, then randomly audits **10%** of mechanism records (batches of 24) via `Repair` and incremental `Supplement` ($\oplus$, preserving existing correct entries). Outputs four fixed fields (`domain`, `environment`, `task behavior`, `failure behavior`) backed by a read-only `trajectory_id` lookup interface (`inspect_context.py`).
- **IEC (Iterative Environment Construction)**: Planner emits a structured environment spec (6 contract fields: `objective`, `state`, `tools`, `interaction`, `verification`, `variations`, plus 2–6 positive/negative examples) → a persistent **Env Builder** sub-agent implements the code and runs local white-box contract tests → the current policy executes an **8-rollout behavior probe** → an independent **Reviewer** (up to 3 rounds) conducts multi-dimensional acceptance checks and two-way repair routing.
- **TCR (Target-Conditioned Context Refinement)**: Maintains a version-aware evidence chain anchored on explicit training targets: $\text{Training target (expected capability)} \leftrightarrow \text{Actual training (RL dynamics)} \leftrightarrow \text{Target evaluation (related performance)}$. Strictly separates *planned*, *accepted*, and *actually trained* data, runs expected-vs.-observed audits every round, and distills conditional guidance into a bounded `experience.md` (~800 words, pruning obsolete findings).

### Key Experimental Findings

Experiments evaluate on **hidden private test splits** (3-run means per point) across three multi-turn tool-use benchmarks: $\tau^2$-Bench (Val 139 / Test 139; airline, retail, telecom), BFCL-v4 Multi-Turn (Val 400 / Test 400; Base, Long Context, Missing Function, Missing Parameter), and AppWorld (Val 81 / Test 168 `test-normal`). The orchestrating agent is Codex + GPT-6 Astra, with GPT-5.5 powering auxiliary analysis, Builder, and Reviewer roles (4×A100 GPUs).

#### Main Experimental Results (Private Test Split, Table 1)

| Target Model | Method | Budget | $\tau^2$-Bench | BFCL-v4 | AppWorld | 3-Benchmark Mean (Δ vs. None) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Qwen3-4B-Instruct-2507** | None (untrained) | — | 31.89 | 25.42 | 8.93 | 22.08 |
| | Codex-Vanilla | 960 (10 rds) | 21.58 (−10.31) | 25.75 (+0.33) | 13.69 (+4.76) | 20.34 (−1.74) |
| | Fixed-Env | 1,000 (static) | 27.58 (−4.32) | 33.17 (+7.75) | 5.56 (−3.37) | 22.10 (+0.02) |
| | AWM (3K) | 3,000 (static) | 28.54 (−3.35) | 21.67 (−3.75) | 7.54 (−1.39) | 19.25 (−2.83) |
| | EnvScaler (3K) | 3,000 (static) | 36.69 (+4.80) | 23.92 (−1.50) | 4.76 (−4.17) | 21.79 (−0.29) |
| | **EnvOpt** | **960 (10 rds)** | **50.60 (+18.71)** | **42.08 (+16.67)** | **22.22 (+13.29)** | **38.30 (+16.22)** |
| **Qwen3-8B (Reasoning)** | None | — | 28.54 | 39.50 | 17.86 | 28.63 |
| | Codex-Vanilla | 960 | 14.39 (−14.15) | 43.67 (+4.17) | 6.75 (−11.11) | 21.60 (−7.03) |
| | Fixed-Env | 1,000 | 31.41 (+2.87) | 42.58 (+3.08) | 22.62 (+4.76) | 32.20 (+3.57) |
| | AWM (3K) / EnvScaler (3K) | 3,000 | 28.78 / 26.38 | 45.00 / 40.42 | 10.12 / 17.66 | 27.97 / 28.15 |
| | **EnvOpt** | **960** | **37.41 (+8.87)** | **46.67 (+7.17)** | **24.01 (+6.15)** | **36.03 (+7.40)** |
| **Qwen3-30B-A3B-Instruct** | None | — | 32.85 | 38.08 | 25.60 | 32.18 |
| | Codex-Vanilla | 960 | 26.86 (−6.00) | 40.00 (+1.92) | 26.19 (+0.60) | 31.02 (−1.16) |
| | Fixed-Env | 1,000 | 30.46 (−2.39) | 39.08 (+1.00) | **34.52 (+8.92)** | 34.69 (+2.51) |
| | AWM (3K) / EnvScaler (3K) | 3,000 | 19.66 / 34.05 | 33.92 / 36.33 | 12.70 / 27.78 | 22.09 / 32.72 |
| | **EnvOpt** | **960** | **40.53 (+7.67)** | **43.75 (+5.67)** | 31.35 (+5.75) | **38.54 (+6.36)** |

#### Key Diagnostic & Ablation Metrics
- **Learnable Task Rate leap (Fig. 4b)**: The share of tasks exhibiting non-zero GRPO within-group reward variance climbs from **21.4%** under Codex-Vanilla to **58.5%** under EnvOpt (**+37.1 pp, 2.7×**).
- **Behavioral-analysis coverage & compression (Fig. 4a)**: Despite using weaker GPT-5.5, TBM outperforms GPT-6 Astra's Codex-Vanilla by **+18.4 pp** in task-pattern coverage and **+23.2 pp** in failure-mechanism coverage (peaking at +26.6 pp / +31.9 pp on BFCL-v4), while producing reports **12%–29%** shorter.
- **Single-module ablations (Qwen3-4B, Fig. 5)**: Enabling `TBM-only`, `TCR-only`, or `IEC-only` individually beats Codex-Vanilla (`TCR` strongest on $\tau^2$-Bench; `TBM` strongest on BFCL and AppWorld), and full EnvOpt beats the strongest single module by **+1.98 to +6.00 pp** across all three benchmarks, confirming complementarity.
- **Joint cross-benchmark optimization & OOD transfer (Fig. 6)**: Optimizing all three benchmarks jointly from a single shared environment pool yields positive gains across all three on both 4B and 8B (mean **+7.56 pp** / **+6.58 pp**, whereas Codex-Vanilla drops below untrained baseline on two benchmarks for 4B and averages only +3.17 pp on 8B), plus zero-feedback transfer to unseen OOD benchmarks **ACEBench** (+0.56 pp / +4.17 pp) and **API-Bank** (+5.87 pp / +1.13 pp).
- **Adaptive evolution decisively beats 3× static scale**: Even with ~3× more tasks (3K vs. 960), static AWM and EnvScaler show near-zero or negative mean gains at every model scale, proving static bulk synthesis cannot replace policy-adaptive environment evolution.

### Limitations & Boundaries

- **Domain scope**: Current evaluation focuses on tool-calling tasks with deterministic executable backends and programmatic verification, not yet extending systematically to long-form writing, research design, or multimodal open-ended deliverables.
- **Reliance on public dev-split feedback**: The outer loop depends on a `public dev split` for continuous trajectory diagnostics and evaluation signals; settings without objective dev sets require human-preference feedback (explored in Microsoft's sibling AgentOpt paper, `EvalOpt`).
- **Long-horizon scaling & synthesis throughput**: Experiments run for 10 rounds (960 tasks); on AppWorld, the 30B model trails Fixed-Env slightly (31.35 vs. 34.52), leaving headroom in dynamic difficulty calibration and synthesis throughput for strong models in highly complex worlds.

## 2. Task, Environment & Data Construction

1. **`World → Scene → Task` Single Source of Truth (`evolution/GUIDE.md`)**:
   - **World** encapsulates resettable state, tools, role ownership, and shared business rules; **Scene** adapts state, tool wrappers, role boundaries, and interaction policy (routing every call through `scene.execute`); **Task** is sampled from the same Scene.
   - Strict derivation order: **run `setup` first to build the concrete world state (logging `state_fingerprint` to verify deterministic reset and interleaving isolation), then run `make_task` to select a feasible target from actual entities and store it once in `data`, from which the public `request`, valid user intent (`user_facts` / `user_rules`), and verifier (`check`) are jointly derived**—never author three unsynchronized descriptions independently.
   - Information isolation: the environment owns ground-truth facts and side effects; the user simulator receives only explicitly filtered `user_facts` (never full state or hidden answers by default), and user-side private tool outputs remain invisible to the agent until explicitly communicated.

2. **Behavior Probing & Learnable-Zone Filtering (`control/behavior_probe.py`)**:
   - Before entering RL training, each candidate environment runs **8 probe rollouts of the current policy** (`behavior_probe_v1`) on designated representative tasks.
   - Hard `learning_signal_feedback` rules: if all 8 rollouts hit `CUTOFFS`, block admission and shrink target-faithful workload or fix the interaction contract; if all 8 rewards are identical (`len(set(rewards)) < 2`), the environment is valid but skipped for training this round and routed back to the Planner to adjust difficulty/parameters—never weaken the verifier, add linguistic bonuses, or blindly resample for luck.
   - **No data leakage or fake diversity**: White-box fixtures, probe rollouts, and historical corpora are never reused as RL training rollouts; `task_diversity` explicitly rejects superficial name/ID randomization that preserves identical state and goal structure.

3. **Two-Way Repair Routing & Sandbox Isolation**:
   - When the Reviewer flags a blocking defect, it must select one of two routes: `route=env_builder` (valid spec, buggy code/state/termination/verifier → return to the same persistent Builder for repair and full re-review) or `route=planner` (contradictory spec, missing core mechanics, or zero learning signal → return to Planner to revise the contract or swap task families). **Neither Builder nor Planner may waive an unpassed independent review.**
   - Infrastructure isolation: agents run inside Docker + seccomp containers, routing all model calls through a local forwarding proxy (`127.0.0.1:8812`) so API keys are never mounted in containers, with external benchmark source code and hidden test sets strictly inaccessible.

## 3. Takeaways for Benchmark Construction (Builder)

1. **Single source of truth + behavior probing + two-way routing**: Benchmark construction pipelines can directly adopt `World → Scene → Task` single-source derivation paired with white-box positive/negative contract tests, multi-baseline behavior probes, and independent two-way reviewer routing (distinguishing environment-implementation fixes from task-spec revisions) to avoid tasks that run cleanly yet test the wrong skill or yield zero discrimination.
2. **Bounded memory summarization prevents context bloat**: TBM separates persistent raw trajectory evidence from compact views (with 10% audited incremental patching), while TCR performs expected-vs.-observed version reconciliation to rewrite a bounded experience log and prune stale advice—an effective blueprint for maintaining long-lived authoring knowledge bases.
3. **Adaptive evolution beats one-shot bulk generation**: Outperforming 3,000 static synthetic tasks across three benchmarks with just 960 policy-adaptive tasks shows that running small probe batches and iterating on observed capability gaps beats generating massive static datasets upfront.

## 4. Primary Sources & Provenance

- **Primary collection entry**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md) (Entry 5)
- **Series**: Microsoft Research **AgentOpt** series (sibling papers include `EvalOpt` [arXiv:2612.02431], `SkillLens`, `SkillOpt`, `Resource2Skill`, `Freehand`)
- **Core links**: [arXiv 2611.41901](https://arxiv.org/abs/2611.41901) (2026-11-30) · [GitHub `microsoft/EnvOpt`](https://github.com/microsoft/EnvOpt) (MIT License) · [Project Homepage](https://microsoft.github.io/EnvOpt/) · [Hugging Face Paper](https://huggingface.co/papers/2611.41901)
- **Review scope**: Primary-source verified (full close reading of `arXiv:2611.41901v1` including main text and Appendices A–D, plus `microsoft/EnvOpt` repository code and core guides: `README.md`, `evolution/GUIDE.md`, `world_agent_guide.md`, `world_review_guide.md`, `world_reviewer_guide.md`, `generation_guide.md`, `solvability_guide.md`, `planner_guide.md`, `finding_verification_guide.md`, `generation/contracts.py`, and `control/behavior_probe.py`).
