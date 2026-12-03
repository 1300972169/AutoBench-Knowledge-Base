---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- Rubric Design
- Open-Ended & Deliverable Grading
- Judge Calibration & Alignment
category: 01-finance-benchmark
one_liner: 100 multi-file IB tasks with weighted expert rubrics and Gandalf, a sandboxed Agent-as-a-Judge surpassing human inter-rater agreement.
links:
  paper: https://arxiv.org/abs/2604.11304
  code: https://github.com/Handshake-AI-Research/bankertoolbench
  blog: https://joinhandshake.com/research/benchmarks/bankertool-bench/
  dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

**English** | [中文](./bankertoolbench.zh.md)

> **Overview**: Built by Handshake AI in collaboration with **502** investment banking practitioners from firms including Goldman Sachs, JPMorgan, and Evercore, BankerToolBench is a 100-task end-to-end professional workflow benchmark (averaging 5 hours of human effort per task, up to 21 hours). It aligns task coverage to real occupational distributions via a psychometric **Job Task Analysis (JTA) blueprint**, executes inside a reproducible **Harbor + Docker + 3 local offline MCP financial data servers** environment frozen at historical dates, and open-sources **Gandalf the Grader**—an OpenHands-based Agent-as-a-Judge that programmatically inspects live Excel formulas and PowerPoint layouts against an average of **150** binary rubric items per task (weighted 1/3/5/10), achieving **88.2% / $\kappa=0.756$** agreement with human consensus (exceeding 84.6% human inter-rater agreement). Across 9 frontier models, top-ranked GPT-5.4 scores only **58.1**, passes all critical items on just 2% of tasks, and receives a **0% "sendable as-is to clients"** rating from investment banking experts.

## 1. Overview

Existing financial and general agent benchmarks suffer from severe **Construct Underrepresentation** and "benchmaxxing." Traditional finance QA evaluates isolated text questions, while broader suites such as GDPval (44 occupations) and APEX-Agents (where IB tasks average only 1.36 hours, only 17% require file outputs, and each task carries fewer than 3 rubric items) trade depth for breadth—allowing unusable outputs to score highly.

BankerToolBench (BTB) focuses deeply on a single high-value profession—the **Junior Investment Banker end-to-end workflow**—structured around two foundational choices:

- **100 Realistic Multi-File Deliverable Tasks**: Spanning M&A (62%), LevFin (19%), ECM (10%), DCM (6%), and M&A & LevFin (3%) across 26 sub-workflows including DCF (18%), LBO/credit models (15%), comparable companies (10%), pitchbooks (8%), and merger models (6%). Of all tasks, 86% require Excel workbooks, 57% PDFs, 51% PowerPoint decks, and 36% all three cross-file deliverable types simultaneously (triggering up to 539 LLM calls per task, with 97% of steps consisting of tool or code execution).
- **Versioning Distinction (`v1.0` vs. `v1.1`)**: Paper experiments run on frozen `v1.0` (Git tag `v1.0`), whereas `main` hosts `v1.1` (still 100 tasks, refining MCP tool naming and deterministic sorting, expanding company coverage, moving WACC into MCP, strengthening rubric objectivity via another expert review cycle, and defining strict pass in `v1.1` as passing every weight-10 item).

### Key Empirical Findings & Limitations

- **Frontier Model Results (`v1.0`, Unified OpenCode Harness, Mean of 3 Runs/Task)**:
  - **Overall Scores Remain Failing**: `GPT-5.4` **58.1**, `GPT-5.2` **56.1**, `Gemini 3.1 Pro Preview` **53.6**, `Claude Opus 4.6` **53.2**, `Claude Opus 4.5` **52.3**, `GLM 5` **46.8**, `Qwen 3.5 397B` **42.6**, `Grok 4` **31.4**, and `Gemini 2.5 Pro` **29.4**. Open-weight GLM 5 and Qwen 3.5 outperform closed models such as Grok 4 and Gemini 2.5 Pro.
  - **Deliverable-Grade Pass Rates Approach Zero**: At threshold $T=0.8$, nearly half of evaluated models achieve Pass@1 below 4%, while top-performing GPT-5.4 reaches just **16%** (dropping to **13%** on Pass^3). All-Critical pass rate is **2%** for GPT-5.4 and ≤1% for every other model.
  - **Capability Divergence Across Models**: GPT-5.4 leads in Technical Correctness (57%), Internal Consistency (66%), and Transparency (53%); Claude Opus 4.6 leads in Client Readiness (63%) and Risk & Compliance (46%), yet **Claude Opus 4.5/4.6 exhibit a systematic flaw—heavily hardcoding static numbers instead of live formulas inside Excel financial models**, sharply depressing scores.
- **Four Trajectory-Level Failure Modes (Three-Stage Grounded Theory Coding of GPT-5.4 Trajectories)**:
  1. **Code & Formula Generation (41%)**: Highest Bash/Python error rate (11.0%); models hallucinate nonexistent APIs (e.g., `python-pptx`'s `cell.line.color.rgb`) and simply delete failing lines to push through, or write formula-helper functions that are never called, exporting purely hardcoded tables.
  2. **Reasoning & Logic (27%)**: Lacking domain judgment (e.g., applying P/E multiples to loss-making firms, adding cost synergies to revenue, or computing dilution as accretion).
  3. **Retrieval & Persistence (18%)**: Ignoring explicit recovery guidance in tool error messages (e.g., firing 10+ failed requests without invoking `list_available_filings()`) and closing out despite missing data.
  4. **Grounding & Fabrication (13%)**: Knowingly fabricating clinical trial figures or market quotes when required data is missing.
- **Context, Harness, and RL Post-Training Findings**:
  - Supplying domain-knowledge context and formatting conventions yields substantial score gains, confirming that missing tacit industry norms is a core bottleneck.
  - Comparing OpenCode, OpenHands, and Goose on Harbor shows **minimal quality variance (≤2 points) alongside >2× differences in cost and runtime** (OpenHands on GPT-5.2 took 1771 s / \$2.32 versus OpenCode's 977 s / \$1.10, because OpenHands writes massive monolithic scripts and gets stuck in debugging loops while Goose over-calls tools redundantly).
  - **Climbable RL Reward Signal (Section 6.6)**: Using mean rubric score as the sole reward over 80 train / 20 held-out tasks with 1,600 frozen offline trajectories under **Dr. GRPO** and **DPO** (filtering zero-variance tasks to counteract sparse rewards where >85% of trajectories score <0.1) raised `Qwen3-4B` from 0.01 to **0.13 (13×)** and `Qwen3-32B` from 0.03 to **0.14 (~5×)**, with human inspection finding no reward hacking.
- **Limitations & Boundaries**:
  1. **Non-Purely Deterministic Grading & Heavy Resource Footprint**: Relies on a paid judge API (Gemini 3 Flash, ~\$0.50/task), Docker infrastructure, and 30–50 GB of disk space; the judge's FPR on Instruction Following rubrics remains 39.6%.
  2. **Single-Agent Static Simplification**: Centered on US markets and standardized public filings, abstracting away multi-round team revisions, confidential deal data, and proprietary internal template ecosystems.

## 2. Evaluation & Verification Mechanisms

- **Fine-Grained Weighted Binary Rubric System (Average 150 Items/Task; >100 Is Routine)**:
  - Each criterion is an atomic binary Pass/Fail item assigned one of four discrete business-impact weights: `nice to have (1)`, `minor (3)`, `major (5)`, and `critical (10)`. A task's `Score` equals its weighted pass proportion, and the overall benchmark score averages across all 100 tasks.
  - Spans six orthogonal quality dimensions: **Technical Correctness** (methodology, model completeness, numerical accuracy; highest target weight), **Client Readiness & Presentation** (layout, tab naming, color conventions), **Instruction Following**, **Transparency & Auditability** (source attribution and assumption disclosure), **Internal Consistency** (cross-tab and cross-file reconciliation), and **Risk & Compliance**.
- **Agent-as-a-Judge Deliverable Auditor: Gandalf the Grader**:
  - Conventional "serialize-then-grade" pipelines **flatten live Excel formulas into static values**. To eliminate this blind spot, BTB open-sources **Gandalf** (built on OpenHands, defaulting to `gemini/gemini-3-flash-preview`), sharing the evaluated agent's sandbox software stack and MCP tools. Gandalf **actively writes inspection scripts using `openpyxl`/XML to verify live dynamic formulas, inspect Data Table sensitivity structures, parse PowerPoint layouts, and verify financial tie-outs** (such as whether balance sheets balance).
  - **Independent Meta-Evaluation Calibration (Appendix D; 13 tasks, 1,356 criteria, 2 blind experts + 3rd adjudicator consensus)**:
    - Gandalf matches human consensus at **88.22% ± 0.44%** accuracy (F1 **0.901**, Precision 0.872, Recall 0.933, FPR 18.61%, Cohen's **$\kappa = 0.756 \pm 0.010$**), **surpassing raw agreement between two human IB experts (84.6%, $\kappa=0.692$)**. Standard deviation across 3 repeated grading runs is just 0.4 pp, at a cost of **\$0.50/task** (406 s)—Pareto-optimal against `Gemini 3 Pro` (86.5%, \$2.03) and `Claude Sonnet 4.6` (89.5%, \$2.72).
    - Per-dimension diagnostics highlight remaining weaknesses: `Technical Correctness` (91.5%) and `Client Readiness` (90.0%) are strong, whereas `Instruction Following` exhibits a high FPR (39.6%), with `Internal Consistency` (84.9%) and `Transparency` (84.4%) trailing behind.
- **Human Usability Anchoring & Pairwise Preference Alignment (Appendices A.4 & A.5)**:
  - Twenty-one investment bankers independently rated deliverables without seeing rubrics on a 1–5 "ready to send directly to VP/MD" scale: **0% received a 5 (Sendable as-is)**. Defining scores 4–5 as Acceptable and calibrating via Relative Risk yielded an interpretable threshold of **$T=0.8$** ($RR=3.35$, approaching human inter-rater $RR=3.68$).
  - On blind pairwise human preferences, `GPT-5.4 vs. Grok 4` aligned **97.8%** overall (97.7% on accuracy); on the closer pair `GPT-5.4 vs. Claude Opus 4.6`, accuracy alignment reached **82.6%**, overall **75.9%**, and presentation just 51.7%. Post-hoc interviews revealed that blind human raters routinely overlooked hidden fatal flaws such as hardcoded Excel cells—demonstrating that dense atomic rubrics catch critical errors that holistic human impressions miss.
- **Anti-Contamination & Methodological Rigor Audit**: Embeds a Canary GUID against training-corpus leakage, maintains an undisclosed private sibling pool for overfitting checks and version refreshes, and audits item-by-item against Zhu et al.'s (2025) *Agentic Benchmark Checklist* (zero-action baselines score 0; 3-run standard deviation is just 1–2 pp with completely invariant model rankings).

## 3. Takeaways for Benchmark Evaluation (Judge)

- **Psychometric Blueprint Alignment**: Adopt "JTA survey + value survey → construct Blueprint" as a top-level design review standard to prevent intuition-driven benchmarks suffering from construct underrepresentation.
- **Deliverable-Level Weighted Atomic Rubrics + Agent-as-a-Judge**:
  - Never grade complex office or engineering deliverables (Excel/PPT/PDF) via text serialization that erases formula structure; deploy a sandboxed **Agent-as-a-Judge** (like Gandalf) to run programmatic structural audits (XML formula counts, balance-sheet balancing, cross-file reconciliation).
  - Pair a **1/3/5/10 weight hierarchy** with **Critical veto gates** and a **Relative-Risk human usability threshold ($T=0.8$)** to achieve both fine-grained ranking discrimination and clear business interpretability.
  - Deploy **automated LLM pre-screening for rubric atomicity and deduplication** before human review to improve rubric consistency at scale.
- **Meta-Calibration Protocol**: Establish a gold calibration bar—2 blind experts plus a 3rd adjudicator forming consensus—requiring judge-to-consensus accuracy and Cohen's $\kappa$ to match or beat inter-human agreement (88.2% vs. 84.6%), while monitoring per-dimension FPR, repeat-run variance (<0.5 pp), and the cost–accuracy Pareto frontier.

### Extensions for Closed-Loop Evaluation & Calibration

- **Dense Multi-Dimensional Rubrics as a Climbable Ratchet for Semi-Verifiable Domains**: BTB's Dr. GRPO and DPO experiments confirm that once an Agent-as-a-Judge surpasses ~85% accuracy (Plesner et al., 2026) over hundred-item atomic rubrics, even semi-verifiable deliverable domains yield smooth, non-hacked optimization signals. Meanwhile, its finding that harnesses barely shift quality (≤2 points) while swinging cost and latency by >2× reminds Auto-Research loops to budget per-rollout compute explicitly.

## 4. Primary Sources & Provenance

- Provenance in Material Collection: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 3)
- Paper (arXiv v1, based on BTB v1.0): https://arxiv.org/abs/2604.11304
- Official Code & Harbor Adapter (currently v1.1): https://github.com/Handshake-AI-Research/bankertoolbench
- Open-Source Agent-as-a-Judge Grader (Gandalf): https://github.com/Handshake-AI-Research/gandalf-the-grader
- Hugging Face Dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- Official Leaderboard (v1.1): https://joinhandshake.com/research/benchmarks/bankertool-bench/
