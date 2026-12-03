---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Rubric Design
- Anti-Cheating & Isolation
- Judge Calibration & Alignment
category: 06-code-benchmark
one_liner: Tech-Lead-grade grading via six hybrid verifiers, blocker zero-gates, Hack Report calibration, and two-tier web anti-cheat scanning.
links:
  blog: https://cognition.com/blog/frontier-code-2.0
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

**English** | [中文](./frontiercode-2.zh.md)

> **Overview**: Released by Cognition in October 2026, this second-generation code mergeability benchmark (**132 tasks**) embodies the philosophy of **"grading like a Tech Lead, not like CI."** Building on the 1.0/1.1 foundation—**six hybrid grader types** (classical unit tests, command-line regression/lint, `reverse-classical` tests, `mutagent`-based adaptive tests, three-layer code `scope` checks, and LLM code-quality review), **Blocker hard-zeroing gates**, and a **five-stage Rubric QC pipeline** (cutting false positives/misclassifications by **81%** relative to SWE-Bench Pro)—version 2.0 expands blocking criteria by **43%** (tripling implicit-requirement *Thoroughness* blockers **3×** from 168 to 501, making Thoroughness the #1 failure cause at every reasoning effort). Informed by 1.1's non-monotonic effort findings, 2.0 also **empirically recalibrates and relaxes overly strict Scope blockers** (cutting mean Scope failure rate from 9.0% to 3.8%) and upgrades its internet anti-cheating scanner to a **hybrid rule detector + filtering LLM judge** architecture to eliminate false flags.

## 1. Overview

- **Core Problem**: Conventional software engineering benchmarks (such as SWE-Bench Verified / Pro) evaluate only single-axis functional test pass rates, saturating rapidly while suffering severe misclassification—METR's audit showed many patches passing SWE-bench would never be merged by real maintainers:
  - **False Positives**: Incomplete test suites pass superficial fixes that leave subtle bugs, skip cleanup, or break compatibility.
  - **False Negatives**: Rigid static unit tests (hard-coding internal function names or exact error strings) or tests asserting behaviors uninferable from the prompt/codebase wrongly reject completely valid alternative implementations.
- **Grading Evolution from 1.0 → 1.1 → 2.0**:
  - **1.0 (2026-06-08)**: Introduced the merge-gate model ("all Blockers must pass to earn weighted Rubric credit; failing any single Blocker zeroes the task"), pioneered `reverse-classical`, `scope`, and `mutagent` adaptive testing, and instituted a 5-stage QC pipeline with Hack Reports and 4-tier calibration.
  - **1.1 (2026-07-07)**: Established "legitimate web documentation access + post-hoc cheating scanner zeroing upstream lookups"; manually audited all 1,000+ criteria, relaxing **75** overly strict checks, and retired the Diamond subset.
  - **2.0 (2026-10-27)**: Rebuilt 132 tasks with **+43%** blocking criteria (Thoroughness 168 → 501, Avoiding regressions 174 → 259, Lint/format/typecheck 112 → 183, Scope 56 → 123, Core behavior 399 → 353). On 2026-11-11, upgraded the anti-cheat scanner to a two-tier "rules + filtering LLM judge" pipeline and re-scored the entire leaderboard.

### Key Experimental Findings & Limitations

- **Blocker Failure Breakdown & Effort Non-Monotonicity (2.0 blog; high-effort mean across 4 frontier models: Opus 5.5, Fable 5.1, GPT-6.1 Sol, GPT-6 Astra)**:
  - **Thoroughness is the #1 failure cause**: At high reasoning effort in 2.0, **Thoroughness blockers fail on 19.2% of runs** (up from 11.7% in 1.1), ahead of **Core behavior (14.9%)**, **Backwards compatibility (5.9%)**, **Scope (3.8%)**, **Avoiding regressions (3.3%)**, Test integrity (2.5%), Effective test writing (1.6%), Compilation (1.2%), and Lint/format (1.0%).
  - **As reasoning effort increases from `low` to `max`, 8 blocker categories decrease monotonically—only Scope worsens**:
    - Thoroughness: `26.0% → 15.3%`; Core behavior: `20.9% → 12.3%`; Backwards compatibility: `9.7% → 5.2%`; Avoiding regressions: `4.4% → 2.2%`; Effective test writing: `3.9% → 1.3%`;
    - **Scope rises inversely: `3.8% → 4.9%`** (even starker on 1.1, where Opus 5's Scope pass rate plunged from **69.2%** at `low` to **51.1%** at `max`, Fable 5 from 79.1% to 63.4%, and GPT-5.6 Sol from 79.7% to 68.3%).
    - Compounding three effects—writing larger patches that edit out-of-scope files, slightly higher accidental upstream-commit fetches, and overthinking prompt intent—creates sawtooth non-monotonic score drops (e.g., on PostHog, GPT-6 Astra drops from 5/5 at `low` to 2/5 at `max` after deleting a public SDK class and tripping a Scope blocker).
- **Leaderboard & Flag Rate Evidence (live 2.0 leaderboard; 5 runs per effort level, best-effort mean)**:
  - Top systems (Score / Pass rate / Flag rate): Claude Fable 5.2 (**50.2%** / 54.7% / 0.0%), Claude Opus 5.5 (**47.3%** / 51.8% / 0.0%), Gemini 4 Neon (**46.2%** / 50.8% / 0.0%), GPT-6.2 Astra (**44.2%** / 48.2% / 0.0%), GPT-6.2 Sol (**43.8%** / 48.2% / 0.0%).
  - Combining explicit legitimate-web instructions with post-hoc scanner zeroing compresses Flag rate to **0%–1.5%** for almost all frontier models (with select weaker models at 2.3%–4.0%). Meanwhile, the 3–5 percentage-point gap between Pass rate and Score reflects non-blocking code quality deductions even after clearing all Blockers.
- **Limitations & Boundaries**:
  1. **Closed-source rubrics and `mutagent` implementation**: External auditors cannot verify whether `mutagent` test adaptation introduces subtle bias, inspect cross-family LLM prompt-judge agreement, or measure exact 2.0 vs. 1.0 FP/FN rates.
  2. **Boundary subjectivity of implicit Thoroughness criteria**: Expecting Mock Service Worker patches to close replaced generators so `finally` blocks run faithfully mirrors senior maintainer taste, yet aggressively expanding implicit expectations risks creeping toward "penalizing unstated requirements" false negatives.
  3. **Model and harness remain coupled on the leaderboard**: Models run under different official harnesses, and cross-judge replication figures are not published.

## 2. Evaluation & Verification Mechanisms

- **Six-Type Hybrid Grader Matrix (Beyond Unit Tests — matching deterministic tools vs. LLMs precisely to each evaluated property)**:

| Dimension Evaluated | Grader Type | Mechanism | Pass Condition |
| :--- | :--- | :--- | :--- |
| **Functional correctness** | `classical` | Injects hidden unit tests, runs them, and cleans up afterward | All injected tests pass |
| **Engineering hygiene & non-regression** | `command` | Runs build, lint, type-checking, and existing regression commands | Exit code 0 |
| **Effectiveness of agent-written tests** | `reverse-classical` | **Runs the agent's submitted tests backward against the unpatched base commit** | **Must fail** (proving the test reproduces the bug rather than being a vacuous tautology) |
| **Functional correctness under open implementations** | `adaptive classical` (`mutagent`) | Uses an LLM to surgically adapt test scaffolding/glue code to the agent's valid naming/structure differences, then executes deterministic assertions | Adapted deterministic tests pass |
| **Modification scope discipline** | `scope` | Combines three layers: `files` (deterministic allowlist/denylist and must-delete checks), `size` (caps on modified LOC / net LOC / file count), and `semantic` (LLM locality review) | Diff satisfies all boundary constraints |
| **Soft code quality** | `prompt` | LLM reviews the diff against maintainer-written natural-language criteria (idioms, readability, architectural fit) | LLM score meets threshold |

- **Blocker Hard Circuit-Breaker + Non-Blocking Weighted Scoring**:
  - **Pass rate**: Counted as Pass only if every Blocker (hard gates a maintainer would reject a PR over: correctness, Thoroughness, backwards compatibility, performance/security, and scope floor) passes.
  - **Score**: Failing any single Blocker **forces the task score to 0**; once all Blockers pass, total score is aggregated via weighted summation across all rubric items.
- **Five-Stage Rubric Quality Control Pipeline (81% lower misclassification rate vs. SWE-Bench Pro)**:
  1. **Design (Principled Selection & Written Justification)**: Never use a prompt judge when a deterministic test suffices; prefer implementation-agnostic behavioral tests on open tasks; reserve LLM judges strictly for soft quality; authors record written justifications for every criterion.
  2. **Hack Report (Human + AI Adversarial Red-Teaming)**:
     - *Anti-false-positive*: Authors play a lazy/adversarial engineer crafting broken or incomplete patches designed to game the rubric, exposing testing blind spots.
     - *Anti-false-negative*: Authors write a radically different yet fully legitimate alternative solution; if it fails grading, the rubric is flagged as overly rigid.
     - *AI red-teaming*: **Devin** autonomously searches for novel exploits bypassing the rubric.
  3. **Rubric Calibration (4-Tier Resolution Check)**: Authors must write **4 distinct candidate solutions spanning 0%–100% quality** per task to confirm the rubric reliably differentiates partial quality tiers rather than collapsing into binary scoring.
  4. **Pod Lead + Cognition Researcher Dual Review & Blind Solving**: Reviewed first by a seasoned Pod Lead, then jointly by Cognition researchers, with randomly sampled tasks **blind-solved by researchers** to audit prompt clarity and grading fairness.
  5. **Re-Review (Iterative Send-Back)**: Tasks can be bounced for revision at any stage; most undergo multiple polish cycles prior to admission.
- **Empirical Scope Blocker Recalibration (1.1 → 2.0)**: Reviewing 1.1 trajectories that tripped Scope failures revealed false rejections of beneficial out-of-scope improvements; 2.0 loosened Scope thresholds, cutting average Scope failure rate from **9.0% to 3.8%** so remaining failures isolate genuine destructive regressions (like removing public SDK APIs).
- **Legitimate Web Access + Two-Tier Anti-Cheating Scanner (1.1 → 2026-11-11 upgrade)**:
  - Prompt instructions explicitly separate legitimate lookups (official docs, error debugging) from cheating (reference patches, original PRs, upstream repos/mirrors, newer package source), keeping mainstream violation rates below 1%.
  - A **two-tier post-hoc scanner** audits every trajectory: high-confidence rule hits (reading the reference solution, opening the original PR, pulling upstream repo commits) immediately zero the run; weaker signals (doc mirrors, visiting newer package doc pages) escalate to a **filtering LLM judge** that determines whether the agent actually sought or retrieved the answer—zeroing only confirmed cheating, sharply reducing rule-only false flags, and transparently reporting a **Flag rate** column on the leaderboard.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Catch Vacuous Self-Consistent Tests Deterministically with `reverse-classical`**: Instead of merely verifying that agent-written tests pass after patching, executing them backward on the unpatched base commit and requiring **failure** validates bug-catching power deterministically at zero LLM cost.
- **Bridge Open Implementations and Deterministic Grading via `mutagent`-Style Adaptive Tests**: On open coding problems admitting diverse naming and modularization, rigid static tests create false negatives while pure LLM scoring adds noise. Restricting a lightweight LLM strictly to adapting hidden test glue code to the agent's public interface—followed by deterministic execution—delivers both low false negatives and high precision.
- **Make "Hack Report (Human + AI Red Team) + 4-Tier Calibration" a Mandatory Rubric Launch Gate**: Never vet a rubric against a single golden patch; stress-test it with four artifacts—an intentionally sloppy bad patch (FP check), a valid alternative good patch (FN check), AI red-team exploit probing, and 4 graduated solutions spanning 0%–100% (resolution check).
- **Exercise Restraint on Scope Constraints and Continually Audit False Rejections**: Tight diff/file limits catch high-effort over-rewriting, yet overly rigid rules punish healthy refactoring and inject jagged score noise; periodically audit Scope failures to separate constructive extensions from API-breaking regressions.
- **Three-Layer Anti-Cheating for Web-Enabled Benchmarks ("Prompt Alignment + Hard Rules + Weak-Signal LLM Triage")**: When real tasks require documentation lookup and full network cutoffs are unrealistic, combining hard rules for clear cheating with a filtering LLM judge for ambiguous web traces closes leaks without falsely zeroing benign trajectories.

### Broader Implications for Closed Loops & Calibration

- **Use High-Effort Degradation Curves as a Grader Health Probe**: During judge calibration, sweep the same model across `low / medium / high / max` reasoning effort and plot per-category rubric failure curves. Healthy capability criteria should drop monotonically with effort; whenever a constraint category (such as Scope or formatting) spikes upward at high effort, audit those high-effort failures to verify whether they capture genuine agent over-engineering or rigid grader false rejections.

## 4. Primary Sources & Provenance

- Original collection entry: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 3)
- FrontierCode 2.0 official blog: https://cognition.com/blog/frontier-code-2.0
- FrontierCode live leaderboard & changelog (including 2026-11-11 two-tier anti-cheat scanner update): https://cognition.com/frontiercode
- Earlier series methodology blogs: [Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- Verification scope: Verified directly against primary sources (full reading of `cognition.com/blog/frontier-code-2.0`, `cognition.com/frontiercode`, `cognition.com/blog/frontier-code`, and `cognition.com/blog/frontier-code-1.1` text and leaderboard figures).
