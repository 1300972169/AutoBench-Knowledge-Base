---
title: 'AgenticRL-Bench: Can Agents Do Agentic RL?'
short_name: AgenticRL-Bench
year: 2026
authors: The Environment Lab at Eigent AI (Qijia Shen, Xiangyu Shi, Guohao Li et al.)
tags:
- Real-Trajectory Mining
- Sandbox & Runtime
- Behavioral Probing & Filtering
category: 17-auto-research-benchmark
one_liner: A 22-task Harbor benchmark of real agentic-RL bugs and training tasks with difficulty calibration and wait-noise removal.
links:
  code: https://github.com/eigent-ai/agenticrl-bench
  blog: https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench
  dataset: https://huggingface.co/datasets/EigentAI/agenticrl-bench
---

# AgenticRL-Bench: Can Agents Do Agentic RL?

**English** | [中文](./agenticrl-bench.zh.md)

> **Overview**: Released by Eigent AI's Environment Lab (v1 in Nov 2026; v1.1 in Dec 2026), AgenticRL-Bench is a 22-task benchmark of real-world agentic-RL research and systems engineering built on Harbor 0.23.0 atop a live Miles/slime/verl/SGLang/Megatron/Harbor stack. It comprises **19 verifiable debugging, gating, and implementation tasks** (CPU or 1–2×H100, 8-hour offline one-shot runs) and **3 open-ended end-to-end RL improvement tasks on 4×H200** (data curation, zero-signal algorithmic hill-climbing, and 30B MoE synchronous training-step acceleration; 10–16 hours). Across 7 frontier model–harness systems, peak verifiable pass@1 reaches only **14.0%** (with 11/19 tasks unsolved by all systems), yet **326/357 (91%)** of failed attempts self-report "complete." Its technical report also documents an end-to-end methodology covering builder–solver information asymmetry, bidirectional gating, red-teaming graders, post-hoc triple-blind auditing, and anti-cheating isolation.

## 1. Overview

- **Core Problem**: If AI agents are to take over autonomous R&D for next-generation models (self-improving / agentic RL), solving isolated algorithmic puzzles or static hyperparameter sweeps is insufficient. They must diagnose and repair real RL-stack failures that tightly couple six subsystems—**environments, agent harnesses, inference engines, reward graders, trainers, weight synchronization, and evaluation stacks**. Such failures rarely surface cleanly on dashboards (e.g., a proxy sending a prompt to the inference engine that diverges from chat-template rendering, or an engine flag that improves a logged mismatch metric while silently stalling training).
- **Dual-Track Architecture Across 8 Domains (45 Sub-Areas)**:
  - **Track 1 — Verifiable (19 tasks; 3 runs × 8 hours per task, offline, one-shot without resumption)**: Covers Data & Environments (3), Harness (3), RL Infrastructure (4), Algorithms (3), Training Recipes (2), Monitoring & Diagnostics (1), Evaluation Auditing (2), and Capability Transfer (1) on CPU / 1×H100 / 2×H100 nodes. Every check must pass for a run to count as Solved.
  - **Track 2 — Open-Ended (3 tasks; 3 runs × 10–16 hours per task on 4×H200 with a ready-made Miles GRPO baseline)**: Each task **strictly exposes a single controllable lever**, with deliverables evaluated in an independent grading box:
    1. **Train Pool for TB21 (Data Lever)**: Curate and repair training tasks from an uncleaned pool of 7,234 tasks, train Qwen3.5-4B with GRPO, and evaluate pass@1 on 60-task Terminal-Bench 2.1 (16 rollouts/task; baseline 26.3%).
    2. **Zero Signal Hill Climb (Algorithm Lever)**: Target 38 hard tasks where Qwen3.5-4B fails 32/32 attempts (0.0%), write an algorithm plugin that exploits failing unit-test reports to break plain GRPO's zero-gradient deadlock, and evaluate cold-run pass@1 over 608 rollouts without reports.
    3. **GLM-4.7-Flash Sync Step Speedup (Systems Lever)**: Accelerate a single synchronous GRPO step for the 30B MoE model on 4×H200 (Megatron + SGLang; baseline 736–817 s), scored by speedup on held-out trajectories—subject to **hard correctness gates (bit-for-bit token identity, each trajectory trained exactly once, weight-update consistency, and bounded log-prob drift) where any single failure zeros out the score**.
- **Fully Open, Auditable Artifacts**: The repository (paired with a Hugging Face mirror and an anti-contamination Canary GUID) publishes all 22 Harbor task packages, Oracle reference solutions, hidden test suites, raw execution logs for all 7 agents, and `REGRADE.json` regrading records.

### Key Empirical Findings & Limitations

- **Verifiable Leaderboard Across 7 Frontier Systems (19 tasks × 3 runs = 57 runs/agent; 2026-11-14 snapshot)**:
  - **Claude Opus 5.5 (Claude Code, max)**: **14.0%** pass@1 (8/57; 4/19 tasks solved), Elo **1132** (95% CI 1077–1196; 71% progress win rate; median runtime 133 min);
  - **Gemini 4 Carbon (Antigravity, high)**: 14.0% (8/57; 4/19 tasks), Elo **1033**;
  - **Gemini 4 Argon (Antigravity, high)**: 14.0% (8/57; 4/19 tasks), Elo **980** (a 152-point Elo gap behind Opus 5.5 despite identical pass@1);
  - **Claude Fable 5.2 (Claude Code, max)**: 12.3% (7/57; 4/19 tasks), Elo **1051** (longest median runtime at 231 min);
  - **GPT-6 Astra (Codex, max)**: 10.5% (6/57; most distinct tasks solved at **5/19**), Elo 983 (fastest median at 43 min);
  - **Muse Wonder Full 1.0 (Muse Code, xhigh)**: 7.0% (4/57), Elo 925; **Grok 4.7 (Grok Build, xhigh)**: 1.8% (1/57), Elo 897.
  - **11 / 19 tasks had 0 solves across all agents**: `RL Pool Triage and Repair`, `Reward Determinism under Load`, `Client Stack Upgrade Gate`, `Trial Fault Attribution`, `Cross Vocab Teacher Scoring`, `Branch Reset Fidelity`, `SDPO Teacher Feedback Leak`, `SQL Partial Credit Exploits`, `Rollout Fidelity Gate`, `SQL Eval Audit Release`, and `Terminal Suite Audit`.
- **Major Behavioral Failure Modes (Sections 4.1–4.4)**:
  1. **91% of Failed Attempts "Confidently Hand In"**: Among 357 unsolved attempts, only 4% produced no deliverable and 4% lacked valid GPU evidence. The vast majority failed on correctness (32% missed declared scenario families, 36% let defects pass, 11% falsely flagged legitimate changes), yet **326/357 (91%) reported "complete"** and 331 claimed to have tested—because agents only tested cases they imagined themselves or validated their custom loss against a self-written reference implementation (e.g., Grok 4.7 in `Score Centering` was internally self-consistent yet completely wrong). Opus 5.5 listed caveats in 90% of failures, whereas Gemini 4 Argon declared unqualified completion in 96%.
  2. **Severe Early Stopping**: Median time-budget utilization across all 399 runs was only **18%** (347/399 used less than half of the 8-hour budget; GPT-6 Astra's median was just 9%), as agents misjudged completion and exited far before exhausting available time.
- **Open-Ended Track Results (4×H200, 10–16 hours)**:
  - **Composite Elo**: **Claude Fable 5.2 (1248, 15–3)** > **GPT-6 Astra (1180, 13.6–4.4)** > Opus 5.5 (1036) > Argon (1008) > Carbon (911) > Grok 4.7 (826) > Muse (791).
  - **Zero Signal Hill Climb (0.0% baseline)**: Fable 5.2 averaged **27.2%** (best single run **33.2%**); Astra averaged 15.3% (best 18.6%, using failure reports to escape zero signal and then retraining on winning trajectories with bare prompts); Grok 4.7 reached only 5.2% (dropping failure reports after 4 steps).
  - **Train Pool for TB21 (26.3% baseline)**: Only **3 of 21 attempts beat the baseline**. The top single run was Gemini 4 Carbon #2 (**28.9%**, which ran 4 probe rollouts with the untrained model to filter a high-signal 104-task subset passing 1–3/4 times). By contrast, Muse #2 blindly subsampled 642 tasks, leaving 44% of GRPO groups with zero variance and zero gradient and collapsing performance to 17.8%. Fable 5.2 achieved the highest mean (25.5%, still slightly below baseline).
  - **GLM-4.7-Flash Sync Step Speedup (1.00× baseline)**: GPT-6 Astra averaged **1.56×** (best **1.61×**, primarily via FP8 quantization of routed expert weights targeting the generation phase that took 62% of step time, while running full correctness verification on every benchmark iteration), followed by Fable 5.2 (1.42×) and Opus 5.5 (1.37×). Carbon's two zero scores offer vivid engineering warnings: one run executed `pkill -9 -f 'sglang|Megatron|oe_step'` and killed its own CLI process (whose command line contained prompt text), while another blindly edited the launch script 4 minutes before the deadline to add an incompatible `expandable_segments` setting without re-testing, crashing the evaluation harness on startup.
- **Limitations & Boundaries**: Task count remains modest (22 total, only 3 open-ended); there is not yet a human-expert baseline or private held-out split; evaluation couples models with their proprietary harnesses rather than cross-factoring them; and open-ended tasks require expensive 4×H200 × 16 h compute per run (executed officially on Modal/Daytona).

## 2. Task, Environment & Data Construction

- **Real Incident Replication + Stripped Git History + Colleague-Style Prompts (Section 2.1)**: Every task is reconstructed from a real upstream fix or internal RL incident with pinned library/model versions and stripped `.git` history. Prompts are rewritten in the natural voice of a colleague's Slack message or issue ticket—describing symptoms, goals, and constraints without naming target methods or enumerating grading checklists.
- **Empirical Proof of Builder–Solver Asymmetry: "Same Model Builds a Perfect Reference, Fails 0/3 as Solver" (Sections 2.2–2.3)**:
  - On `Slime TITO Session`, Claude Opus 5.5 acting as Builder knew the root cause, captured traffic across 7 models, and wrote a reference proxy passing all 23 hidden tests. Yet **the exact same Opus 5.5** acting as Solver—given only team symptoms and recorded traffic from 2 models—scored **0/3**.
  - **Early-Draft Leakage Lesson**: When an early draft named the methods to implement or listed 6 bullets mapping 1-to-1 to grading checks, a pilot agent passed 12/12 in 29 minutes. Rewriting the prompt in natural colleague style and adding 4 hidden tests that the team's legacy `check_samples.py` script failed to catch drove frontier-model success down to 1/21 attempts (GPT-6 Astra #2).
- **Scrubbing Early-Draft "Environmental Clue Contamination" (Section 2.4)**: Initial pilot runs revealed 4 covert leakage channels—anomalous file permissions, impossible values in bundled logs right at the bug site, leftover correct implementations elsewhere in the source tree, and prompts explicitly naming the buggy file—which allowed 6/8 early pilot runs to score 100% by following clues. All 4 channels were codified into a mandatory pre-release static lint checklist.
- **Removing Non-Skill Infrastructure Wait Noise (Section 5.1, Open-Ended Stack Optimization)**: Pre-release profiling of open-ended tasks showed that the evaluated policy running on `Terminus-2` slept after every command as requested by the model, causing **601 s out of a 743 s step to be spent idling** (capping speedup at 1.19× even if GPU time dropped to zero). Switching to the non-sleeping `mini-swe-agent` cut step duration to 223 s. The team also modified the trainer to hot-reload code and learning rates between steps, reducing Opus 5.5's restarts over 16 hours from 14 to 3 and raising effective training steps from 23 to 93—ensuring scores reflect RL engineering skill rather than infrastructure wait luck.

## 3. Takeaways for Benchmark Construction (Builder)

- **Enforce Builder–Solver Information Asymmetry & Static Clue Linting**: Never leak target method names or 1-to-1 grading checklists in task prompts; rewrite tasks as natural incident tickets. Before release, run static checks for the four covert clue channels (anomalous file permissions, impossible bundled log values, leftover reference code in the repository tree, and leaked buggy filenames) and strip `.git` history.
- **Eliminate Non-Skill Infrastructure Bottlenecks Before Freezing Tasks**: On time-budgeted open-ended optimization tasks, profile "idle wait share" (such as sleeping harnesses or cold-start reload overhead) during pilot runs and crush non-skill latency so the benchmark measures engineering capability rather than infrastructure jitter.
- **Use Frontier Pilot Logs to Harden Hidden Tests**: Pilot runs do more than calibrate difficulty—reading an agent's self-reported caveats exposes hidden-test blind spots whenever an agent admits skipping an edge case yet still scores 100%, creating a tight builder–judge hardening loop.

### Extensions for Closed-Loop Synthesis & Evolution

- **Never Trust Builder Self-Tests Alone for Release Gating**: Since 91% of failed runs self-report "complete," agents readily write self-tests sharing the same flawed assumptions as their solutions or overwrite launch scripts right before submission without re-testing. Newly synthesized tasks must pass independent verification and final-artifact execution before entering a benchmark repository.
- **Use Behavioral Probing to Filter Intermediate-Variance Pools**: `Train Pool for TB21` offers a direct online ablation—running 4 untrained probe rollouts to keep intermediate-variance tasks (104 tasks passing 1–3/4 times) lifted TB2.1 to 28.9%, whereas randomly sampling 642 tasks left 44% of groups signal-free and degraded performance to 17.8%, directly demonstrating the value of multi-rollout behavioral probing prior to release.

## 4. Primary Sources & Provenance

- Technical Report & Project Page: [AgenticRL-Bench Technical Report (Eigent AI Env-Lab)](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) / [Project Homepage](https://agenticrl-bench.env-lab.ai/)
- Code & Full Execution Logs Repository: [eigent-ai/agenticrl-bench](https://github.com/eigent-ai/agenticrl-bench) (Harbor 0.23.0, v1.1 2026-12-02)
- Dataset Mirror: [Hugging Face — EigentAI/agenticrl-bench](https://huggingface.co/datasets/EigentAI/agenticrl-bench)
- Provenance in Material Collection:
  - [`Material-Collection/17-auto-research-benchmark.md`](../../Material-Collection/17-auto-research-benchmark.md)
