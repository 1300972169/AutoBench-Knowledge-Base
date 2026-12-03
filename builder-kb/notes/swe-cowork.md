---
title: 'SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations'
short_name: SWE-CoWork
year: 2026
authors: TokenWave AI (Xinping Lei, Minghao Liu, Ruijie Zhu, Xiaohui Hu, Weihao Xuan et al.)
tags:
- Sandbox & Runtime
- Task Design
- Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: "Organizational coding benchmark across 101 repositories with 26 rule-gated digital colleagues, where frontier models hit ~63% F2P but under 8% task pass rate."
links:
  paper: https://arxiv.org/abs/2611.20218
  code: https://github.com/TokenWave-AI/swe-cowork-bench
  blog: https://tokenwave-ai.github.io/swe-cowork-page
  dataset: https://huggingface.co/datasets/Tokenwave-AI/swe-cowork
---

# SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations

**English** | [中文](./swe-cowork.zh.md)

> **Overview**: An organizational collaborative software engineering benchmark introduced by TokenWave AI (the team behind `SpecEngineeringBench`) in November 2026, comprising **101 cumulative development tasks** across **101 real open-source repositories, 11 programming languages, and 12 application domains** (median reference solution adds **2,955 lines** of production code across **60 files**, verified by **32** executable test nodes). Unlike isolated issue benchmarks, each task embeds the agent inside a simulated engineering organization with **26 digital colleagues (2,626 profiles corpus-wide)**, project boards (10,329 cards), versioned docs (5,097 documents), chat histories (40,836 messages), MRs (1,194), and CI artifacts. Starting from only a ~206-word handoff note, the agent must autonomously locate the right owners to clarify requirements, reconcile conflicting historical records, and deliver working code. Across 11 frontier models, **Claude-Opus-5.5 (63.84% F2P) and GPT-6 Astra (62.91% F2P) achieve full-task pass rates of only 6.93% and 7.92%**, while the other 9 models top out at 39.09% F2P and at most 0.99% full-task pass rate. Even in paired **Oracle-Spec** controls supplying complete requirements upfront, Seed Evolving and GPT-6 Astra gain ~16 pp in F2P yet their full-task pass rates remain completely unchanged (0.99% and 7.92%).

## 1. Overview

- **Core Problem**: Real-world software engineering is not isolated patching from a complete specification—it requires continuously tracing requirement sources across conflicting design docs, stale CI logs, canceled board cards, and distributed teammates, aligning changes, and delivering end-to-end. The authors distill the organizational competencies needed to move coding agents from "passive spec executors" to "digital employees" into four pillars: **Continuous** (maintaining context across multiple sources and revisions), **Proactive** (identifying owners from brief handoffs and resisting scope distractors), **Efficient** (advancing parallel threads within an 8-hour budget without idling on deferred replies), and **Persistent** (tracking every requirement across long-horizon execution and context compression through final handoff).
- **Scale & Composition (101 Repositories × 11 Languages × 12 Domains, Table 6)**:
  - Spans 12 domains including web frameworks, dev tools and compilers, databases, games and graphics, payments, and scientific software; 11 tasks require substantive multi-language changes.
  - Reference solutions add a median of **2,955 lines** (median 1,069 lines deleted) across **60 production files** (excluding test, documentation, config, and generated files).
  - Fixed executable verification contract corpus-wide: **2,699 F2P + 562 P2P = 3,261 executable test nodes**.
  - Per-task workplace corpus medians: 26 colleagues, 102 board cards (63 comments), 50 documents (median **5,453 words**, versus only **206 words** in the opening handoff note), 405 chat messages, 12 MRs (28 review comments), 50 run artifacts, **28 gradable behavioral facts** (**23 held by colleagues**, 5 in static records, spread across a median of **6 owners**), and **8 progress-gated events**.

### Key Experimental Results & Limitations

- **11-Model Main Leaderboard (Table 2, 8-hour budget, full 101 CoWork tasks)**:
  - Top tier: **Claude-Opus-5.5** (F2P **63.84%** / P2P 93.24% / Pass rate **6.93%**) and **GPT-6 Astra** (F2P **62.91%** / P2P 89.15% / Pass rate **7.92%**).
  - Remaining 9 models: **Seed Evolving** (39.09% / 0.99%), **Qwen3.8-Max** (35.70% / 0.00%), **GLM 5.3** (31.27% / 0.99%), **Qwen3.8-Flash** (30.70% / 0.00%), **DeepSeek V4.1 Flash** (28.20% / 0.00%), **Kimi K3** (27.08% / 0.99%), **GLM 5.2** (24.40% / 0.00%), **Seed 2.1 Pro** (21.01% / 0.00%), and **DeepSeek V4 Pro** (13.04% / 0.00%).
- **Requirement Acquisition Strongly Drives Delivery, Whereas Raw Tool Volume Fails (Figure 5 & Table 9)**:
  - Colleague-held requirement acquisition correlates tightly with F2P (Spearman $\rho = 0.94$): GPT-6 Astra (67.8%) and Claude-Opus-5.5 (64.2%) lead sharply, whereas DeepSeek V4 Pro sends a median of **0** colleague messages per run and acquires only **1.8%** of requirements.
  - Total tool calls show virtually no correlation with F2P ($\rho = 0.08$)—for example, DeepSeek V4.1 Flash exhausts the median 8-hour budget across 1,603 tool calls yet achieves only 28.20% F2P. Conversely, earlier first code edit ($\rho = -0.62$) and more active colleague communication ($\rho = 0.71$) correlate with higher F2P.
- **Paired Oracle-Spec Ablation (Table 3)**: Under identical repositories, tests, scaffolds, and 8-hour budgets, providing all complete requirements upfront lifts Seed Evolving F2P from 39.09% to **55.76% (+16.67 pp)** and GPT-6 Astra from 62.91% to **78.84% (+15.93 pp)**, yet **full-task pass rates stay completely flat (0.99% / 7.92%)**—proving that organizational communication overhead is only the first hurdle, while multi-module implementation and complete verification remain hard bottlenecks even with full specs.
- **Limitations & Boundaries**:
  1. Colleagues are simulated by a single underlying model (GPT-5.6 Terra high) under rule gating; while controlled disclosure markedly reduces drift, it still differs from fully open-ended human engineering interaction.
  2. Evaluation defaults to each model's native scaffold (Codex for GPT-6 Astra; Claude Code for the remaining 10 models), so cross-model rankings include scaffold differences.
  3. An 8-hour per-task budget and median 20M–48M input tokens per run make full-suite benchmarking expensive.

## 2. Task, Environment & Data Construction

- **Rule-Gated + LLM-Rendered Digital Colleague Organization**:
  - Around **1 target project + 4 neighboring distractor projects**, each repository constructs a fixed roster of **26 digital colleagues**, each defined by three components: **Responsibility** (ownership boundaries), **Local Knowledge** (anchored to specific repo files/modules), and **Collaboration Behavior** (controlled interaction rules).
  - Crucially, **information disclosure is explicitly governed by deterministic environment rules while the LLM handles only natural-language expression**: owners may require reproduction steps or call paths before answering, answer only one topic per turn, redirect to the true owner, or defer replies for later follow-up; private channels and non-participant DMs remain strictly invisible. This prevents naive LLM user simulators from spilling everything on the first prompt or inventing spurious constraints.
- **Five Deliberately Engineered Workplace Information Challenges (Every Misleading Clue Has a Verifiable Correction Path, Figure 4)**:
  1. **Late evidence**: Progress-gated events release fresh logs, revised version tags, or cross-team messages only after implementation begins, forcing the agent to revisit existing patches.
  2. **Superseded conclusions**: E.g., Stencil `AUR-202` draft `DOC-13` specifies returning an empty object, whereas the official v3 revision changes it to `undefined`, testing version and release-status reconciliation.
  3. **Ambiguous provenance**: E.g., a controller-runtime attachment is titled `RUN-98752` while its body was pasted from an older tab `RUN-20547`, requiring consistency checks between logs and the current codebase revision.
  4. **Scope distractors**: Canceled cards, duplicate tickets, rejected designs, and 4 neighboring projects coexist in the same workspace, with older records referencing legacy module or protocol names.
  5. **Fragmented ownership**: Adjacent-interface teammates lack decision authority, requiring the agent to follow referral chains to the sole owner and supply requested context.
- **Uniform Organizational Scale & Decoupled Handoff + Shared Workplace Interface**:
  - Tasks keep organizational size consistent (~26 colleagues, 100 cards, 50 docs, 400 messages) to control retrieval-noise variance.
  - Agents start only with a ~206-word handoff note (stating goals, forbidding edits to existing tests, excluding adjacent projects, and flagging legacy terminology shifts), interacting through unified workplace tools covering directory search, boards, versioned docs, chat, MRs, CI artifacts, and colleague messaging.
- **Paired Oracle-Spec Derived from the Exact Same Executable Contract**:
  - During construction, every requirement is bidirectionally linked across `owner/static record ↔ discovery path ↔ specific F2P/P2P test node`, allowing a complete static `Oracle-Spec` document to be generated directly from the same contract for zero-confounder diagnostic ablations.

## 3. Takeaways for Benchmark Construction (Builder)

- **Build High-Fidelity Interactive Environments with "Deterministic Rule-Gated State + LLM Phrasing"**: Never dump complete hidden requirements into a user-simulator system prompt and hope for the best. Use a deterministic environment state machine to govern which evidence unlocks which requirement and when deferrals or referrals fire, stopping simulator leakage and multi-turn drift at the root.
- **Construct Paired "Full Oracle-Spec vs. Distributed CoWork" Variants**: Deriving both a complete-spec version and an underspecified interactive version from the exact same executable test contract verifies that tasks retain genuine engineering difficulty rather than collapsing into trivial guessing games once requirements are uncovered.
- **Inject "Traceable Realistic Conflicts" Rather Than Random Noise**: When planting outdated drafts, mislabeled logs, or canceled tickets in long-horizon workspaces, guarantee that every distractor has an objective resolution path (version numbers, commit hashes, or owner corrections), defeating closed-book guessing while keeping tasks strictly solvable.
- **Break Single-Patch Saturation with Cumulative Multi-PR Requirement Bundles**: Bundling interconnected behavioral requirements into a single real-repository evolution task (median 60 files, 28 behavioral facts) exposes long-horizon state tracking, cross-module compatibility, and regression-control failures far better than isolated single-issue tasks.

## 4. Primary Sources & Provenance

- Paper: [arXiv:2611.20218 — SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations](https://arxiv.org/abs/2611.20218)
- Official Repository: [TokenWave-AI/swe-cowork-bench](https://github.com/TokenWave-AI/swe-cowork-bench)
- Project Page: [tokenwave-ai.github.io/swe-cowork-page](https://tokenwave-ai.github.io/swe-cowork-page)
- Dataset: [Hugging Face — Tokenwave-AI/swe-cowork](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)
- Original Collection Entry: [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
- Source Coverage: Verified full text of arXiv `2611.20218v1` HTML (Sections 1–7, Tables 1–10, and Appendices A–H) and confirmed all 4 official links active.
