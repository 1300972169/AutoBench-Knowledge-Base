---
title: "Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks"
short_name: Terminal-Bench Trajectory Guide (JamesZhu1102)
year: 2026
authors: "James Zhu (@JamesZhu1102, Founder of Benchmarks' Last Exam / ex-Kimi)"
tags:
- Real-Trajectory Mining
- Task Design
category: 19-auto-benchmark
one_liner: Practical Find-Cut-Setup-Run guide for mining terminal tasks from local agent failure logs (original X post login-walled; secondary synthesis).
links:
  social: https://x.com/JamesZhu1102/status/2126350662892138733
---

# Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks

**English** | [中文](./terminal-bench-trajectory-guide.zh.md)

> **Overview**: Published in late November 2026 by James Zhu (`@JamesZhu1102`, founder of Benchmarks' Last Exam), this practical terminal-benchmark engineering guide pushes back against bloated "mega-leaderboard" benchmarks disconnected from frontline pain points, advocating a **bottom-up approach that harvests high-value individual tasks directly from real local coding-agent failure and rework trajectories**. The guide lays out a four-step **"Find → Cut → Setup → Run"** loop: mine genuine capability gaps from local `.jsonl` session logs of Claude Code, Codex, and similar tools; slice a minimal self-contained workspace from the exact moment preceding the mistake; freeze it into an immutable Docker sandbox without leaking human hindsight hints; and re-run across multiple models in clean sessions to calibrate difficulty and reproducibility.
>
> **Access & Evidence Note**: The original post is hosted behind X (Twitter)'s login wall and could not be fetched directly for full text or verbatim examples. All points below are cross-verified across multiple independent public Chinese technical reports and summary sources; no unverified task counts, code snippets, or quantitative statistics have been fabricated.

## 1. Overview

- **Core Construction Philosophy: One Real Pain-Point Task Beats a Bloated Synthetic Leaderboard**: A benchmark's value lies not in sheer task count, but in sharply isolating capability gaps that **carry real engineering or research utility and consistently trip up frontier models**. Rather than contriving context-free toy problems, developers' everyday sessions using Claude Code or Codex for scientific computing, systems operations, and software engineering—where an agent delivers a broken first attempt and requires dozens of turns of human course-correction to reach an acceptable result—constitute an organic, high-discrimination task source.
- **Three Admission Criteria for High-Value Trajectories**:
  1. **Genuine Model Capability Gap (No Missing Information)**: **Before** the model made its wrong decision, all objective clues required to solve the problem were already present in the context and workspace, yet the model still made a plausible-sounding but incorrect judgment—strictly filtering out pseudo-failures caused by omitted user requirements or transient network glitches.
  2. **Explicit Rework & Qualitative Leap**: The user clearly expressed dissatisfaction and drove multi-turn corrections, and the final deliverable improved dramatically over the initial attempt—demonstrating that the task is objectively improvable with a clear higher acceptance bar.
  3. **High Domain Value & Consistent Difficulty**: Grounded in high-value scenarios (software engineering, scientific computing, ops troubleshooting) where frontier models fail reliably rather than by fluke.

### Evidence Boundaries & Limitations

- **Evidence Boundary**: This source is a practitioner guide rather than a quantitative empirical paper, and the original X post sits behind a login wall preventing direct full-text inspection. Points consistently corroborated across multiple secondary reports center on the task-selection principles, local log directories (`~/.claude/projects/`, `~/.codex/sessions/`), the four-step reconstruction workflow, and dual-direction test-suite verification. **Whether the original post includes additional summary tables, exact task-bank sizes, or leaderboard comparisons could not be verified firsthand and is intentionally omitted.**
- **Engineering Boundaries & Risks**:
  1. **Missing Implementation Artifacts**: Because the original X post is login-gated, any accompanying filtering prompts, redaction scripts, or worked examples cannot be inspected directly; practitioners should pair these principles with public implementations such as [EnvAudit](./envaudit.md) and contemporaneous work *SessionFarmer* (*Harvesting SWE Benchmarks from Wild Vibe Coding Sessions*, Nov 2026).
  2. **Sensitive Data & Privacy Redaction**: Real personal or team session logs routinely contain proprietary code, API keys, internal hostnames, and business data; automated slicing and container packaging must enforce secret scrubbing and anonymization upfront.
  3. **Subjectivity at Slice Boundaries**: In long sessions spanning interleaved sub-goals, cleanly separating "objective pre-error context" from "post-hoc corrective hints" is error-prone—slicing too narrowly creates underspecified unsolvable tasks (0% across all models), whereas slicing too broadly leaks the solution path.
  4. **Task-Modality Scope**: Best suited to terminal and engineering tasks with well-defined filesystem/CLI state and deterministic unit tests. Open-ended creative or aesthetic tasks lacking objective unit tests require preference- or rubric-based methods such as [EvalOpt](https://arxiv.org/abs/2612.02431) or [Soft-SVeRL](./soft-sverl.md).

## 2. Task, Environment & Data Construction

- **Four-Step Loop from Raw Logs to Reproducible Sandboxes (Find → Cut → Setup → Run)**:

| Stage | Core Operations | Key Construction Constraints |
| :--- | :--- | :--- |
| **1. Find** | Scan persistent local agent logs (e.g., Claude Code's `~/.claude/projects/`, Codex's `~/.codex/sessions/`, and other `.jsonl` histories); optionally deploy a helper agent to sweep for multi-turn rework sessions ending in a qualitative leap. | Filter out "underspecified user intent" and "transient external outages"; retain only trajectories where pre-error evidence was complete yet reasoning failed. |
| **2. Cut** | **Begin the slice immediately before the agent's wrong decision and truncate when it delivers the faulty output**; strip away earlier literature browsing, small talk, and unrelated trial-and-error noise to extract the minimal context and initial workspace state. | Balance minimality against self-containment: eliminate distracting history without deleting files or dependency states needed before the failure. |
| **3. Setup** | Package the exact pre-failure code, pinned dependencies, data files, and CLI tools into a standalone Docker container (matching `Terminal-Bench`-style reproducible sandboxes) alongside deterministic unit tests or validation scripts. | **Strict Anti-Hindsight Leak**: Include only cues objectively visible at failure time; never back-propagate post-hoc human corrective hints into the prompt. |
| **4. Run** | Replay the task from the same starting point in a **brand-new clean context (Clean Session)** to confirm the original failure reproduces stably, then benchmark multiple models and harnesses to calibrate difficulty. | If the failure vanishes, investigate missing container setup, stochasticity, or model upgrades; if every model fails, audit the prompt for accidentally omitted prerequisites. |

- **Pre-Release Verifier Co-Validation**: Consistent with contemporaneous *SessionFarmer*, once the container and unit tests are assembled, each task package undergoes two checks—deliberately breaking the reference solution to confirm tests fail, and having an independent blind attempt produce an alternative valid implementation to confirm tests do not overfit rigid coding patterns—ensuring every shipped task is both executable and free of glaring test flaws.

## 3. Takeaways for Benchmark Construction (Builder)

- **Promote Production Coding-Agent Rework Logs to a Tier-1 Task Source**: Beyond scraping static open-source PRs or synthesizing tasks from scratch, plug local and team `.jsonl` coding-agent logs directly into the ingestion pipeline and mine candidates using the conjunction rule `sufficient pre-error cues ∧ explicit user rework ∧ post-correction quality leap` to maximize real-world pain-point density.
- **Standardize a "Pre-Failure Slicing + Immutable Docker Freezing" Pipeline**: Pinpoint the faulty decision turn, snapshot the preceding file tree, tool versions, and objective cues into an immutable container image, and enforce "secret/PII scrubbing" plus "zero hindsight-hint leakage" as mandatory export gates.
- **Use Clean-Session Multi-Model Replays to Purge Flaky & Underspecified Tasks**: Every task carved out of a multi-turn session must be re-run in a memory-free isolated container across models to discard history-dependent flukes and repair tasks rendered unsolvable by overly aggressive slicing.

### Extended Implications for Closed Loops & Evolution

- **A "Production-as-Benchmarking" Continuous Evolution Flywheel**: Every high-value failure surfaced during daily development and ops can be distilled via "Find–Cut–Setup–Run" into a permanent regression task, allowing benchmarks to co-evolve organically with frontier models' real blind spots instead of saturating inside a closed synthetic loop.

## 4. Primary Sources & Provenance

- Collection index: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 5)
- Original post: [X (@JamesZhu1102) — Survival Guide for the Big-Bench Era (大bench时代生存指南)](https://x.com/JamesZhu1102/status/2126350662892138733)
- Access scope: Partially accessible (the original X URL is gated by a login wall and could not be read directly; selection criteria, local log paths, the four-step reconstruction workflow, and dual-direction verification rules were cross-verified across multiple public Chinese technical reports and summary sources, with all unverified task counts and statistics intentionally omitted).
