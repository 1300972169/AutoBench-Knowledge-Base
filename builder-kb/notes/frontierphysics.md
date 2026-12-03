---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Task Design
- Behavioral Probing & Filtering
category: 15-math-physics-benchmark
one_liner: 56 end-to-end physics research tasks authored from 42 physicists' own projects via a 182-to-56 dual-review funnel.
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

**English** | [中文](./frontierphysics.zh.md)

> **Overview**: FrontierPhysics (`arXiv:2611.06910`, released 2026-11-04) is an end-to-end physics research benchmark jointly created by BenchFlow and **42 practicing physicists across 26 institutions** including UC Berkeley, Caltech, Harvard, and Stanford. Unlike closed-ended Q&A sets, isolated workflow subtasks, or paper-reproduction benchmarks, all **56 tasks** originate directly from the authors' own real research projects (filtered from **182 submissions** down to **56 accepted tasks** via rigorous dual review; authors average 420 citations, original projects averaged roughly **270 days** and totaled over **8,000 hours**, and 18 tasks correspond to papers published in top venues such as *Nature*, *Nature Comm.*, *PRL*, and *PRX*), spanning **9 physics subfields** across theoretical, computational, and experimental paradigms. Each task supplies only a high-level, PI-style project proposal and a compute/instrument simulation environment without leaking the methodological path, requiring the agent to independently conduct literature review, design a research plan, run experiments or modeling, and deliver both **programmatically verifiable structured numerical results** and a **peer-review-grade research manuscript (`paper.pdf`)**. Across 22 models and 26 configurations (4,364 rollouts), no configuration exceeded 46/168 passes (top performer Claude Opus 5.5 reached only **27.4%**), and manual expert analysis of 168 trajectories revealed that frontier models fail not primarily from lacking physics knowledge (16%) or code execution errors (4%), but from **lack of rigorous reasoning (48%, e.g., circular self-verification)** and **missing expert physical intuition (34%)**.

## 1. Overview

- **Core Positioning (Table 1 Comparison)**: Prior scientific benchmarks fall into three constrained paradigms: (1) closed-ended Q&A or reasoning (CritPt, FrontierScience-Research); (2) isolated workflow subtasks (Terminal-Bench-Science); and (3) paper-reproduction tasks that supply the original paper (PRBench, ReplicationBench, QMP-Bench, directly leaking the problem formulation and solution framework)—or end-to-end attempts that neither originate from the authors' own research nor grade literature review and full manuscripts (NatureBench, PRL-Bench, PhySciBench). FrontierPhysics is the first physics research benchmark that simultaneously combines **first-party original research, no reference paper, evaluation of both literature review and full manuscripts, expert rubrics paired with deterministic verifiers, and full-trajectory manual failure-mode auditing**.
- **Distribution Across 9 Physics Subfields and 3 Research Paradigms (Fig. 4, 56 Tasks Total)**:
  - **By subfield**: Condensed matter physics (12 tasks), atomic, molecular, and optical (AMO) physics (7 tasks), astrophysics (6 tasks), fluid mechanics (6 tasks), statistical physics (6 tasks), quantum information (5 tasks), photonics and imaging (5 tasks), high-energy physics (5 tasks), and chemical physics (4 tasks).
  - **By research paradigm**: Computational physics (**33 tasks**), experimental physics (including simulated apparatus and real experimental data analysis, **17 tasks**), and theoretical physics (**6 tasks**).
- **Anatomy of a Representative Task (`rydberg-ising-critical-point`, Fig. 3b)**:
  - The agent receives a one-page research-group proposal (`proposal.pdf`), a Rydberg atom-array apparatus simulator (`device/`) restricted to simulating small atom counts alongside its manual (`DEVICE.md`), and result/manuscript templates (`result_template.md`, `paper_template/`).
  - The agent must autonomously operate the small-scale simulator to calibrate interaction parameters, construct a theoretical computational model scalable to 21- and 27-atom chains, search the literature to identify the phase-transition universality class and determine the critical point $\Delta_c$ with uncertainties, and submit `/root/result.md` containing 7 key numerical fields together with a complete paper `/root/paper.pdf`.

### Key Findings & Limitations

- **Main Leaderboard (Paper Table 2: 22 models, 26 configurations, 3 runs per task = 168 rollouts each, 10-hour timeout, BenchFlow CLI + Daytona / Azure VM + Lambda GPU)**:
  - **Overall pass rates stay below 30% across the board**: The leader **Claude Opus 5.5 (Claude Code, max)** achieved Overall Pass@1 of **27.4% ± 6.7%** (46/168; Pass@3 **44.6%**; Score **26.0**; deterministic verifier Pass@1 **45.8%**), followed by **GPT-6 Astra (max, Codex)** at **23.2% ± 6.4%** (Pass@3 30.4%; deterministic 39.3%), **GPT-6 Astra (xhigh)** (**19.6%**), **GPT-6.1 Sol** (**19.6%**), **GPT-6.1 Terra** (**14.3%**), **GPT-6 Sol** (**14.3%**), **Claude Fable 5.1** (**11.3%**), and **Gemini 4 Argon (Antigravity)** (**8.3%**, deterministic 31.5%). Among open-weight models, the top performers were **Kimi K3.1 Pro** (6.5%), **GLM-5.3** (4.2%), and **DeepSeek V4.1 Flash** (3.6%).
  - Note: An updated audited leaderboard on the official website (2026-12-02, expanded to 34 configurations / 5,708 rollouts) added **Claude Fable 5.2** at **33.3% ± 7.1%** (56/168), Claude Sonnet 5.5 at **27.4%**, GPT-6.2 Astra at **26.8%**, and Gemini 4 Neon at **23.2%**.
  - **Statistical separability and paradigm differences**: Task-clustered bootstrap analysis (Table 8) shows that the top 4 configurations (Opus 5.5, GPT-6 Astra max/xhigh, GPT-6.1 Sol) are not statistically distinguishable at $p < 0.05$. Theoretical physics is the hardest paradigm (Opus 5.5 11.1%, Astra 5.6%), while computational (28.3% / 25.3%) and experimental physics (31.4% / 25.5%) see higher pass rates.
  - **Cost–performance dynamics (Fig. 5)**: Performance correlates positively with cost overall, with GPT models showing markedly stronger cost efficiency than Claude; within the Claude family, cost inversion appears (Opus 5.5 > Fable 5.1 > Opus 5, where higher spend yielded lower pass rates).
- **Expert Failure Audit of 168 Trajectories (GPT-6 Astra xhigh, 143 failures, multi-label, Fig. 6 & Table 4)**:
  - **The top bottlenecks are reasoning rigor and expert intuition—not knowledge gaps or coding bugs**:
    1. **Lack of rigorous reasoning (`RIG`, 48%, 68/143)**: Characterized by **circular self-verification**—where the model validates its work using verification scripts built on the very same faulty assumptions, guaranteeing that bugs go undetected—as well as missed boundary conditions.
    2. **Lack of expert physical intuition (`INT`, 34%, 48/143)**: Models know textbook concepts yet fail to identify dominant experimental error sources (e.g., ignoring Rydberg decay in AMO setups), repeatedly tuning the wrong knobs during debugging.
    3. **Literature review and synthesis failures (`LIT`, 27%, 39/143)**: Failing to locate key references or to ground the manuscript's motivation and conclusions properly in prior literature.
    4. **Instruction-following failures (`INS`, 26%, 37/143)**: Omitting explicit requirements or implicit assumptions that are self-evident to domain physicists (e.g., "in the nearest-neighbor Rydberg blockade regime" implicitly implying Hamiltonian approximations or post-selection).
    5. By contrast, actual physics formula/concept errors (`PHY`) account for only **16%**, ignoring real-device constraints (`REAL`) **10%**, incoherent reasoning (`COH`) **6%**, tool/code execution errors (`EXE`) only **4%**, scientific writing (`SP`) **2%**, and pure hallucination (`HAL`) **1%**; the audit also surfaced **7% false negatives (`FALSE`, 10 cases)** and **3% rubric-reviewer misjudgments (`RRMIS`, 4 cases)**.
- **Limitations & Scope**:
  1. **Modest sample size**: With 56 tasks total and only 4–12 tasks per subfield, subfield comparisons and separations among top models carry wide confidence intervals.
  2. **Deep trajectory auditing covers a single model**: Because manual inspection of long trajectories with subagents is extremely labor-intensive, the 14-category failure taxonomy and false-negative corrections were completed only on the 168 runs of GPT-6 Astra (xhigh), not across the remaining 21 models.
  3. **Problem formulation remains closed**: Although solution paths are withheld, the research questions themselves are still pre-distilled by physicists rather than testing fully autonomous open-ended problem discovery.

## 2. Task, Environment & Data Construction

- **Strict "182 → 56" Three-Stage Expert Curation & Restart-on-Rejection Funnel (Section 2.2 & Fig. 3a)**:
  1. **General Quality Review**: Strictly verifies **authentic first-party provenance** (requiring paper or patent links, research background, project timeline, and effort—with a hard floor that the author personally worked on the project for **≥2 weeks**). Reviewers scrutinize `task.md` and `rubric.json` for genuine human research thinking and **outright reject tasks or rubrics suspected of being purely AI-generated**.
  2. **Domain Peer Review**: Only physicists whose own submissions have already passed General Quality Review may serve as peer reviewers (47% PhD candidates, 37% PhD holders). Standards are calibrated via **1-on-1 onboarding plus a quality audit of each reviewer's first review**, enforcing a three-item hard checklist:
     - *No Over-Specification*: `task.md` must not spell out domain knowledge or solution paths that a competent researcher should know or derive independently, preserving maximal open-endedness.
     - *Real Physics Insight*: `rubric.json` must encode physical judgments known only to someone who lived through the project, eliminating low-information generic AI-style rubric items.
     - *Empirical Trajectory Vetting (≥3 Local SOTA Runs)*: Task authors must first run at least 3 local trials with a SOTA agent and submit an initial failure-mode report; peer reviewers inspect the trajectories item by item to weed out **unreasonable numerical tolerances** (which falsely reject valid physical models) and **ambiguous instructions**.
  3. **Final Approval by 6 Multidisciplinary Physics PhD Administrators**: Any issue surfaced at any stage sends the task back to the author for revision and **restarts the entire review pipeline from the beginning**. Ultimately, only 56 of 182 submissions (**30.8%**) were merged.
- **Standardized Task Packaging & Heterogeneous Compute Sandboxes (Fig. 3b & Section 3.1)**:
  - Each task is partitioned into three isolated directories: `environment/` (exposed to the agent: `proposal.pdf`, apparatus/experiment simulators, data, manuscript and result templates, Dockerfile), `verifier/` (hidden deterministic verification script `test_outputs.py` and grading specification `rubric.json`), and `oracle/` (hidden reference solution `solve.py`, plus the author's own reference manuscript for 33 tasks).
  - Execution and trajectory logging are orchestrated uniformly via the open-source **BenchFlow CLI**: lightweight tasks (<4 vCPU / 16 GB RAM / 10 GB storage) run in **Daytona cloud sandboxes**, while compute-intensive tasks dispatch to **Azure VM Docker + Lambda GPU API**. Live internet access is permitted for literature search, but **the original source papers corresponding to each task are blocked** to prevent copying the original manuscript.

## 3. Takeaways for Benchmark Construction (Builder)

- **Enforce Provenance Verification, Anti-AI-Slop Rejection, and Reviewer Gating to Defend Domain Depth**: In high-barrier domains like frontier research, binding every submission to ≥2 weeks of verifiable first-party project work, restricting peer reviewers to authors who have already cleared initial screening, and calibrating them with 1-on-1 onboarding and first-review audits (yielding a 30.8% acceptance rate) effectively blocks low-signal, templated AI-generated tasks.
- **PI-Style Proposals + an Explicit "Do Not Spoil Domain Common Sense" Checklist**: Explicitly prohibiting task authors from writing approximations or constraints that seasoned practitioners ought to infer on their own (e.g., omitting reminders about the nearest-neighbor blockade approximation or dominant error sources) is what elevates a benchmark from testing tool execution to measuring genuine scientific intuition and rigor.
- **Mandate ≥3 SOTA Pilot Runs + Initial Failure Reports Before Task Ingestion**: Making reviewer inspection of real SOTA agent trajectories a hard pre-merge gate catches unfair numerical tolerances and hidden prompt ambiguities upfront, sharply cutting post-release task rework.
- **Dual Deliverables (Structured Numbers + Full Manuscript) Prevent Single-Dimension Shortcuts**: Requiring both machine-verifiable quantitative outputs and a complete argumentative manuscript maintains a hard objective floor while still measuring literature synthesis, error analysis, and depth of scientific reasoning.

### Extended Implications for Closed Loops & Evolution

- **Beware of Circular Self-Verification (`RIG`, 48%) Inside Automated Task-Generation Agents Too**: FrontierPhysics' central finding—that frontier agents routinely "verify" their work using scripts built on their own flawed assumptions—is a sharp warning for AutoBench Builders. If an automated synthesis loop lets the same agent author the problem, write the reference solution, and write the verification tests, it will readily fall into circular self-verification. Breaking this shared-assumption loop requires **independent external physical/analytical baselines, human author reference artifacts, or heterogeneous reviewer agents**.

## 4. Primary Sources & Provenance

- Collection entry: [15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md) (Item 1)
- Paper (arXiv): https://arxiv.org/abs/2611.06910 (PDF: https://arxiv.org/pdf/2611.06910)
- Official project page & live audited leaderboard: https://www.benchflow.ai/frontierphysics
- Evaluation infrastructure (BenchFlow CLI): https://github.com/benchflow-ai/benchflow
- Verification scope: Primary sources verified directly (full-text reading of the 41-page `arXiv:2611.06910v1` PDF including Appendices A–H, plus the official `benchflow.ai/frontierphysics` portal).
