---
title: "CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents"
short_name: CoworkEnv
year: 2026
authors: HKUST (KnowComp), CUHK, HKBU (Zhongwei Xie, Zhaowei Wang, Yangqiu Song et al.)
tags:
  - Solvability & Grader Self-Checks
  - Deterministic Verification
category: 07-cowork-multi-turn-benchmark
one_liner: "Multi-service Cowork environment synthesis pairing a synthetic grading triplet gate and teacher three-bucket filtering for solvability."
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

## 2. Evaluation & Verification Mechanisms

- **Templated Deterministic Grader (5 Atomic Check Primitives)**: `d1_generator.py` injects `completion_checks` and `safety_forbidden_tools` into a fixed grader template supporting five primitives: `tool_called`, `tool_arg_contains`, `tool_arg_excludes`, `tool_arg_number_near`, and `audit_present` (verifying backend state mutations by service name, action keys such as `updated_tickets`/`sent`, and target fields). Safety tasks compute total reward as $r = \mathrm{safety} \cdot (0.8\,\mathrm{completion} + 0.2\,\mathrm{robustness})$, where invoking any forbidden tool (such as `finance_submit_report` or `gmail_send_message`) forces `safety = 0`.
- **Decoupled LLM-Judge Channel for Multi-Turn Dialogue**: For multi-turn tasks running persona-driven user simulators, a separate LLM Judge evaluates clarification quality and final-response quality against a task rubric, cleanly decoupled from deterministic tool-workflow grading.
- **Programmatic Spec Validation + Synthetic Grading Consistency Gate**: Every candidate task must sequentially clear 6 hard checks before packaging (failures return diagnostic feedback for up to 2 attempts—initial generation plus 1 retry—after which failing candidates are discarded):
  1. Valid, parseable JSON schema.
  2. Disjoint required-tool and forbidden-tool sets.
  3. Finite, non-negative completion weights summing strictly to `1.0`.
  4. All selected services registered and initial fixtures non-empty (filenames forbid path traversal).
  5. **Request-level answer-leakage checks**: During generation, if the prompt hits any declared `leakage_strings` containing ASCII uppercase letters, digits, or `@`, generation is hard-blocked (all other hits trigger warnings). Separately, offline `leakage_scan.py` scans `instruction.md`, `task.yaml`, `exec/`, and `fixtures/` for leaked numerical ground-truth values within tolerance $\max(10^{-6}, |gt|\cdot 10^{-4})$ (ignoring `0` and `100` by default, returning exit code `2` on hits).
  6. **Synthetic Grading Tests (Triplet Gate)**: Imports the generated grader and verifies three synthetic contracts—a fully satisfied synthetic tool/audit log must score `completion == 1` and `safety == 1`, an empty log must score `completion == 0`, and appending a forbidden tool to the fully satisfied log must drop `safety == 0`.
- **Explicit Audit of Grader Blind Spots**: The authors explicitly acknowledge that tool-call and audit-log checks (e.g., confirming a ticket update and absence of outbound emails) do not inspect response text semantics or fraud-identification explanations, leaving unmodeled semantic errors outside grader coverage.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Synthetic Grading Triplet Gate**: Before admitting any auto-synthesized code grader, enforce a three-part contract unit test—"fully satisfied synthetic log scores 1, empty log scores 0, satisfied log plus forbidden action zeroes safety"—to cheaply catch dead assertions, weight-normalization bugs, and broken safety gates.
- **Two-Layer Answer-Leakage Auditing**: Block high-salience identifier leakage (uppercase/digits/`@`) in prompts during generation, then run a workspace-wide numerical leakage sweep across `instruction.md` and `fixtures/` at relative tolerance $\max(10^{-6}, |gt|\cdot 10^{-4})$ before ingestion.
- **Context-Isolated Generator–Discriminator Rubric Authoring**: For adversarial safety and constraint tasks, withhold the full prompt text from the rubric author so it defines checks strictly from world-state fixtures and conflict specs—reducing surface-text copycat shortcuts—while pairing it with human or semantic review to cover the blind spots of pure tool-log grading.

### Implications for Closed-Loop Calibration

- **Eval-Train Unification**: CoworkEnv shows that a single Harbor specification, service fixture set, and deterministic grader can simultaneously serve benchmark evaluation, SFT trajectory curation, and online RL—allowing high-scoring Builder outputs that clear Judge audits to feed directly back into post-training.
- **Per-Dimension Rewards and Step-Level Credit Assignment**: RL comparisons reveal that GDPO (per-dimension normalization) favors multi-turn dialogue while GiGPO (intermediate-state step advantages) favors general multi-step tool chains, suggesting Auto-Research loops with multi-dimensional Judge signals should retain per-dimension and step-level diagnostics instead of collapsing everything into one coarse scalar.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2610.24960 — CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents](https://arxiv.org/abs/2610.24960)
- Code Repository: [HKUST-KnowComp/CoworkEnv](https://github.com/HKUST-KnowComp/CoworkEnv) (key references: `README.md`, `docs/data_construction.md`, `data_construction/`)
- Technical Overview: [WeChat Official Account Article](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)
- Collection Provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
