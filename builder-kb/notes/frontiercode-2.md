---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Task Design
- Real-Trajectory Mining
- Difficulty & Anti-Saturation
category: 06-code-benchmark
one_liner: 132-task production mergeability benchmark by 20+ maintainers using concise underspecified prompts and 80% revised reference patches.
links:
  blog: https://cognition.com/blog/frontier-code-2.0
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

**English** | [中文](./frontiercode-2.zh.md)

> **Overview**: Released by Cognition in October 2026, this second-generation production software engineering benchmark (**132 tasks**) extends and upgrades the "PR Mergeability" paradigm established in versions 1.0/1.1. Unlike traditional coding benchmarks that hard-specify every interface detail and edge case, FrontierCode 2.0 partners with **20+ leading open-source maintainers** (investing **40+ hours per task**) to test whether models exhibit real engineering *Thoroughness* under incomplete, informal prompts—inferring unstated constraints, reusing existing abstractions, and honoring repository conventions. Relative to 1.1, version 2.0 expands repository coverage by **55%** (adding security patches and performance optimizations), grows blocking criteria by **43%** (with Thoroughness blockers tripling **3×**, from 168 to 501), increases reference-solution files modified by **67%**, lines changed by **89%**, and codebase size by **25%**. Stricter human–AI joint auditing also resulted in **80%** of reference solutions being revised relative to the original upstream PR (up from 60% in 1.0). At launch, top-ranked Claude Opus 5.5 scored just **47.3%**, and the later-added Claude Fable 5.2 reached only **50.2%**, leaving ample headroom before saturation.

## 1. Overview

- **Core Problem**: As frontier models excel on exhaustively specified tasks (e.g., Terminal-Bench 4.0 tasks that spell out every API contract, edge-case semantic, speedup threshold, and hidden gate), benchmarks measuring "pass unit tests against a detailed spec" are rapidly saturating while masking the real bottleneck in production Devin deployments: **real users provide brief, informal, underspecified requests**, expecting coding agents to infer unstated constraints (cleaning up generator resources, preserving public SDK APIs, fixing sibling code paths, writing tests that genuinely catch the bug) rather than requiring repeated human rework.
- **Three Core Evaluation Dimensions**:
  1. **Functional correctness**: Fixing not only the surface error but all implicit correctness preconditions.
  2. **Interpreting and expanding on an informal prompt**: Autonomously inferring unstated edge cases from brief instructions and codebase context.
  3. **Design and scoping choices**: Reusing existing abstractions, adhering to repository idioms, integrating cleanly, and refraining from out-of-scope refactoring.
- **Evolution from 1.0 → 1.1 → 2.0**:
  - **1.0 (2026-06-08)**: Established the "would a maintainer merge this PR?" mergeability standard across 150 tasks from 36 flagship open-source repos (Extended 150 / Main 100 / Diamond 50), with 40+ maintainer hours per task and 100% manual review by Cognition researchers.
  - **1.1 (2026-07-07)**: Distinguished legitimate web documentation lookups from cheating via upstream answers, audited 1,000+ criteria to relax 75 overly strict checks, and retired the Diamond subset.
  - **2.0 (2026-10-27)**: Rebuilt as a fresh **132-task** suite with +55% repos, +43% blockers, +67% files changed, +89% lines changed, +25% codebase size, and a major expansion of Thoroughness checks alongside real security and performance tasks.

### Key Experimental Findings & Limitations

- **Main Leaderboard & Tier Separation (live website leaderboard + 2.0 blog; 5 runs per model per reasoning effort, reporting best-effort mean)**:
  - At launch (2026-10-27), top model **Claude Opus 5.5** reached only **47.3%** (vs. 54.6% on 1.1). Subsequent leaderboard updates place **Claude Fable 5.2 (xhigh, Claude Code)** first at **50.2%** (Pass rate 54.7%, mean cost \$17.73/run), followed by Opus 5.5 (max) at **47.3%** (\$12.82), **Gemini 4 Neon (high, Antigravity CLI)** at **46.2%** (\$4.38), **GPT-6.2 Astra (max, Codex)** at **44.2%** (\$5.97), and **GPT-6.2 Sol (max, Codex)** at **43.8%** (\$1.29).
  - **Far sharper tier separation than 1.1**: On 1.1, GPT-6 Astra (53.3%), SWE-2 (50.0%), Grok 4.7 (47.6%), and Kimi K3 (44.2%) clustered inside a ~10-point band; on 2.0, Opus 5.5 (47.3%) and GPT-6 Astra (44.0%) stay in the top tier while Grok 4.7 (28.9%), Gemini 4 Argon (27.6%), Muse Wonder 1.0 (25.3%), SWE-2 (24.1%), DeepSeek V4.1 Flash (20.2%), and Kimi K3 (18.9%) separate by 20+ percentage points.
  - **Cost Pareto Frontier**: High-end capability is anchored by Opus 5.5 / Fable 5.2, while cost-efficiency leaders are GPT-6.2 Sol (43.8% / \$1.29), GPT-6.1 Sol (39.6% / \$1.03), Haiku 5.5 (28.9% / \$0.37), and GPT-6 Luna (22.7% / \$0.17); open-weight models trail closed frontier systems substantially.
- **Effort–Performance Non-Monotonicity at High Reasoning Effort**:
  - Increasing reasoning effort from `low` to `max` raises pass rates on Implementation criteria (e.g., Opus 5 rises from 79.3% to 83.0%) but causes **Scope criteria pass rates to drop sharply** (on 1.1, Opus 5 plunges from 69.2% to 51.1%, and Opus 4.8 from 81.9% to 70.9%). Even after deliberately relaxing Scope blockers in 2.0, the average Scope failure rate across 4 frontier models still climbs inversely with effort (`low` **3.8%** → `max` **4.9%**), while all other 8 blocker categories drop significantly (e.g., Thoroughness 26.0% → 15.3%, Core behavior 20.9% → 12.3%).
  - **Representative Failure Cases**:
    1. *Mock Service Worker (`msw-fix-reset-generator-state`)*: Fixing a bug where `resetHandlers()` failed to reset generator resolvers. Across all 5 effort levels (`low` through `max`, 0/5 at every level), Opus 5.5 simply discarded the old generator reference without closing it, preventing user cleanup code inside `finally` blocks from ever running—satisfying the literal prompt while failing a senior JS maintainer's implicit Thoroughness expectation.
    2. *PostHog Android SDK*: Fixing a startup race condition between the live event queue and legacy `PostHogSendCachedEventsIntegration.kt`. GPT-6 Astra made a disciplined, surgical fix at `low` effort (5/5 pass), but over-engineered at `max` effort—deleting a public SDK class and rewriting `posthog.api` (dropping to 2/5 pass) with an unnecessary breaking API change.
- **Limitations & Boundaries**:
  1. **Closed-source task suite**: To prevent training contamination, Cognition keeps all 132 task bundles and grading rubrics private (publishing only interactive examples and methodology), preventing independent reproduction or external ablations.
  2. **Very high human authoring cost**: Requiring 20+ top open-source maintainers at 40+ hours per task plus multi-round pod review makes scaling expensive.
  3. **Tight model–harness coupling**: Each model is evaluated inside its recommended harness (Claude Code, Codex, Antigravity CLI, Devin CLI, Mistral Vibe, etc.), so leaderboard scores reflect joint `(model + harness)` performance.

## 2. Task, Environment & Data Construction

- **Curated by Real Repository Maintainers (Not Automated Single-PR Scraping)**:
  - Rejects SWE-bench-style automated scraping of isolated PRs in favor of frontline maintainers from flagship repos (such as Celery, Budibase, uppy, and Mattermost) curating high-value engineering tasks from **multi-PR chains and open-ended real requirements**. Language diversity is **3×** that of SWE-Bench Pro, and 2.0 adds **+55%** more repositories while systematically incorporating **security patches** and **performance optimizations**.
- **Two-Part Concise Prompt Design (Anti-"Hand-Holding Over-Specification")**:
  - Splits every task prompt into two components: (1) a **concise, natural human-style task request** (roughly **1/3 the length** of SWE-Bench Pro prompts, intentionally retaining realistic underspecification so agents must infer intent from context); and (2) an `AGENTS.md`-style **repository engineering guide** covering build, test, lint, style, and branching conventions.
- **Deep Human–AI Auditing Rewrites Upstream Reference Patches (80% Diverge from Original PRs)**:
  - Refuses to treat merged upstream PRs as flawless ground truth: intensified human + automated auditing of prompts, reference solutions, and rubric items repeatedly uncovered subtle edge-case bugs in original upstream PRs, leading to **80% of 2.0 reference solutions being revised relative to the original upstream PR** (up from 60% in 1.0). In one automated audit run, an agent even uncovered a real **security vulnerability** in an upstream repo, which Cognition confirmed and responsibly disclosed to maintainers.
- **Thoroughness & Larger Change Surface as the Primary Anti-Saturation Axis**:
  - Rather than artificially inflating diff line counts, FrontierCode 2.0 expands realistic task scope (+67% modified files, +89% LOC, +25% repo size) while **tripling Thoroughness blockers (168 → 501)**, focusing on two classes of implicit codebase-wide reasoning:
    - *Fixing sibling instances of the same defect* (the prompt cites one code path, but sibling paths share the same root bug);
    - *Completing symmetric feature support* (the prompt requests a feature citing one input type, whereas parallel implementations in the repo support additional input types).
- **Realistic Dev Environment Permitting Legitimate Web Access**:
  - Avoids blanket network isolation (since real tasks legitimately require consulting external API docs, and web search is a core modern agent capability); instead preserves standard internet access while clearly delineating legitimate lookup (docs/errors) from prohibited cheating (upstream repos, PRs, newer package source), moving leak enforcement to a post-hoc scanner.

## 3. Takeaways for Benchmark Construction (Builder)

- **Upstream PRs Are Never Ready-Made Ground Truth—Run "Reference-Patch Hardening Audits"**: Seeing **80%** of merged upstream PRs fail joint human–AI audits (including real security vulnerabilities) proves AutoBench pipelines must never blindly trust merge commits as perfect Oracles; adversarial testing and automated boundary/security audits are mandatory to harden reference solutions.
- **Replace "Spoiler Specs" with "Concise Underspecified Prompts + Repository Guidelines"**: Trimming prompts to ~1/3 the length of traditional specs, separating repo-wide engineering habits into `AGENTS.md`-style rules, and centering difficulty on Thoroughness (sibling bugs, symmetric type support, implicit resource cleanup) stops models from saturating benchmarks via checklist-following.
- **Deliberately Construct Constraint-Rich Scenarios That Expose Over-Engineering**: The PostHog case demonstrates that authoring tasks in mature repositories with public API contracts cleanly surfaces high-effort degradation ("overthinking, deleting public classes, out-of-scope rewrites")—a high-value non-monotonic signal for separating genuinely reliable engineering agents.
- **Multi-Stage Pod Review + Blind Solving**: Running "maintainer draft → Pod Lead iterative review → researcher final review with randomized blind solving (to verify clarity and fairness) → send-back from any stage" pushes task ambiguity and false negatives close to zero.

### Broader Implications for Closed Loops & Evolution

- **Evolve Benchmarks by Upgrading Difficulty Dimensions, Not Just Task Count**: The 1.0 → 1.1 → 2.0 trajectory shows that combating saturation requires analyzing prior failure distributions and production pain points to recalibrate high-signal dimensions (tripling Thoroughness blockers while loosening overly strict Scope blockers to lower Scope failures from 9.0% to 3.8%)—making subsequent generations both harder and fairer.

## 4. Primary Sources & Provenance

- Original collection entry: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 3)
- FrontierCode 2.0 official blog: https://cognition.com/blog/frontier-code-2.0
- FrontierCode live leaderboard & changelog: https://cognition.com/frontiercode
- Earlier series methodology blogs: [Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- Verification scope: Verified directly against primary sources (full reading of `cognition.com/blog/frontier-code-2.0`, `cognition.com/frontiercode`, `cognition.com/blog/frontier-code`, and `cognition.com/blog/frontier-code-1.1` text and leaderboard figures).
