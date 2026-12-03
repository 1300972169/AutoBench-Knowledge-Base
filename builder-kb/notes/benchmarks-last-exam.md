---
title: "Benchmarks' Last Exam"
short_name: "Benchmarks' Last Exam"
year: 2026
authors: "Benchmarks' Last Exam Lab (James Zhu, Zekki Cat)"
tags:
  - Difficulty & Anti-Saturation
  - Task Design
  - Sandbox & Runtime
category: 19-auto-benchmark
one_liner: "Audits 749 tasks across 8 benchmarks and 86 lifespans, showing 2026 half-life fell to 3.8 months and only new environments resist saturation."
links:
  paper: https://arxiv.org/abs/2611.27622
  code: https://github.com/ZekkiCat/Benchmarks-Last-Exam
  blog: https://benchmarks-last-exam.com/
---

# Benchmarks' Last Exam

**English** | [中文](./benchmarks-last-exam.zh.md)

> **Overview**: Benchmarks' Last Exam (BLE; website `benchmarks-last-exam.com`, inaugural synthesis paper `arXiv:2611.27622`, public report repository `ZekkiCat/Benchmarks-Last-Exam`) is a long-term benchmark quality-auditing and meta-analysis initiative launched by Benchmarks' Last Exam Lab (James Zhu, Zekki Cat). Under a unified "Prompt–Environment–Grader tripartite contract" and `C1–C5` defect taxonomy, its inaugural milestone performs task-level quality audits across **8 frontier benchmarks, 749 tasks, and 767 public model evaluations**, accompanied by **lifespan and half-life tracking across 86 major percentage-scored benchmarks (2020–2026)**, **4 domain-coverage studies**, and three mechanism deep dives (**SkillsBench**, **Terminal-Bench-Science**, and **FrontierPhysics**). From a benchmark-construction (Builder) perspective, it yields three hard empirical constraints: (1) **static authoring has fallen behind model iteration**—the median effective lifespan of new 2026 benchmarks before hitting the 75% saturation ceiling dropped to **8.2 months** (with a half-life of just **3.8 months**), and 4 of 5 static difficulty-hardened v2 releases exceeded 71% on day one; only **changing the task environment and opening the problem space** multiplies lifespan; (2) **brute-force scaling depresses valid-task yield**—compact, focused, or iteratively revised suites achieve a **39.6%** acceptance rate, **2.2×** that of large-scale, synthetic-API, or crowdsourced initial releases (**18.4%**), while chasing difficulty for its own sake induces severe disciplinary sparsity (TB-Science's 70 tasks cover only **9.0%** of 591 ANZSRC subtopics, and 87.1% collapse into Python computation); and (3) **low-cost contract patching beats rebuilding from scratch**—fixing `C1/C2` prompt and ground-truth misalignments raises primary-defect-free coverage from 46.2% to 76.6%, adding `C3–C5` container isolation and namespace fixes reaches 91.1%, and extracting patches into fresh containers cuts `C4` leakage from 14.7% to **2.7% (a 5.5× reduction)**.

## 1. Overview

- **Core Problem (Benchmark Authoring Crisis under Goodhart's Law)**: When leaderboard scores become targets for post-training and model selection, any misalignment among the Prompt, Environment, and Grader is amplified. Rather than auditing single suites in isolation, BLE connects **quality auditing (749 tasks / 8 benchmarks)**, **lifespan tracking (86 benchmarks / 2020–2026)**, **coverage and sparsity analysis (ANZSRC taxonomy mapping)**, and **mechanism teardowns (SkillsBench / FrontierPhysics)** into an empirical evidence base for benchmark construction and maintenance.
- **Task-Level Quality Audit Across 8 Benchmarks and 749 Tasks (`arXiv:2611.27622` Table 1)**:

| Benchmark (Locked Version) | Grading Architecture | Sampling Design (Pool Size) | Audited Tasks | Accepted | Doubtful | Refused | Public Top Score |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **AA-Omniscience v1.1** | Closed-form Q&A | Stratified sample (300) | 100 | **98 (98.0%)** | 1 (1.0%) | 1 (1.0%) | 68.4% |
| **HLE-Diamond** | Closed-form Q&A | Stratified sample (1,000) | 100 | **87 (87.0%)** | 8 (8.0%) | 5 (5.0%) | 69.1% |
| **TB-Science v0.1.0** | Agentic execution | Full census (70) | 70 | **31 (44.3%)** | 5 (7.1%) | 34 (48.6%) | 64.8% |
| **GDP.pdf** | Document rubric | Full census (100) | 100 | **40 (40.0%)** | 13 (13.0%) | 47 (47.0%) | 32.6% |
| **DeepSWE v1.1** | Agentic execution | Full census (113) | 113 | **41 (36.3%)** | 15 (13.3%) | 57 (50.4%) | 74.1% |
| **Harvey LAB** | Document rubric | Stratified sample (2,010) | 100 | **20 (20.0%)** | 9 (9.0%) | 71 (71.0%) | 13.1% |
| **AutomationBench 1.0.6** | Agentic execution | Stratified sample (600) | 100 | **19 (19.0%)** | 10 (10.0%) | 71 (71.0%) | 77.8% |
| **Terminal-Bench 4.0** | Agentic execution | Full census (66) | 66 | **10 (15.2%)** | 6 (9.1%) | 50 (75.8%) | 67.2% |
| **Total (8 suites / 767 evals)** | **3 architectures** | **4 full + 4 sampled** | **749** | **346 (46.2%)** | **67 (8.9%)** | **336 (44.9%)** | — |

### Key Empirical Findings & Limitations

- **Benchmark Lifespans and Half-Lives Have Fallen Below the Authoring Cycle (2026-11-23 Study; 86 Percentage Benchmarks, Unified 75% Saturation Ceiling)**:
  - Setting a unified **75%** saturation ceiling (human-authored benchmarks typically carry 5%–15% noise, and once top scores cross 75% frontier model gaps compress to ~3 points, entering the noise floor), BLE tracks consumption speed via **effective lifespan** (release to first 75% breach) and **half-life** (time to close half of the remaining headroom to 75%):

| Release Period | Tracked Benchmarks | Median Effective Lifespan (to 75%) | Median Half-Life (Half Headroom to 75%) |
| :--- | :---: | :---: | :---: |
| **2020–2022** | 5 | 22.2 months | 15.0 months |
| **2023–2024** | 31 | 15.9 months | 9.7 months |
| **2025** | 18 | 9.7 months | 9.3 months |
| **2026** | 32 | **8.2 months (−63%)** | **3.8 months (−75%)** |

  - Conventional high-quality benchmarks require **6–12 months** from scoping to release, meaning the median effective lifespan of 2025–2026 benchmarks now falls inside the authoring cycle itself, and half-lives have compressed to under 4 months (e.g., MMLU lasted 25.4 months, MATH 38.3 months, and GPQA Diamond 12.5 months, whereas ARC-AGI-2 lasted 8.7 months and AIME 2025 just 2.1 months).
  - **Task structure nearly doubles lifespan**: Multimodal/video (**9.7 months**) and knowledge/general reasoning (**11.8 months**) saturate fastest, while frontier math/science (**17.5 months**), software/tool agents (**17.7 months**), and coding/software engineering (**20.9 months**) last nearly twice as long; among 8 clinical/professional rubric benchmarks, only 1 has crossed 75% to date.
  - **12 v1→v2 iteration pairs**: Of 5 static difficulty-hardened upgrades, **4 exceeded 71% on release day** (HumanEval+ 79.3% on day one; MMLU-Pro 72.5% on day one and 0.6 months to 75%; IFBench 71.4% on day one and 4.8 months to 75%; CritPt v2 Hard 71.5% on day one). By contrast, **changing environments and opening the problem space** markedly extends longevity (VisualWebArena remains at a 54.0% top score after 28.7 months; GAIA-2 injects mid-run dynamic email/calendar shifts and sits at 57.0% after 7.7 months; FrontierMath Tier 4 open research problems extended lifespan from 15.9 to 17.5 months).
  - **Beware two forms of "false longevity"**: Among 43 benchmarks still below 75%, **8 have gone over 6 months without evaluating new frontier models**; others have artificially depressed ceilings caused by defective tasks or broken graders (original SciCode stalled at 66.9%, whereas SciCode-Verified jumped to **92.2%** on the exact same models after test-script fixes).
- **Versioned Iteration and Compact Focus Significantly Increase Task Validity (`arXiv:2611.27622` Fig. 5c)**:
  - Closed-form Q&A benchmarks revised after community error reporting (AA-Omniscience v1.1, HLE-Diamond) achieve **92.5%** (185/200) validity.
  - Across the 6 multi-step suites, overall validity is **29.3%** (161/549, still yielding 161 reusable high-difficulty tasks). **Compact, focused, or harness-revised suites** (TB-Science v0.1, GDP.pdf, DeepSWE v1.1) achieve **39.6%** validity (112/283), significantly outperforming **large multi-domain, synthetic-API, or crowdsourced initial releases** (Harvey LAB, AutomationBench 1.0.6, TB 4.0) at **18.4%** (49/266; **2.2×**, $P = 4.6 \times 10^{-8}$).
- **Coverage Sparsity and the "Hard for Hardness's Sake" Trap (2026-11-10 TBS Sparsity Study)**:
  - Mapping Terminal-Bench-Science v0.1.0's 70 tasks onto the **591** detailed ANZSRC 2020 subtopics covers only **53 (9.0%)** (even the theoretical single-task-per-subtopic ceiling is only 70/591 = 11.8%); **8 of 20 fields (40%)** contain only 1–2 tasks (6 contain just 1 task), and **41 of 53 covered subtopics (77.4%)** have only a single task. Removing defective and doubtful items shrinks valid coverage further to **17 fields / 29 subtopics**.
  - **Severe workflow homogenization**: 61/70 (**87.1%**) reference solutions rely on Python computation, and 44/70 (**62.9%**) boil down to parameter estimation/inference (23), prediction/classification/ranking (11), or image/signal processing (10)—software-engineering-flavored computation problems wearing 20 disciplinary labels.
- **Limitations & Boundaries**:
  1. Comparisons across isolation tiers and release styles are observational cross-benchmark associations (domains and authoring workflows differ across suites); direct within-benchmark A/B re-runs measuring exact leaderboard shifts after patching are not yet included.
  2. Each flawed task is assigned to a single primary defect category (`C1–C5`) to prevent double-counting, leaving co-occurring secondary defects uncounted separately, and the 4 sampled benchmarks carry Clopper-Pearson sampling confidence intervals.
  3. Paper Sections 5–6 state that structured CSVs and plotting scripts are archived in `ZekkiCat/Benchmarks-Last-Exam`, but as of the verification date (2026-12-03), the public `main` branch primarily hosts bilingual Chinese/English PDF report sets without yet syncing the raw CSVs and code scripts.

## 2. Task, Environment & Data Construction

- **Tripartite Contract (Prompt–Environment–Grader) and Upstream Misalignment**:
  - BLE formalizes each task as a three-way contract: the **Prompt** must specify an achievable goal along with every naming, formatting, and constraint requirement enforced during scoring; the **Environment** must provide complete dependencies, attachments, and an isolated runtime without exposing reference material; and the **Grader** must accept every compliant solution while rejecting defective ones.
  - The 749-task audit shows that **`C1` (111 tasks: reference answer or grading logic errors) + `C2` (117 tasks: implicit scoring requirements omitted from the prompt) together account for 67.9% (228/336) of all confirmed defects**—reaching **94.9%** (112/118) in document-rubric suites. Typical authoring mistakes include reverse-engineering rigid rubrics from a single exemplar so reasonable additions are penalized (GDP.pdf `gdp-064` penalizes an agent for explaining why an age bracket was excluded; Harvey LAB `extract-labor-employment` demands extracting a Slack winking emoji that does not exist in the attachment), arithmetic errors in reference solutions (GDP.pdf `gdp-060` writes 1,000 bps instead of 100 bps), and unspecified array or symmetry orderings (TB-Science `si-fracture-fbc`).
- **SkillsBench Case Study: How Filtering Incentives Systematically Manufacture "Pseudo-Gains" (2026-11-12 Study)**:
  - Auditing the full source code of all 87 SkillsBench tasks alongside 3,132 official scores across 18 configurations reveals that of the officially reported **+16.6 pp** average Skill gain (33.9% → 50.5%), **roughly 79% (13.1 pp)** stems from two authoring contaminations: (1) **27 tasks place mandatory scoring rules exclusively inside the Skill while omitting them from the task prompt** (18.4% without Skill → 51.6% with Skill, contributing 10.3 pp / 62.1%—e.g., `earthquake-plate-calculation` requires 10-meter accuracy while disclosing the `EPSG:4087` projection only in the Skill; `sec-financial-report`'s reference script omits 15 commas to produce the erroneous figure `2451`, and the Skill bundles the same buggy script, yielding 0/54 without Skill vs. 68.5% with Skill); and (2) **12 tasks bundle near-complete solution scripts inside the Skill** (contributing ~2.8 pp). On the **30-task clean subset** after stripping both contaminations, the average Skill gain plunges from **16.6 pp to 2.1 pp** (41.9% → 44.0%, with 7/18 configurations actually declining).
  - **Structural root cause**: The authoring pipeline bundled "prompt + verifier + reference solution + Skill" into a single submission and **filtered out candidate tasks that failed to open a score gap between with-Skill and without-Skill runs** (whittling 400 submissions down to 87 tasks). The path of least resistance for contributors to pass acceptance was tightening the verifier and stashing unspecified hard constraints inside the Skill. A self-check in PR #948 even found that 12/87 reference solutions failed their own tests (10 imported code directly from the Skill directory), yet maintainers reverted merged bug fixes in PR #1028 to preserve leaderboard comparability.
- **Execution Environment & Container Isolation Set the Leakage Ceiling (`arXiv:2611.27622` Fig. 5b)**:
  - Comparing 4 sandbox runtime architectures on `C4` (grading bypass and answer leakage):
    1. **Shared terminal container** (TB 4.0, TB-Science; agent shares container lineage with test fixtures/reporting channels): confirmed `C4` reaches **14.7% (20/136)** (e.g., `vf2-speedup-networkx` can forge pass signals over inherited pipes; `dna-storage-codec` exposes test-generation rules locally).
    2. **Mutable mock-API sandbox** (AutomationBench 1.0.6): confirmed `C4` is **9.0% (9/100)** (e.g., relabeling an unsent draft as sent to pass verification).
    3. **Isolated fresh `git diff` verification container** (DeepSWE v1.1; extracts only the submitted patch into a fresh network-isolated container before mounting private tests): `C4` plunges to **2.7% (3/113; a 5.5× reduction, $P = 8.4 \times 10^{-4}$)**, with remaining cases caused solely by failing to reset test files across consecutive test rounds.
    4. **Read-only mount + external artifact grading / static offline evaluation** (Harvey LAB, GDP.pdf, HLE-Diamond, AA-Omniscience v1.1): confirmed `C4` is **0.0% (0/400)**.
- **How "Hard for Hardness's Sake" Undermines Authenticity and Maintainability**:
  - In the TBS study, BLE observes that forcing authors to perpetually escalate difficulty whenever new models solve prior tasks exhausts domain experts and pushes tasks away from authentic scientific workflows. The FrontierPhysics analysis further demonstrates that verifying only alignment with authors' original manuscripts (33 manuscripts scored 96.2%) without guarding against pretraining exposure (public PhD theses; 4 dev tasks published with answers and rubrics) leaves a low top score (27.4%) entangled with both method-locking and contamination risks.

## 3. Takeaways for Benchmark Construction (Builder)

- **Build Anti-Saturation Through New Environments and Open Problem Spaces—Not Harder Static Questions**:
  - With 2026 benchmark half-lives down to 3.8 months and 4 of 5 statically hardened v2 suites exceeding 71% on day one, Builders should prioritize **multi-step execution environments, visual/multimodal grounding, mid-run dynamic events (like GAIA-2), and realistic multi-file long-horizon deliverables** (coding and agentic benchmarks sustain ~18–21 month lifespans, nearly double static Q&A), rather than manufacturing "new versions" by adding distractor choices or obscure static trivia.
- **Institutionalize "Tripartite Contract + Independent Blind Solving + Reserved Namespaces" as Authoring CI Gates**:
  - **Eliminate `C1/C2` upstream via independent blind solving (cutting 67.9% of defects at the source)**: Before freezing prompts and rubrics, require independent contributors or frontier agents who have never seen the reference solution or rubric to solve tasks from the public prompt and attachments alone; for every reasonable solution that fails, either document the constraint explicitly in the prompt or delete the undocumented rule.
  - **Physically decouple solve containers from grading containers from day one**: Export only a minimal `git diff` or declared deliverable set into a fresh, network-isolated container before mounting hidden tests (immediately cutting `C4` exploits by 5.5×), reserve dedicated namespace prefixes for hidden test files/functions, and preserve documented paths to eliminate Go/Python symbol collisions (`C5`).
- **Guard Against Selection-Incentive Distortion and Single-Bundle Submissions**:
  - Heed the SkillsBench cautionary tale: any benchmark comparing aided vs. unaided conditions (Skills, tools, context) must **never gate single-task admission on widening the treatment–control score gap while allowing the same author to submit prompt, verifier, and auxiliary material together**. Always introduce a third control baseline with "complete specification but no method" to guarantee prompts are self-contained (and verify reference solutions pass 100% with auxiliary materials stripped).
- **Stay Small and Focused, Report Sparsity Explicitly, and Run a Versioned Patching Flywheel**:
  - Favor compact, focused suites refined through public error-correction cycles (e.g., AA-Omniscience v1.0→v1.1 reaching 98% validity) over sprawling one-shot releases.
  - Audit coverage against external disciplinary or business taxonomies (such as ANZSRC) and inspect tool/workflow distributions before release so 20 field labels do not conceal 87% homogeneous Python scripting.
  - When defects surface in existing benchmarks, prioritize low-cost versioned patching along **`C1/C2` prompt & ground-truth alignment → `C3–C5` assertion & isolation hardening → targeted `Doubtful` review** (salvaging heavy investments in environments and repos) instead of freezing known bugs indefinitely for "leaderboard comparability" or discarding entire suites.

## 4. Primary Sources & Provenance

- Synthesis Paper: [arXiv:2611.27622 — Benchmarks' Last Exam](https://arxiv.org/abs/2611.27622) (2026-11-20, James Zhu & Zekki Cat)
- Official Website & Live Analysis Platform: [benchmarks-last-exam.com](https://benchmarks-last-exam.com/) (including [all reports `/benchmarks/`](https://benchmarks-last-exam.com/benchmarks/) and [86+ benchmark score-distribution analysis `/analysis/`](https://benchmarks-last-exam.com/analysis/))
- Open-Source Report Archive: [ZekkiCat/Benchmarks-Last-Exam](https://github.com/ZekkiCat/Benchmarks-Last-Exam) (contains 8 concise audits, 5 task-by-task detailed audits, 3 mechanism analyses, and 4 bilingual domain-coverage PDFs)
- Key Companion Studies:
  - [Benchmarks burn out faster than we forge them (2026-11-23)](https://benchmarks-last-exam.com/blog/benchmark-lifespan/)
  - [SkillsBench's Skill gains come mainly from scoring rules absent from the task statements (2026-11-12)](https://benchmarks-last-exam.com/blog/skillsbench-skill-gains/)
  - [The sparsity problem in benchmarks (2026-11-10)](https://benchmarks-last-exam.com/blog/terminal-bench-science-coverage/)
  - [Some thoughts on the unreasonable aspects of FrontierPhysics (2026-11-10)](https://benchmarks-last-exam.com/blog/frontierphysics-discussion/)
- Related Notes: [Terminal-Bench Trajectory Guide (JamesZhu1102)](./terminal-bench-trajectory-guide.md) · [EnvAudit](./envaudit.md) · [FrontierPhysics](./frontierphysics.md)
- Collection Provenance: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md) (Entry 9)
- Verification Scope: Verified full HTML of `arXiv:2611.27622v1` (Sections 1–6, Tables 1–2, Figures 1–6 captions), `ZekkiCat/Benchmarks-Last-Exam` repository structure and `README.md`, plus all 4 English mechanism/lifespan essays and the audit directory page on the official site.
