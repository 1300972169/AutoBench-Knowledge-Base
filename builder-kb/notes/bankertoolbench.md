---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- Task Design
- Sandbox & Runtime
category: 01-finance-benchmark
one_liner: End-to-end IB deliverable benchmark built with 502 bankers using a psychometric blueprint and date-frozen offline MCP sandboxes.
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

## 2. Task, Environment & Data Construction

- **Psychometric Benchmark Blueprint (Construct First)**:
  - Before authoring a single task, the team conducted a stratified **Job Task Analysis (JTA) survey (N=193)** rating workflows across 5 axes (frequency, time spent, error severity, domain depth, and speed importance), an **AI value & willingness-to-pay survey (N=129)**, and **8 sixty-minute in-depth interviews with senior bankers** (322 respondents total). Min-Max normalizing survey weights produced a quantitative target **Blueprint** governing exact quotas across all 100 tasks.
- **High-Bar Four-Expert Quality Control Pipeline (172 Authors & Reviewers; >5,700 Person-Hours)**:
  - Eligibility required at least 2 years of full-time IB experience (average 3.4 years: 47% Analyst, 38% Associate, 12% Director–VP), passing a domain and rubric-authoring exam, and completing a 1-day training workshop.
  - **Four-Expert Loop + Automated LLM Pre-Screening**: (1) Expert 1 writes the prompt (intentionally preserving realistic workplace ambiguity, alongside optional `prompt_context` and `formatting_context` for ablations), creates a Golden Deliverable using the sandbox tools while logging steps, and **runs a baseline AI agent first so targeted rubric items are written by contrasting human gold against real AI failure modes** (assisted by LLM drafts, target category ratios, and templates); (2) Expert 2 reviews with iterative revisions; (3) two final reviewers hold independent single-vote vetoes (either Reject returns the task to step 2); and (4) an **automated LLM QC checker** pre-screens rubric redundancy and atomicity before every human review pass.
- **Standardized Harbor Offline Container & Date-Frozen MCP Environment**:
  - Encapsulated as an internet-disabled `Harbor` Docker sandbox preinstalled with LibreOffice plus `openpyxl`, `xlsxwriter`, `python-pptx`, `reportlab`, `pdfplumber`, `python-docx`, `pandas`, and `matplotlib`.
  - Every task is anchored to a specific **historical date**, exposing only pre-cutoff records through 3 local offline MCP servers: **SEC EDGAR** (10-K/10-Q/8-K filings for ~690 US companies, ~15–20 GB uncompressed), **Market Data Platform** (historical prices, financials, and consensus estimates), and **Company Brand Assets** (corporate logos). This preserves authentic messy traits—such as filing lags and non-standard metrics (`EPS` vs. `Adjusted EPS`)—while guaranteeing long-term reproducibility.
  - Supports standalone offline replay and regrading of existing deliverables via `verifier-eval/run_verifier.py rollout`.

## 3. Takeaways for Benchmark Construction (Builder)

- **AI-Contrasted Fine-Grained Rubric Incubation**: Having domain experts complete the Golden Deliverable and **run a baseline AI agent before authoring rubrics** captures fatal model-specific mistakes humans otherwise take for granted (such as hardcoded Excel values and cross-sheet numerical mismatches).
- **Harbor + Historically Frozen Offline MCP Sandboxes**: Mirroring real financial or enterprise APIs as local offline MCP servers pinned to historical cutoffs preserves messy real-world data characteristics alongside strict temporal reproducibility, while cleanly decoupling agent harnesses from task environments.
- **Four-Expert Veto Pipelines & Zero-Variance Filtering**: Independent dual-reviewer vetoes guarantee solvability and clarity; when repurposing benchmarks for RL or iterative evolution, filtering out zero-reward-variance tasks suppresses gradient noise under sparse rewards.

### Extensions for Closed-Loop Synthesis & Evolution

- **Dense Multi-Dimensional Rubrics as a Climbable Ratchet for Semi-Verifiable Domains**: BTB's Dr. GRPO and DPO experiments confirm that once an Agent-as-a-Judge surpasses ~85% accuracy (Plesner et al., 2026) over hundred-item atomic rubrics, even semi-verifiable deliverable domains yield smooth, non-hacked optimization signals. Meanwhile, its finding that harnesses barely shift quality (≤2 points) while swinging cost and latency by >2× reminds Auto-Research loops to budget per-rollout compute explicitly.

## 4. Primary Sources & Provenance

- Provenance in Material Collection: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 3)
- Paper (arXiv v1, based on BTB v1.0): https://arxiv.org/abs/2604.11304
- Official Code & Harbor Adapter (currently v1.1): https://github.com/Handshake-AI-Research/bankertoolbench
- Open-Source Agent-as-a-Judge Grader (Gandalf): https://github.com/Handshake-AI-Research/gandalf-the-grader
- Hugging Face Dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- Official Leaderboard (v1.1): https://joinhandshake.com/research/benchmarks/bankertool-bench/
