---
title: "Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks"
short_name: Terminal-Bench Trajectory Guide (JamesZhu1102)
year: 2026
authors: "James Zhu (@JamesZhu1102, Founder of Benchmarks' Last Exam / ex-Kimi)"
tags:
- Solvability & Grader Self-Checks
- Task Authenticity & Anti-Leakage
category: 19-auto-benchmark
one_liner: Enforces dual verifier stress tests—mutation checks against false passes and blind alternatives against overfitting (X post login-walled; secondary synthesis).
links:
  social: https://x.com/JamesZhu1102/status/2126350662892138733
---

# Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks

**English** | [中文](./terminal-bench-trajectory-guide.zh.md)

> **Overview**: Published in late November 2026 by James Zhu (`@JamesZhu1102`, founder of Benchmarks' Last Exam), this practical terminal-benchmark engineering guide focuses on distilling `Terminal-Bench`-grade tasks from real agent failure trajectories and establishes three core quality-control gates on the evaluation side: (1) **true capability-gap attribution** (filtering out pseudo-failures caused by missing user info or transient infra glitches); (2) **anti-hindsight-leakage auditing and clean-session reproducibility** (forbidding back-propagation of post-hoc human hints into prompts while requiring stable reproduction in a clean session); and (3) a **bidirectional "test-the-grader" stress-test protocol** (deliberately mutating the reference solution to detect false passes, and running an independent blind solution to detect overfitting false rejections).
>
> **Access & Evidence Note**: The original post is hosted behind X (Twitter)'s login wall and could not be fetched directly for full text or verbatim examples. All points below are cross-verified across multiple independent public Chinese technical reports and summary sources; no unverified task counts, code snippets, or quantitative metrics have been fabricated.

## 1. Overview

- **Core Evaluation Stance: Genuine Capability Gaps & Verifier Trustworthiness Over Scale**: The guide critiques the "mega-leaderboard" obsession with raw task volume, pointing out that leaderboard scores become systematically distorted whenever tasks stem from underspecified prompts or flaky failures, or whenever deterministic graders suffer from weak assertions (false passes) or implementation-coupled checks (false rejections).
- **Four Evaluation-Distortion Risks in Trajectory-Derived Tasks**: When developers slice real long-horizon logs from Claude Code (`~/.claude/projects/`), Codex (`~/.codex/sessions/`), and similar agents via "Find → Cut → Setup → Run", every step introduces potential evaluation defects: selection can admit pseudo-failures; slicing and containerizing can either back-propagate post-hoc hints or strip away necessary pre-error cues; and replay/acceptance can miss history-dependent phantom bugs or brittle test scripts prone to false positives and false negatives.

### Evidence Boundaries & Limitations

- **Evidence Boundary**: This source is a frontline evaluation engineering guide rather than an experimental paper, and the original X post sits behind a login wall preventing direct full-text inspection. Points consistently corroborated across multiple secondary reports center on capability-gap attribution criteria, anti-hindsight-leak constraints, clean-session reproduction mandates, and bidirectional verifier stress testing. **Whether the original post reports additional summary tables, dataset sizes, or model pass rates could not be verified firsthand and is intentionally omitted.**
- **Acceptance Boundaries & Challenges**:
  1. **Implementation Details Require Public Complements**: Because the original post cannot be accessed without login, any audit prompts, mutation-test scripts, or per-case failure statistics cannot be inspected directly; practitioners should supplement these rules with public implementations such as [EnvAudit](./envaudit.md) and contemporaneous work *SessionFarmer* (*Harvesting SWE Benchmarks from Wild Vibe Coding Sessions*, Nov 2026).
  2. **Subjective Gray Zone at Timeline Boundaries**: Real long-horizon sessions interleave multiple subtasks, making it partially subjective to draw the exact boundary between "pre-error objective cues" and "post-hoc human coaching"—misjudgment risks either underspecified false rejections or over-hinted leakage.
  3. **Secondary Perturbation from Privacy Redaction**: Scrubbing proprietary code and secrets from real logs can inadvertently alter the original failure trigger; clean-session verification must always be re-run *after* redaction completes.
  4. **Task-Modality Scope**: Bidirectional deterministic verifier checks primarily govern terminal, software engineering, scientific computing, and ops tasks with explicit filesystem/CLI state and objective unit tests. Open-ended creative or aesthetic deliverables without deterministic unit tests require preference and rubric calibration frameworks such as [EvalOpt](./evalopt.md) or [Soft-SVeRL](./soft-sverl.md).

## 2. Evaluation & Verification Mechanisms

For terminal tasks and deterministic verifiers distilled from real interaction logs, the guide establishes four progressive auditing and verification gates:

- **Gate 1: Failure-Attribution Authenticity Audit (Separating Real Capability Gaps from Pseudo-Failures)**:
  - Rewind the workspace and conversation history **prior to** the faulty decision to confirm all objective clues required to solve the task were already exposed, ruling out pseudo-failures caused by unstated user constraints or transient network/infrastructure faults.
  - Verify that the original session contains explicit user rework instructions followed by a clear qualitative improvement in the final deliverable, proving that an objectively definable higher acceptance standard exists.
- **Gate 2: Timeline Consistency & Anti-Hindsight-Leak Audit**:
  - Compare the reconstructed task prompt and initial Docker image side-by-side against the raw full trajectory to catch bidirectional slicing distortions:
    - **Anti-Over-Hinting**: Strictly forbid writing troubleshooting steps, implicit constraints, or corrective tips that the human only supplied *after* the agent's initial failure into the task prompt.
    - **Anti-Omission**: Confirm that pruning irrelevant history and redacting secrets did not remove dependency versions, data files, or prerequisite clues that genuinely existed before the error.
- **Gate 3: Clean-Session Reproduction & Cross-Model Difficulty Health Check**:
  - Replay the originally failing model inside a fresh, memory-free isolated container, and run multiple frontier models and harnesses in parallel to verify stability:
    - Original failure disappears → diagnose missing container setup, stochasticity, or model version drift.
    - All frontier models fail → immediately audit prompt clarity, pre-error environment completeness, and objective solvability rather than mistaking a broken task for a hard one.
- **Gate 4: Bidirectional Verifier Stress Testing ("Test the Grader Itself")**:
  Echoing contemporaneous *SessionFarmer* test-engineering practices, every deterministic verifier must pass adversarial checks in both directions before release:

| Stress-Test Direction | Verification Procedure | Grader Defect Intercepted |
| :--- | :--- | :--- |
| **False-Pass Check (Mutation / Negative Check)** | Take the known-good reference solution/patch, **deliberately break a core requirement**, re-run the verifier, and require it to fail. | Catches **false positives** caused by weak assertions, missing edge-case coverage, or hollow smoke tests. |
| **False-Fail Check (Alternative-Solution / Anti-Overfitting Check)** | Task an independent agent **that has never seen the reference solution** with writing a different valid implementation, run the same verifier, and require it to pass. | Catches **false negatives** caused by brittle coupling to private function names, internal paths, or rigid stylistic patterns of the reference solution. |

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Institutionalize "Mutated Reference + Blind Alternative" as a Mandatory Verifier Gate**: Acceptance testing for code or terminal test suites must never stop at verifying that the reference solution passes. Require both "targeted breakage of the reference solution must fail (anti-false-positive)" and "an independent blind valid solution must pass (anti-false-negative / anti-overfitting)."
- **Add an Anti-Hindsight-Hint Audit for Trajectory-Derived Tasks**: When auditing tasks mined from real multi-turn logs, explicitly diff the final task prompt against the original timeline to block "spoiler tasks" contaminated by post-hoc human hints while also catching unsolvable "phantom hard tasks" stripped of pre-error prerequisites.
- **Enforce Clean-Session Reproduction as a Hard Solvability & Anti-Flakiness Threshold**: Never admit a task solely because it failed inside a messy historical chat. Require stable reproduction in a clean isolated sandbox, and automatically trigger a prompt/environment health check whenever a task yields 0% across all models.

### Extended Implications for Closed Loops & Calibration

- **Feeding Verified Production Failures Back into Regression Suites**: Continuously funneling four-gate-verified production failure cases into regression benchmarks—and re-running the bidirectional verifier check as newer models discover novel solution strategies—both tracks whether genuine capability gaps are closing and exposes legacy graders that falsely penalize valid new implementations.

## 4. Primary Sources & Provenance

- Collection index: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 5)
- Original post: [X (@JamesZhu1102) — Survival Guide for the Big-Bench Era (大bench时代生存指南)](https://x.com/JamesZhu1102/status/2126350662892138733)
- Access scope: Partially accessible (the original X URL is gated by a login wall and could not be read directly; capability-gap criteria, anti-hindsight constraints, clean-session reproduction mandates, and bidirectional verifier stress-testing principles were cross-verified across multiple public Chinese technical reports and summary sources, with all unverified task counts and statistics intentionally omitted).
