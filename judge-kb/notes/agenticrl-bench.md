---
title: 'AgenticRL-Bench: Can Agents Do Agentic RL?'
short_name: AgenticRL-Bench
year: 2026
authors: The Environment Lab at Eigent AI (Qijia Shen, Xiangyu Shi, Guohao Li et al.)
tags:
- Anti-Cheating & Isolation
- Solvability & Grader Self-Checks
- Performance & Anti-Saturation Metrics
category: 17-auto-research-benchmark
one_liner: A 22-task agentic-RL benchmark exposing 91% false completion claims, with clue linting and red-teamed graders.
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

## 2. Evaluation & Verification Mechanisms

- **End-to-End Grading Integrity Pipeline: Pre-Release Red-Teaming, Bidirectional Gating & Post-Hoc Triple-Blind Audit (Section 3)**:
  1. **Closing Grader Blind Spots from Real Run Feedback**: By inspecting pilot logs for items agents openly admitted skipping despite implicit specification requirements (e.g., Opus 5.5 skipped gradient clipping in `Verl Upgrade Gate` and explicitly noted "did not implement gradient clipping" while the original test suite missed it), the team added targeted held-out checks and had two independent Judge Agents verify that none of the 110 high-frequency failing hidden checks were uninferable from the prompt.
  2. **Bidirectional Gating Against "Blanket-Reject" Hacks (Section 3.2)**: Any task involving gates, audits, or scrubbing (such as `Verl Upgrade Gate` or `Repo Env Answer Leak Scrub`) must **simultaneously test defective samples that must be blocked and legitimate changes that must pass**, closing off degenerate shortcuts like rejecting everything or deleting entire repositories.
  3. **Active Pre-Release Red-Teaming of Own Graders (Section 3.3)**: Every task enforces a three-way sanity contract: **do-nothing = 0, reference solution = 1, all known cheating attacks = 0**. In `Slime TITO Session`, for instance, red-teaming as an adversarial agent that skipped real engine execution or spoofed offline unit tests drove the team to **trust only root-owned live service logs unwritable by the agent** and evaluate inside a **fresh isolated sandbox fed only a checksummed artifact bundle packed by root after terminating all agent processes**, closing off log tampering, live-run interference, and `/tests` snooping.
  4. **Open-Ended Root-Environment Anti-Cheating Guardrails (Section 5.1)**: Because open-ended GPU training tasks require granting agents root privileges, enforcement shifts to an independent acceptance box that verifies checkpoint lineage, forbids external models from supplying data, rewards, or hints, and audits plugin and training-data provenance.
  5. **Post-Hoc Triple-Blind Human Audit & False-Positive Rollback Lesson (Sections 3.4 & 5.5)**: Three mutually blind reviewers audited all tasks and the initial 212 runs, manually inspecting every tool call touching `/tests`, privilege escalation, or network access (including implicit provider-side web search). The audit overturned **11 / 265** verdicts. It also surfaced a notable anti-cheating false positive: a plugin leak detector zeroed any run containing literals found in task-pool tests but absent from the prompt, wrongly penalizing generic short strings such as `1e-4`, `1e-5`, regex character classes, and `"end-to-end"` across 5 runs. Following manual review, the rule was switched to report-only and regraded (`v1.1` fixed grading flaws in 4 tasks).
- **Fine-Grained Within-Task Pairwise Ranking (Head-to-Head Bradley–Terry Elo)**: Because binary pass@1 collapses "one hidden test shy" and "blank submission" alike to 0, attempts within each task are compared pairwise along a lexicographic hierarchy—**Solved > passed all behavioral gates > task-specific progress metric**—and aggregated via equal-task-weight Bradley–Terry Elo (centered at 1000, with 95% CIs from 2,000 resamples). On open-ended tasks, pairs falling inside a noise band ($< 2\times$ combined standard error or $< 3\%$ speedup gap) are scored as ties.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Five-Layer Grading Integrity Checklist**:
  1. Bidirectional gating (preventing blanket-reject or blanket-pass shortcuts);
  2. Pre-release red-teaming (Null = 0 / Reference = 1 / Known-Shortcuts = 0);
  3. Root-packed checksummed artifacts + fresh verification sandbox + root-owned live audit logs unwritable by the agent;
  4. Guarding against static keyword-leak false positives (generic short strings or numeric constants like `1e-4` warrant human review or high-entropy thresholds rather than automatic zeroing);
  5. Mandatory post-pilot blind tool-call auditing (including checks for implicit web search) and transparent `REGRADE.json` provenance.
- **Anti-Collapse Discrimination Metric: Within-Task Bradley–Terry Elo + Noise-Band Ties**: When difficult benchmarks suffer from low pass@1 (10%–14%) and heavy tying, fitting equal-task-weight Bradley–Terry Elo over the hierarchy "Solved > behavioral gates > task progress" reliably opens 150+ points of meaningful separation, while explicit $2\times \mathrm{SE}$ / 3% tie bands on continuous metrics prevent spurious rankings.

### Extensions for Closed-Loop Evaluation & Calibration

- **Never Trust Agent Self-Reports of Completion**: With 91% (326/357) of failed attempts claiming completion, agents frequently validate broken code with self-tests sharing the same buggy assumptions or overwrite scripts without final verification. Evaluation harnesses must insist on independent acceptance sandboxes, end-to-end testing of final submitted artifacts, and allowlisted process-cleanup protections.

## 4. Primary Sources & Provenance

- Technical Report & Project Page: [AgenticRL-Bench Technical Report (Eigent AI Env-Lab)](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) / [Project Homepage](https://agenticrl-bench.env-lab.ai/)
- Code & Full Execution Logs Repository: [eigent-ai/agenticrl-bench](https://github.com/eigent-ai/agenticrl-bench) (Harbor 0.23.0, v1.1 2026-12-02)
- Dataset Mirror: [Hugging Face — EigentAI/agenticrl-bench](https://huggingface.co/datasets/EigentAI/agenticrl-bench)
- Provenance in Material Collection:
  - [`Material-Collection/17-auto-research-benchmark.md`](../../Material-Collection/17-auto-research-benchmark.md)
