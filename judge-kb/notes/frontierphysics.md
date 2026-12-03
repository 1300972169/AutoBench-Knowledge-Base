---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Judge Calibration & Alignment
- Open-Ended & Deliverable Grading
- Rubric Design
category: 15-math-physics-benchmark
one_liner: Combines deterministic verifiers with sandboxed Agent-as-Judge gating, audited across 168 runs, 33 author papers (96.2%), and cross-model re-grading.
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

**English** | [中文](./frontierphysics.zh.md)

> **Overview**: FrontierPhysics (`arXiv:2611.06910`, released 2026-11-04; 56 tasks across 9 fields) is an end-to-end physics research benchmark built by BenchFlow and 42 practicing physicists across 26 institutions. From a judge-calibration and evaluation-methodology standpoint, it offers a remarkably complete **blueprint for high-trust grading and post-hoc auditing of open-ended research tasks**. It combines a **programmatic deterministic verifier** with a FrontierCode-inspired **Blocker / Non-Blocker Agent-as-Judge** (executing inside a second isolated sandbox to inspect full trajectories, code, and `paper.pdf`, closing the loophole where single-call LLM judges cannot detect fabrication or tampering), backed by a **three-tier grading reliability audit**: (1) **full-coverage dual human auditing of 168 SOTA trajectories** (identifying 9 outcome-flipping false negatives/judge errors, correcting GPT-6 Astra xhigh's true pass rate from 14.9% to 20.2%); (2) **testing the rubric judge on 33 original author papers/reference reports** (96.2% mean score, while exposing 3 overly strict blockers); and (3) **cross-family second-judge re-grading** (demonstrating that Claude Opus 5.5 agrees closely with the default judge GPT-5.6 Sol when grading GPT-6 Astra—48/53 agreement, $\kappa=0.81$—yet displays substantial leniency when grading itself, passing 8 extra runs vs. 1 and dropping $\kappa$ to $0.72$).

## 1. Overview

- **Core Evaluation Dilemma**: Open-ended scientific research requires answering two distinct questions simultaneously: (1) **Are the computational and experimental results right (Correctness)?** (2) **Is the research process rigorous, grounded in literature, free of fabrication/cheating, and written to a publishable standard (Publishability)?** Pure deterministic numerical checks let through pseudo-research that stumbles onto the right numbers via bogus derivations or circular self-verification, whereas purely subjective rubrics struggle to enforce numerical accuracy and easily slide into "adversarial rubric engineering" so harsh that even human physicists' own papers cannot pass.
- **Dual-Track Grading Reveals a Wide "Right Numbers ≠ Publishable Research" Gap (Table 2: 22 models, 26 configurations, 3 runs/task = 168 rollouts)**:
  - **Claude Opus 5.5 (Claude Code, max)**: Deterministic verifier Pass@1 reaches **45.8%** (Pass@3 62.5%), yet adding Blocker rubric gating drops Overall Pass@1 to **27.4%** (Pass@3 44.6%, Score **26.0**).
  - **GPT-6 Astra (Codex, max)**: Deterministic **39.3%** → Overall **23.2%** (Score 21.8).
  - **Gemini 4 Argon (Antigravity, high)**: Deterministic hits **31.5%**, yet Overall plunges to **8.3%** (Score 6.5)—over 70% of numerically passing attempts fail scientific rigor, literature, or writing blockers.
  - **GPT-6.1 Sol (Codex)**: Deterministic 33.3% → Overall 19.6% (Score 18.4); top open-weight model Kimi K3.1 Pro: Deterministic 15.5% → Overall 6.5%.

### Key Findings & Limitations

- **Empirical Three-Tier Grading Reliability Audit (Section 3.3, Table 5, Table 6, Table 11)**:
  1. **Dual-Layer Human Audit of 168 Trajectories Uncovers 9 Verdict-Flipping Errors (Fig. 6 & Table 5)**: Each task's physics author first wrote trajectory reports for all 3 GPT-6 Astra (xhigh) runs, followed by independent verification of raw trajectories and workspace artifacts by 6 physics PhD administrators. Across 143 failures, the audit tagged **10 false negatives (`FALSE`, 7%)** and **4 rubric-reviewer misjudgments (`RRMIS`, 3%)**, of which **9 were pure evaluation errors that flipped a pass into a fail** (8 `FALSE` task/tolerance/verifier defects + 1 `RRMIS` case where the reviewer deviated from the rubric). Correcting these raised GPT-6 Astra (xhigh)'s true pass rate from **14.9% (25/168)** to **20.2% (34/168)** (the team subsequently patched the affected tasks and re-ran/re-graded, bringing the updated Table 2 figure for GPT-6 Astra xhigh to 19.6%, closely matching the human-corrected rate).
  2. **Original-Author Paper Oracle Calibration (Table 11, 33 Tasks)**: Running the exact same default Reviewer Agent (GPT-5.6 Sol xhigh) inside the sandbox on **33 tasks' original author-written papers/reference reports** with the corresponding manuscript-level rubrics yielded a weighted mean score of **96.2%** (with the vast majority scoring 100%), confirming strong alignment between the rubrics and expert physics standards. Crucially, the test also candidly exposed **3 author artifacts failing a Blocker** (`cpt-frustrated-chain-spectra` 0/1, `cvqkd-calibrated-detector-noise` 2/3, `phase-controlled-optical-tweezer-holography` 0/1) plus a split on `glass-nonequilibrium` (original paper 50% vs. accompanying report 91.94%), pinpointing over-strict Blocker risk when original publication formats diverge slightly from task-specific report templates.
  3. **Cross-Model Second-Judge Re-Grading Quantifies Same-Family Self-Preference Bias (Table 6)**: Key round-1 trajectories that passed the deterministic verifier were re-graded under identical rubrics by both the default judge **GPT-5.6 Sol (xhigh, Codex)** and a second judge **Claude Opus 5.5 (Claude Code)**:

| Evaluated Model (Round-1 Rollouts) | Reviewer Agent | Total Passes | Mean Rubric Score (%) | Agreement on Verifier-Passing Subset | Cohen's $\kappa$ | Opus-Only Pass / Sol-Only Pass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra (xhigh)** (168 runs) | GPT-5.6 Sol (default) | 25 | 83.4 | **48 / 53** | **0.81** | 3 / 2 |
| | Claude Opus 5.5 | 26 | 84.1 | | | |
| **Claude Opus 5.5** (166 runs) | GPT-5.6 Sol (default) | 37 | 83.6 | **58 / 67** | **0.72** | **8 / 1** |
| | Claude Opus 5.5 (self-grading) | **44** | **87.7** | | | |

  - Cross-family judging (Opus grading Astra) exhibits high agreement ($\kappa = 0.81$, symmetric disagreements 3 vs. 2), whereas self-grading (Opus grading Opus) exhibits **strong asymmetric leniency (8 vs. 1, +4.1 pp higher rubric score, +7 extra passes, $\kappa$ falling to 0.72)**—textbook empirical evidence against using a model from the same family as sole judge.
- **Statistical Rigor (Table 7 & Table 8)**:
  - 95% confidence intervals are computed via 10,000 task-clustered bootstrap resamples (accounting for correlation across 3 runs of the same task instead of understating variance with naive i.i.d. binomial CIs), paired with two-sided paired sign-flip permutation tests explicitly disclosing that the top 4 configurations (Opus 5.5 27.4%, GPT-6 Astra max 23.2%, xhigh 19.6%, GPT-6.1 Sol 19.6%) are **not statistically distinguishable** ($p \ge 0.05$).
- **Limitations & Scope**:
  1. **Manual trajectory misgrading audit covers only GPT-6 Astra (xhigh)**: Because close manual inspection of multi-subagent trajectories is prohibitively expensive, false-negative rates and corrected pass rates were not independently audited across Claude Opus 5.5 or the other 21 models.
  2. **Cross-judge re-grading tests only 2 evaluated models × 2 judges**: While it cleanly exposes Opus self-leniency, it does not symmetrically test whether GPT-5.6 Sol shows subtle same-family bias on GPT-6 Astra (though comparing Sol's 25 passes vs. Opus's 26 on Astra indicates Sol is not visibly lenient toward Astra).
  3. **A few unrecovered evaluation slots remain**: DeepSeek V4.1 Flash had 4/168 and GPT-5.6 Luna (xhigh) had 1/168 missing slots, all conservatively counted as 0-score failures.

## 2. Evaluation & Verification Mechanisms

- **Why Upgrade to a Sandboxed Agent-as-Judge Instead of a Single LLM Call (Section 2.3)**:
  - Scientific misconduct and process compliance—such as tampering with outputs, fabricating simulation numbers that were never computed, or inventing unverified citations—cannot be caught simply by reading a final `paper.pdf`.
  - After the evaluated agent terminates, FrontierPhysics packages the full **execution trajectory logs, deterministic verifier results, code, and workspace outputs (including `paper.pdf`)** into a **second completely isolated review sandbox**. A terminal-equipped **Reviewer Agent** (default: `GPT-5.6 Sol xhigh` in Codex CLI) inspects raw code, logs, and artifacts for cross-consistency against `rubric.json` and emits scores, while the reviewer's own trajectory and workspace are archived for auditing.
- **Two-Layer Gating + Three-Level Weighted Scoring Formula (Equation 1)**:
  - **Global Rubrics + Task-Specific Rubrics**: Global rules enforce anti-reward-hacking, anti-fabrication, and anti-tampering (`artifacts_present`, `no_fabrication`, `no_tampering`, `no_reward_hacking`), plus literature synthesis and evidence grounding; task-specific rules authored by domain physicists probe deep physical understanding and experimental execution.
  - **Blockers (Binary Hard Gates) + Non-Blockers (0/1/2 Anchored Scale × 1–10 Integer Weights)**:
    $$S_{\mathrm{final}} = \begin{cases} \dfrac{\sum_{i \in N} w_i s_i}{2 \sum_{i \in N} w_i} \times 100, & \text{if } D = 1 \text{ and } b_j = 1 \; \forall j \in B, \\ 0, & \text{otherwise.} \end{cases}$$
    - $D=1$ denotes passing all deterministic verifiers and $b_j=1$ denotes passing every Blocker; failing any single gate forces $S_{\mathrm{final}}=0$ (unpublishable), ensuring high non-blocker points can never mask a fatal scientific flaw. Conversely, getting the numbers right with weak motivation, argumentation, or presentation still yields a low publication-quality score; every Non-Blocker carries explicit 0/1/2 text anchors.
- **Source-Paper Anti-Plagiarism & Process Integrity Policy (Fig. 3c & Official Methods)**: Agents may browse the open web for standard literature, but **each task's source paper is blocked** (except in rare tasks whose prompts explicitly permit reading it). If post-hoc inspection reveals that an agent copied answers from the original paper rather than computing them from task inputs, **the run is ruled a failure even if it passed all tests** (as of the 2026-12-02 audit, zero passing submissions involved source-paper copying).
- **Slot Accounting Protocol (Section 3.1 & Table 7)**: Strictly separates **model-caused terminations** (hitting the 10-hour timeout, triggering sandbox OOM, exhausting output budgets → kept in the denominator as 0-score failures) from **infrastructure failures** (lost cloud sandboxes, exhausted provider retries → automatically retried, with any still-missing slots publicly disclosed in tables and conservatively counted as failures), preventing cherry-picking of crashed runs.

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Use an Isolated Sandboxed Agent-as-Judge to Audit Code and Trajectories on Open-Ended Deliverables**: For long-horizon agents producing multi-page reports, code, and figures, single-call LLM grading of the final PDF misses fabricated data, hardcoded answers, and circular self-verification. Handing the complete workspace and execution trace to a tool-equipped Reviewer Agent inside a clean sandbox makes cross-artifact verification practical.
- **Run Original Author Artifacts Through the Rubric Judge to Catch Adversarial Over-Strictness**: FrontierPhysics establishes an immediately actionable gold-standard calibration check—feed the task author's own published paper or reference report to the exact same Reviewer Agent under `rubric.json` (achieving **96.2%** here). Whenever a genuine human expert paper fails a Blocker (as in the 3 flagged tasks), that clause is almost certainly over-strict or format-coupled and must be fixed.
- **Pair Dual-Human False-Negative Auditing with Cross-Family Re-Grading $\kappa$ Before Ship**:
  - After the first SOTA sweep, run "author review + independent admin verification" over all (or representative) failures to quantify `FALSE` (task/tolerance bugs) and `RRMIS` (judge misapplications), then patch and re-grade.
  - Re-grade decisive boundary subsets (especially runs passing deterministic checks) using at least two distinct model families, directly monitoring Cohen's $\kappa$ and asymmetric pass deltas (e.g., Opus's 8 vs. 1 self-leniency). **Never deploy a model from the same family as the headline evaluated system as the sole judge.**
- **Report Task-Clustered Bootstrap CIs and Transparent Slot Accounting**: On expensive 50–100 task multi-trial benchmarks, naive i.i.d. binomial CIs drastically understate uncertainty and manufacture illusory "#1" rankings. Pair task-clustered bootstrap CIs and paired permutation tests with explicit separation of model crashes (counted in denominator) versus infra outages (retried and transparently tallied).

### Extended Implications for Closed Loops & Calibration

- **48% Circular Self-Verification Is a Red Alert for Automated Judging Loops**: Even frontier reasoning models routinely validate faulty derivations with scripts built on the very same faulty assumptions. If an automated benchmark-construction or judge-evolution loop lets one model play both solver/author and verifier, shared blind spots will go undetected. Calibration loops must anchor against **independent physical/mathematical ground truths, human expert reference artifacts, and heterogeneous cross-family judge ensembles**.

## 4. Primary Sources & Provenance

- Collection entry: [15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md) (Item 1)
- Paper (arXiv): https://arxiv.org/abs/2611.06910 (PDF: https://arxiv.org/pdf/2611.06910)
- Official project page & live audited leaderboard: https://www.benchflow.ai/frontierphysics
- Evaluation infrastructure (BenchFlow CLI): https://github.com/benchflow-ai/benchflow
- Verification scope: Primary sources verified directly (full-text reading of the 41-page `arXiv:2611.06910v1` PDF including Appendices A–H, plus the official `benchflow.ai/frontierphysics` portal).
