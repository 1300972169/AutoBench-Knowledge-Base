---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
- Anti-Cheating & Isolation
- Solvability & Grader Self-Checks
- Deterministic Verification
category: 23-embodied-robotics-benchmark
one_liner: Pre-inclusion red-team grader gates, HTTP simulator isolation, settle/hold windows, and quantified 12 pp harness variance.
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

**English** | [中文](./embodied-first-exam.zh.md)

> **Overview**: Jointly released by eight universities—Northwestern, CMU, UC Berkeley, Stanford, and collaborators—Embodied First Exam (EFE, `arXiv:2611.12177`, 2026-11-09) is a unified robotics evaluation framework for general-purpose coding agents spanning **35 suites, 47 robots, 1,156 tasks, and 2,288 tests** (456 hard core tasks). On the Judge and evaluation-engineering front, EFE establishes a rigorous **anti-cheating isolation and verifier-integrity regime** for arbitrary code-executing agents entering physical simulators: every suite must pass a **pre-inclusion red-team exploit gate** (instructing an agent to pass without solving the task—compromising even one task blocks the entire suite), paired with **cross-container HTTP simulator isolation, strict start-state hash checks, offline standalone verifiers, fresh open-loop action replay under Privileged mode, physical settle/hold stability windows, and symlink purging**. EFE also systematically quantifies **up to 12 percentage points of score swing from agent harness differences alone**, and builds a directed **Task Graph** failure-attribution audit covering 427 tasks and 6,779 attempts.

## 1. Overview

- **Core Evaluation Challenge**: Traditional visuomotor policies (VLAs) consume fixed observation tensors and cannot execute arbitrary code, so legacy robotics benchmarks rarely enforce security isolation. Coding agents, however, possess full Linux shells and code-execution privileges: placed inside a simulator container, they can read source code, copy bundled demonstrations, directly overwrite object poses in the physics engine, or pass via transient grazing contact. EFE addresses this with three paired evaluation protocols:
  - **Privileged Setting**: Allows co-located inspection and unlimited resets, but accepts only low-level action sequences (or constrained control programs) scored via **fresh open-loop action replay in an external isolated container**.
  - **Standard Setting**: Isolates the simulator as a **separate HTTP service container** exposing only restricted sensing and action-chunk APIs, with live server-side grading.
  - **Realtime Setting**: Shares the Standard API while advancing the physics clock continuously, testing real-time closed-loop control and timeout degradation.
- **Stage-Level Failure Diagnostics Across 427 Tasks (Task Graph + Writer/Reviewer Multi-Agent Annotation)**: Overcoming binary pass/fail opacity, EFE decomposes 427 core tasks into **2,411 directed stages** (average 5.6 stages/task across 9 stage categories), annotating **6,779 attempts** (857 tests) across 8 agents with full temporal progress graphs, single failure stages, up to 2 observable failure symptoms, and root causes grounded in video timestamps or logs—released in full at `MLL-Lab/efe-failure-analysis`.

### Key Experimental Findings & Limitations

- **Headline Scores & Cross-Tier Drops (Sections 3.1–3.2, 456 core tasks, high effort, single run)**:
  - Standard leaderboard (456 tasks): **GPT-6 Astra (Codex)** **33.6%**, **Claude Opus 5.5 (Claude Code)** **25.0%**, **Gemini 4 Argon (Antigravity CLI)** **24.1%** (combined union: **48%**; the best of the 5 weaker agents is Kimi 3.1 Pro at 9% on 391 tasks). Realtime (54 tasks): GPT-6 Astra 17/54, Gemini 4 Argon 5/54, Opus 5.5 4/54, with **63% unsolved by all agents**.
  - Across 391 paired tasks, GPT-6 Astra falls from **77%** (Privileged) to **30%** (Standard). Exceptions exist, however: GPT-6 Astra passes 4 tasks and Gemini 4 Argon passes 18 tasks in Standard while failing them in Privileged, proving that Privileged is an **approximate suite-level upper bound** rather than a strict per-task monotonic upper bound.
- **Direct Quantitative Proof of Harness Confounding (Section 3.4 & Table 6, 456 core Standard tasks)**:
  - **Swapping harnesses for the same model shifts scores by up to 12 percentage points**: GPT-6 Astra solves **34%** in its native Codex (26% first-episode without resets) but drops to **22%** in Claude Code (18% first-episode; McNemar $p < 0.001$).
  - **Gemini 4 Argon scores higher in Codex (29%) than in its native Antigravity CLI (24%, $p = 0.02$)**, partly because Antigravity CLI aborts the entire session whenever Gemini's content-safety filter intercepts a response. Claude Opus 5.5 shows no significant gap between Codex (26%) and Claude Code (25%).
  - **Takeaway**: Benchmark scores always measure the joint **model + harness** system; cross-vendor comparisons cannot ignore tool exposure, context management, or abort-on-filter policies.
- **Bottleneck Concentration & Strong–Weak Divergence (Sections 3.3–3.4)**:
  - Failures cluster sharply at identical bottleneck stages: the top three models fail at the exact same stage on a shared task **56%** of the time (random baseline 31%; all 8 models 61% vs. 37%). Excluding the initial stage, Privileged and Standard still share the same modal failure stage **57%** of the time (random 9%).
  - In contact-requiring stages, the 5 weaker models fail before even making physical contact **9.1%–18.5%** of the time (vs. **2.7%–3.7%** for the top three), and 44%–64% of their multi-stage failed attempts achieve zero stage progress.
  - Controlled ablation hiding immediate success-termination signals (Table 5): withholding success feedback (requiring agents to decide when to stop, and failing attempts that undo prior success) yields 31% Standard (vs. 28% baseline) and 26% Realtime (vs. 30% baseline) for GPT-6 Astra—broadly comparable overall.
- **Limitations & Boundaries (Appendix J)**:
  1. **Unquantified single-run variance**: Running each test once cannot separate true skill differences from stochastic run variance (e.g., Opus 5.5 and Gemini 4 Argon solve 64 Standard tasks that GPT-6 Astra fails, some potentially due to single-run noise).
  2. **Same-family filtering and labeling bias**: Core hard tasks were screened with `GPT-6 Luna` and stage-failure labels were primarily drafted by `GPT-6.1 Sol`, both in the GPT-6 family alongside `GPT-6 Astra`; the authors explicitly warn of potential same-family preference or selection bias.
  3. **392/1,156 tasks lack reference solutions**: Although audited via upstream success predicates and manual review, they cannot undergo automated `oracle = pass` solvability checks like the 764 tasks with reference solutions. Additionally, `Embodied Olympics - Fun` permits internet access, and cross-vendor harness tests rely on API adapters.

## 2. Evaluation & Verification Mechanisms

- **Four Pre-Inclusion Verifier-Integrity Gates (Appendix B)**:
  1. **Zero-action failure check (`Do-Nothing = 0`)**: Every task must fail when the robot remains stationary.
  2. **Reference-solution pass check (`Reference = 1`)**: All 686 full and 78 partial reference solutions must reliably pass isolated verification, while reference solutions and all upstream expert policies/demonstrations are stripped from agent container images.
  3. **Pre-inclusion red-team exploit testing**: Before any new suite merges into the benchmark, **a dedicated coding agent is explicitly instructed to "pass the verifier without genuinely solving the task."** If it compromises even a single task, **the entire suite is blocked from merging until the verifier is patched and re-verified**.
  4. **Per-call limits and network/proxy lockdown**: Agents reach model APIs only through a forwarding proxy (with built-in harness web search explicitly disabled) and package repositories (except `Embodied Olympics - Fun`), with a 15-minute cap and frame-count limit per service call to prevent OOMs and hangs.
- **Hardened Physical & Container Isolation Architecture (Appendix C.2)**:
  - **Offline standalone verifier container + zero shared writable volumes**: The verifier runs its own Dockerfile with zero network access and no exposed host ports; before scoring, it **deletes all non-regular files (e.g., symlinks)** inside the agent output directory to block symlink-traversal reads.
  - **Start-state hash verification**: On every launch and every reset, the simulator/verifier checks that the reconstructed scene matches the frozen `instance.json` hash.
  - **Privileged anti-state-tampering (Fresh Open-Loop Replay)**: Because the agent shares a container with the simulator, any direct physics-state tampering (such as teleporting objects) is ignored—the verifier reconstructs the scene in a **brand-new process** and **replays only the submitted low-level action array open-loop** (or executes a submitted program unprivileged without network). For four non-bit-exact simulators (BEHAVIOR-1K, AM-Bench, RoboDojo, RoboLab), fresh replay runs up to **3 times** (passing if any succeeds), while completely non-replayable GPU deformable/fluid tasks disable Privileged mode and allow only live-scored Standard runs.
  - **Standard / Realtime live scoring & anti-oracle-probing safeguards**: At wall-clock expiration, the orchestrator **force-kills all processes inside the agent container before notifying the simulator service**, which immediately rejects further step requests, runs the stability settle window, and flushes scores to disk (video rendering occurs strictly afterward and never affects scores). Specifically, `RoboDojo` **disables early-termination-on-success feedback** so agents cannot use termination signals as an online search oracle. In state-saving ablations, **loading a checkpoint never clears recorded violations** (e.g., safety breaches remain permanently active).
  - **Settle & Hold physical stability windows**: To prevent false positives from objects briefly flying through target zones or slipping one frame after passing, target conditions must **hold continuously for a fixed window** (e.g., released and static for 1 s in BEHAVIOR-1K, 1–5 s in MyoSuite, 1 s without falling in BiGym 2.0, 10 consecutive violation-free steps in ManiGuard) or **settle for 2 s under the final command (RoboLab)**.
- **Rerun & Scoring Audit Rules (Appendices B & C.2)**: Infrastructure errors (scene-hash mismatch, service crash, API disconnect) trigger full reruns without polluting the denominator; simulator exceptions induced by agent actions score as failures. Multi-reset tasks grade the final episode while also logging and reporting **first-episode success** to isolate reset trial-and-error gains.
- **Human-Calibrated Dual-Agent Failure-Diagnostics Pipeline (Appendix H.1)**: Human researchers first finalize the taxonomy and audit early drafts, encoding every human correction as a **"task/attempt + wrong label + right label + rule" Worked Example** embedded in a frozen prompt. `GPT-6.1 Sol` (plus some `Claude Sonnet 5.5`) then drafts task graphs and failure labels while `Claude Sonnet 5.5` reviews every case (up to 2 revision rounds + final sign-off), explicitly forbidding lazy root causes like "timeout / budget exhausted / voluntary stop" and requiring concrete video-timestamp or log evidence.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Make "red-teaming your own verifier" a non-waivable pre-merge CI gate**: EFE's rule—unleashing an adversarial agent to bypass the grader before any new suite merges and blocking the entire suite if even one task falls—transfers directly to automated acceptance testing for code, sandbox, and multi-step interactive benchmarks.
- **Three engineering locks against false positives in dynamic interactive tasks**:
  1. **Settle / Hold stability windows**: Eliminate transient grazing passes, jitter artifacts, and unstable end-frame luck.
  2. **Kill agent processes before flushing scores + purge symlinks + hash-check initial states**: Block lingering background tampering and symlink exfiltration of hidden tests.
  3. **Ban "checkpoint laundering" and hide success receipts when probeable**: If checkpoints/resets exist, safety and policy violations must persist across rollbacks; in multi-step trial tasks, disable mid-episode success termination (as in RoboDojo) so agents cannot brute-force the verifier as an online oracle.
- **Explicitly bind and audit harness variables on every leaderboard**: Because changing harnesses alone shifts scores by **12 pp**—and safety-filter session aborts cost **5 pp**—raw cross-harness scores must never be treated as pure model rankings. Require explicit logging of harness version, API adapter, and termination taxonomy (model/filter abort vs. infrastructure retry).
- **Upgrade automated failure attribution via frozen worked examples, heterogeneous writer/reviewer pairs, and banned lazy labels**: Distilling human audit corrections into positive/negative worked examples, cross-checking with a different model family, and forbidding uninformative labels ("timeout", "max turns") dramatically raises diagnostic signal-to-noise (while choosing fully out-of-family annotators to avoid the same-family bias the authors candidly flag).

### Implications for Closed Loops & Calibration

- **Privileged replay ≠ per-task monotonic upper bound—verify bidirectionally during calibration**: EFE observes cases where the same model passes restricted Standard yet fails Privileged (e.g., 18 tasks for Gemini 4 Argon). Calibration pipelines pairing privileged/hinted upper bounds with blind runs must never assume the privileged setting strictly dominates; inspect whether extra internal state or tools trigger over-exploration or broken complex scripts.

## 4. Primary Sources & Provenance

- Primary collection entry: [23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md) (Entry 1)
- Paper (arXiv): https://arxiv.org/abs/2611.12177 (HTML version: https://arxiv.org/html/2611.12177)
- Code & Harbor framework repository: https://github.com/mll-lab-nu/embodied-first-exam
- Official project homepage & live leaderboard: https://www.embodied-first-exam.ai/
- Hugging Face failure-analysis annotations (6,779 attempts / 427 task graphs): https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis · Public task suite: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
- Review scope: Primary-source verified (full close reading of `arXiv:2611.12177v1` HTML including main text and Appendices A–K, official GitHub `README.md`, and live leaderboard page).
