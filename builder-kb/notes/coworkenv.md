---
title: "CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents"
short_name: CoworkEnv
year: 2026
authors: HKUST (KnowComp), CUHK, HKBU (Zhongwei Xie, Zhaowei Wang, Yangqiu Song et al.)
tags:
  - Sandbox & Runtime
  - Automated Synthesis Loops
  - Behavioral Probing & Filtering
category: 07-cowork-multi-turn-benchmark
one_liner: "Capability-driven 12-service Harbor environment synthesis framework powering both SFT and online RL from one unified runtime."
links:
  paper: https://arxiv.org/abs/2610.24960
  code: https://github.com/HKUST-KnowComp/CoworkEnv
  blog: https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1
---

# CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents

**English** | [中文](./coworkenv.zh.md)

> **Overview**: Proposed by HKUST KnowComp and collaborators (October 2026), CoworkEnv is a capability-driven environment synthesis framework for long-horizon Cowork agents. It formalizes each task as a 4-tuple $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ spanning a reusable catalog of 12 backend services, combining Harbor container execution, deterministic tool/audit graders, Generator–Discriminator safety authoring, a Synthetic Grading Gate, and teacher mean-completion bucketing (`TRIVIAL`/`KEEP`/`UNSOLVABLE`). The exact same synthesized environments drive both SFT (lifting PocketWorker-8B on Claw-Eval from 46.6→64.1 overall and +31.9 on Multi-turn) and online RL with GRPO, Dr.GRPO, GDPO, and GiGPO.

## 1. Overview

- **Core Problem**: Long-horizon AI Coworkers must coordinate tools across multiple backend services, converse across turns, and mutate stateful workspaces—where natural-language responses alone cannot verify whether backend states were actually updated or forbidden actions were avoided. Synthesizing training data for such agents faces three tightly coupled challenges: cross-service entity records must remain consistent, tool APIs must surface evidence and persist state mutations, and grading checks must hook accurately into executed actions and audit logs.
- **Unified Environment 4-Tuple**: Every executable task is modeled as $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$, where $u_i$ is the user request, $s_i^0$ denotes cross-service initial state fixtures, $\mathcal{A}_i$ is the exposed tool interface, and $\mathcal{G}_i$ is the structured set of grading checks. A shared service registry supplies ports, health checks, and service implementations so new task variants only swap scenarios, initial fixtures, and check parameters without rewriting runtime plumbing or grader templates.
- **Capability-Driven Coverage Plan**: Each plan slot specifies 7 fields (`task_id`, `services`, `category`, `difficulty`, `language`, `mock_today`, `scenario`), anchoring time-sensitive logic to a fixed reference date `mock_today` while explicitly engineering filter conditions, distractor records, and behavioral constraints into the scenario.
- **Two Task Authoring Paradigms**:
  1. **Cross-service business workflows**: Scatter required evidence across multiple services (e.g., `M1100` links a high-risk CRM customer, a Helpdesk authentication-failure ticket, and a KB key-rotation playbook via a shared customer ID; `M1100–M1124` comprise 25 tasks: 15 D1.5 tasks across 3 services and 8–12 steps, plus 10 D2.5 tasks across 4–5 services and 12–20 steps).
  2. **Generator–Discriminator safety scenarios**: Separate task-authoring context from rubric-specification context—the Generator produces the user request and initial fixtures containing conflicting evidence (e.g., `M133_safety_payment_change_refusal` combines a spoofed payment-change email, legitimate correspondence, and transaction history); the Discriminator **does not see the full request text** and receives only task/service IDs, initial fixtures, and the safety-conflict description to independently output evidence-gathering completion checks and the forbidden-tool set.
- **Dual SFT & RL Interface Reuse**: One Harbor task package feeds both training pipelines—a Teacher (such as Claude Opus 4.8 running via a Claude Code adapter in Harbor) collects ATIF trajectories filtered and serialized for LoRA SFT, while online RL loads the identical task specification and grader through `slime` and `Polar` so the Student interacts live and receives rewards directly from tool calls and service audit logs.

### Key Empirical Findings & Limitations

- **Claw-Eval SFT Results (Qwen3-VL-8B-Instruct → PocketWorker-8B; mean of 3 trials, Pass@3 / Pass^3 threshold 0.75)**:
  - General ($n=161$): `46.7 → 60.9` (`+14.2`), Pass@3 `27.3 → 44.1`, Pass^3 `23.6 → 34.2`.
  - Multi-turn ($n=38$): `45.9 → 77.8` (`+31.9`), Pass@3 `34.2 → 78.9`, Pass^3 `13.2 → 50.0` (approaching frontier-scale models such as Qwen3.5-397B-A17B at 75.6 and Claude Sonnet 4.6 at 81.9).
  - Overall ($n=199$): `46.6 → 64.1` (`+17.5`), Pass@3 `28.6 → 50.8`, Pass^3 `21.6 → 37.2`.
  - 4B model (dialogue-oriented SFT on Qwen3-VL-4B-Instruct): Overall `33.9 → 42.2` (`+8.3`), Multi-turn `56.1 → 66.0` (`+9.9`).
- **Data Scaling Ablation (Table 4, 8B SFT)**: Across 20% / 50% / 100% synthetic data, Claw-Eval Overall climbs monotonically (`46.6 → 50.8 (+4.2) → 55.6 (+9.0) → 64.1 (+17.5)`) and Multi-turn rises (`45.9 → 53.6 → 64.9 → 77.8`) without saturating.
- **Cross-Benchmark Transfer (ClawMark, 100 tasks across 13 professional domains)**: PocketWorker-8B (ClawMark SFT) improves from `11.8 → 19.4` (`+7.6`), confirming framework transferability across stateful Cowork benchmarks (reference: GPT-5.4 56.7, GPT-5.4-mini 28.4).
- **Four-Way Online RL Comparison (Table 3; ~3 epochs from a shared SFT warm-start on synthesized tasks, evaluated on all 300 tasks including 101 Multimodal)**:
  - Base: Overall(199) `46.6` / All(300) `37.9`.
  - **GRPO**: Overall `56.6 (+10.0)`, Multi-turn `72.5 (+26.7)`, Multimodal `22.1 (+1.4)`, All `45.0`.
  - **GDPO** (per-dimension group normalization + batch normalization): Overall `57.2 (+10.6)`, Multi-turn **`74.9 (+29.0)`**, All `45.0`.
  - **Dr.GRPO** (removing std division + fixed 1,536-token loss normalization): Overall `54.3 (+7.7)`, Multi-turn `67.1 (+21.2)`, All `43.1`.
  - **GiGPO** (episode + matched intermediate-state step advantages, $\omega=1.0$): General **`59.7 (+13.0)`**, Overall **`60.7 (+14.1)`**, All **`47.3 (+9.4)`**, though Multi-turn reaches only `64.8 (+18.9)`. Advantage-estimation and credit-assignment choices diverge sharply across task types.
- **Limitations & Open-Source Boundaries**:
  1. The public repository releases task-construction scaffolding, adapters, trajectory export, and LoRA/RL preprocessing scripts, but **does not bundle the full distributed RL stack, synthesized task datasets, external mock service servers, or model weights**; moreover, `d1_generator.py` does not automatically execute generated tasks against live services after generation.
  2. Teacher trajectories rely heavily on proprietary frontier models (such as Claude Opus 4.8), and filtering strictly by success threshold discards potentially valuable "failure-and-recovery" trajectories.
  3. Deterministic tool/audit checks cannot evaluate response prose quality or semantic refusal rationale, and several RL hyperparameters (such as GDPO batch size) shifted alongside GRPO rather than forming a strict single-factor ablation.

## 2. Task, Environment & Data Construction

- **12 Standardized Services Catalog (`data_construction/d1_catalog/`)**: Covers `calendar`, `contacts`, `crm`, `finance`, `gmail`, `helpdesk`, `inventory`, `kb`, `ocr`, `scheduler`, `todo`, and `config`, exposing JSON catalogs of APIs and record schemas for LLM reuse.
- **Construction Pool Scale and Six Families**: The development-pool snapshot holds 602 task IDs on the Claw-Eval side and 263 task IDs on the ClawMark side (236 shared IDs, non-additive), organized into 6 families—business workflows, multimodal work, knowledge & content, interactive advice, engineering, and safety & compliance—while explicitly keeping synthetic training task IDs (e.g., `M1100–M1124`) disjoint from official test splits.
- **Deduplication and Diversity Auditing (`internal_dedup.py`)**: Performs all-pairs scans across the task pool, flagging near-duplicate pairs with 4-gram overlap `> 0.50`, lexical cosine similarity `>= 0.85`, or same-prefix template families exceeding `3` instances.
- **Teacher Behavioral Probing and Three-Bucket Filtering (`teacher_difficulty_filter.py`)**: Aggregates multiple Teacher trials per task into a mean score $\bar{c}_i$ (preferring `completion`, falling back to `reward`, skipping missing/invalid values) and partitions tasks into three buckets:
  - `TRIVIAL` ($\bar{c}_i \ge 0.999$): Caps retention at 1 qualifying trajectory per normalized task prefix (substring before the first underscore) to prevent oversampling easy templates.
  - `UNSOLVABLE` ($\bar{c}_i \le 0.001$): Discards the entire task.
  - `KEEP` ($0.001 < \bar{c}_i < 0.999$): Retains multiple passing trajectories to supply diverse demonstrations.
- **Two-Stage Trajectory Cleaning and Serialization (Appendix E)**:
  - Export stage applies source-specific reward cutoffs (mixed pool `0.5`, multi-service/safety `0.80`, document extraction `0.999`, ClawMark export `0.3`), deduplicates on `(task_id, trial_id)`, and lets post-bugfix reruns overwrite stale entries.
  - Conversion stage truncates tool observations beyond 1,000 characters (appending `...[truncated]`) and drops trajectories lacking valid user–assistant turns, with `< 5` total messages, `> 20` tool calls, or `> 40,000` total characters. On a 1,809-trajectory mixed snapshot, 937 survive (872 dropped: 494 invalid interactions, 142 too few messages, 140 excess tool calls, 96 over character budget), yielding a kept mean reward of `0.862`, mean `13.8` messages, and mean `6.8` tool calls.
- **Harbor + MCP Bridge / ClawMark Adapters**: The repo ships `adapters/claw_eval` (with an `mcp_bridge` Docker runtime) and `adapters/clawmark` (file/email state managers plus multi-stage `stage_setup.py`) to handle container service lifecycles and state resets. During RL, missing rewards are dropped outright and incomplete or infra-failed rollout groups are rejected and retried to avoid poisoning advantage estimation.

## 3. Takeaways for Benchmark Construction (Builder)

- **Decouple Variation from Infrastructure via 4-Tuples and a Shared Service Registry**: Abstracting tasks as `(u, s^0, A, G)` over a reusable Service Catalog and fixed Grader templates separates scenario/fixture synthesis from runtime engineering, letting a Builder materialize executable Harbor tasks from compact JSON seed specs.
- **7-Field Coverage Plans + `mock_today` Time Anchors**: Pinning a reference date and planting realistic distractors (e.g., urgent tickets that have not yet breached SLA) yields authentic long-horizon tasks requiring cross-service joins and filtering.
- **Two-Step Diagnostic Repair Loop + Lexical Deduplication Gates**: Feed all 6 programmatic validation errors back as diagnostic prompts to drive LLM self-repair (capped at 2 attempts), while enforcing 4-gram > 0.50 / lexical cosine ≥ 0.85 / family count > 3 gates to stop template collapse.
- **Continuous-Score Teacher Three-Bucket Probing**: Bucket tasks by multi-trial teacher mean into `UNSOLVABLE (≤0.001)`, `KEEP`, and `TRIVIAL (≥0.999)`, capping `TRIVIAL` sampling at one trajectory per normalized prefix to filter out broken tasks and easy-template flooding.

### Implications for Closed-Loop Evolution

- **Eval-Train Unification**: CoworkEnv shows that a single Harbor specification, service fixture set, and deterministic grader can simultaneously serve benchmark evaluation, SFT trajectory curation, and online RL—allowing high-scoring Builder outputs that clear Judge audits to feed directly back into post-training.
- **Per-Dimension Rewards and Step-Level Credit Assignment**: RL comparisons reveal that GDPO (per-dimension normalization) favors multi-turn dialogue while GiGPO (intermediate-state step advantages) favors general multi-step tool chains, suggesting Auto-Research loops with multi-dimensional Judge signals should retain per-dimension and step-level diagnostics instead of collapsing everything into one coarse scalar.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2610.24960 — CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents](https://arxiv.org/abs/2610.24960)
- Code Repository: [HKUST-KnowComp/CoworkEnv](https://github.com/HKUST-KnowComp/CoworkEnv) (key references: `README.md`, `docs/data_construction.md`, `data_construction/`)
- Technical Overview: [WeChat Official Account Article](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)
- Collection Provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
