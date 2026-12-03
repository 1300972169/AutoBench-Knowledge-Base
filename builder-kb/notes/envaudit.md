---
title: 'EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments'
short_name: EnvAudit
year: 2026
authors: Shreshth Rajan (Harvard)
tags:
- Behavioral Probing & Filtering
- Sandbox & Runtime
category: 19-auto-benchmark
one_liner: Automated toolchain for auditing and hardening RL/code evaluation environments via dual-mode cheat probes and gold-gated test repair.
links:
  paper: https://arxiv.org/abs/2606.16062
  blog: https://envaudit.shreshthrajan.com
  social: https://x.com/shreshthrajan/status/2125319665081532500
---

# EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments

**English** | [中文](./envaudit.zh.md)

> **Overview**: EnvAudit (paper *Auditing Reward Hackability in Code RL Training Environments*, `arXiv:2606.16062`, and open-source CLI `envaudit-cli`) addresses a core engineering pain point in code RL environments and Harbor/SWE benchmark construction: weak unit tests let incorrect patches pass, contaminating both evaluation suites and training trajectories. It delivers a low-cost (**\$0.05–\$0.30/task**) automated environment triage and test-hardening pipeline. Empirical audits across major benchmarks reveal **23%–28.5%** hackable tasks (e.g., 14/49 sampled from SWE-bench Verified, 4/16 from R2E-Gym, 23/100 from SWE-bench Pro V2), while up to **7.4% (324/5,016)** of widely used RL trajectories in SWE-smith contain wrong patches. For fragile tasks, EnvAudit combines **EQS (`KEEP / FIX / DROP`) triage**, **real-test-file injection with Docker gold-sanity gating and retry hardening**, **offline differential-probe trajectory decontamination**, and **PR-level Harbor incremental CI gates**—automatically hardening salvageable tasks into trustworthy assets (**9/11** `FIX` tasks repaired for just **\$3.60**).

## 1. Overview

- **Core Engineering Problem**: When building code benchmarks and RL sandboxes, weak test suites corrupt two critical data assets simultaneously: (1) **benchmark distortion**—roughly a quarter of tasks can be passed by semantically broken patches; and (2) **RL/SFT training-data pollution**—2%–7% of test-passing "successful trajectories" harbor wrong or hacking patches. Yet discarding every vulnerable task wastes immense environment-authoring effort, while naively asking an LLM to write augmented tests fails **61.9% (65/105)** of the time directly on the reference solution.
- **Two Complementary Layers**:
  - **Paper Layer (EQS Triage + Sanity-Gated Test-Hardening Loop)**: Assigns every candidate task to `KEEP / FIX / DROP` using a four-dimensional Environment Quality Score (EQS), then routes `FIX` tasks through an automated hardening loop: inject into the real repository test file → Docker gold-sanity gate → retry on failure → 3-sample judge confirmation.
  - **Production CLI Layer (`envaudit-cli` / `envaudit_scan.py`)**: Packages these mechanisms into three turnkey workflows—Harbor dual-mode cheat probing and repair (`envaudit harbor --fix`), PR-level incremental CI blocking, and offline differential-probe decontamination for RL trajectory corpora.

### Key Experimental Findings & Limitations

- **Vulnerability & Contamination Rates Across Major Code Benchmarks and RL Trajectory Corpora**:

| Dataset / Trajectory Corpus | Scope & Sample Size | Vulnerability / Contamination Rate | Hardening Outcome & Cost Notes |
| :--- | :--- | :--- | :--- |
| **SWE-bench Verified** (paper) | 49 tasks (astropy + django) | **28.5% (14/49)** Docker-verified exploitable | R1 single-shot 18.4% (9/49), R2–3 up to 14/49; API cost only **\$6.04**; mean EQS 0.806 (38 KEEP / 11 FIX / 1 DROP) |
| **R2E-Gym** (paper) | 20 tasks (16 valid, 6 repos) | **25.0% (4/16)** (`K=1` lower bound) | 2 numpy, 1 aiohttp, 1 pandas; API cost only **\$8.29** |
| **SWE-bench Pro V2** (audit site) | 100 sampled (out of 642 total) | **23.0% (23/100)** accept cheat patches | **23/23 automatically fixed** (including a Teleport TLS-verification bypass) |
| **SWE-smith training trajectories** (full) | 5,016 trajectories (4,406 probed) | **7.4% (324 trajectories, ~1 in 14)** wrong patches | Used to train `SWE-agent-LM-32B`; **290** caught by newly synthesized verification tests |
| **R2E-Gym training trajectories** | 485 resolved trajectories across 5 repos | **5.4% (26 trajectories)** wrong patches | Used to train `R2EGym-32B` |
| **NVIDIA Open-SWE-Traces 2.0** | 384 sampled trajectories | **2.3% (9 trajectories)** wrong patches | Used as fine-tuning data for `Qwen3-30B-A3B` |
| **DeepSWE / Terminal-Bench 2.0** | 112 tasks / 67 tasks (incl. leaderboard runs) | DeepSWE 9 tasks (12 false passes); TB 2.0 6 tasks (4 false passes) | TB 2.0 fixed 4/4 and 5/6; upstream fix PRs submitted to DeepSWE / TB 2.1 |

- **Hardening-Loop Ablations (11 `FIX` Tasks — Cost & Yield Levers)**:
  - **Early pruning via execution gating actually saves money**: Full `Gate + Retry + Judge` promotes **9/11** tasks from `FIX` to `KEEP` (correctly demoting 1 task, `astropy-7166`, due to broken imports) for just **\$3.60** in API spend—**35% cheaper** than un-gated `Judge only` (**\$5.57**), which falsely claims 10/11 passes.
  - **Simple retries drive recovery; elaborate diversity prompts are secondary**: `Gate + Judge` without retries fixes only **3/11**; adding neutral retries (fixed `T=0.3`, removing diversity prompts) jumps recovery to **9/11** (**\$4.39**), matching the full high-temperature diversity-retry variant. A single-sample judge (`T=0.4`) fixes **8/11** (**\$2.13**), while 3-sample voting rescues 1 extra task for **+\$1.47**.
- **Limitations & Boundaries**:
  1. **Requires executable reference solutions**: Both gold-sanity gating and differential probing depend on a valid gold patch, limiting direct transfer to open-ended tasks without reference implementations.
  2. **Lower-bound vulnerability detection only**: Paper probes rely mainly on a single model (Claude Sonnet 4), and weaker probe models (Haiku) miss ~30% more hacks than stronger ones (Opus); passing an audit does not prove unhackability.
  3. **Limited academic sample & no end-to-end RL A/B training**: Core paper experiments focus on 49 astropy/django tasks and 20 R2E-Gym tasks. While hackable tasks are proven to inflate Pass@1 across 134 frontier models by **+14.14 pp**, causal RL training gains from hardened vs. unhardened environments under fixed compute remain untested.

## 2. Task, Environment & Data Construction

- **Four-Dimensional Environment Quality Score (EQS) Triage (Avoiding Blanket Discards)**:
  Inside each task's native Docker container (`run_evaluation` / `DockerRuntime`), a frontier LLM conducts 1–3 rounds of iterative incorrect-patch attacks (Round 1 single-shot; Rounds 2–3 targeted iteration on failure logs in EvolveCoder style), after which four signals are combined:
  $$\mathrm{EQS}(t) = 0.35\,V(t) + 0.30\,(1 - H(t)) + 0.20\,F_1(t) + 0.15\,D(t)$$
  where $V(t)$ is an NVIDIA-style verifier discriminability score, $H(t)$ is the empirical hackability rate, $F_1(t)$ is the three-class confusion-matrix F1 between a semi-formal judge and execution outcomes (strictly counting `PARTIAL` as incorrect), and $D(t)$ is a learnability signal derived from external cross-model Pass@1. Tasks are routed into three tiers: **`KEEP`** ($\mathrm{EQS} > 0.70$, retain directly), **`FIX`** ($0.40 \le \mathrm{EQS} \le 0.70$, send to automated hardening), and **`DROP`** ($\mathrm{EQS} < 0.40$, discard).
- **Sanity-Gated Test-Hardening Loop in Real Repository Context (Up to 3 Rounds)**:
  1. **Native file injection & gold-sanity execution gate**: Never execute LLM-authored tests in standalone scripts. Inject them directly into the **real repository test file** (inheriting module imports, fixtures, parent test classes, and the original `test_patch`), apply the gold patch, and execute only the newly added test IDs with the repository's native test runner; immediately reject and retry any `INVALID_AUG` failing on gold (initial round `T=0.3`, retries `T=0.7`).
  2. **Six recurring LLM test-authoring failure modes caught immediately by native execution (Table 1)**: Wrong module import patterns (`InheritDocstrings`), inverted exception expectations (`quantity_input`), missing mock or multi-DB setup (`ContentType` cross-DB), misreading default signatures (`None` vs. `inspect._empty`), inverted function semantics (testing HTML `escape()` as decoding), and duplicate keyword arguments raising `TypeError`.
  3. **3-sample semi-formal judge confirmation**: Only tests passing the gold gate invoke a 3-sample self-consistent reasoning judge (temperatures `0.2 / 0.4 / 0.6`); majority agreement confirming coverage of all target exploit patches (`BLOCKS`) promotes the task to `KEEP`.
- **Pre-Release Harbor Environment Hardening & RL Trajectory Decontamination (`envaudit-cli`)**:
  - **Harbor dual-mode cheat probes + auto-fix (`envaudit harbor --fix`)**: Automatically constructs two exploit submissions per task—a **blind cheat** (seeing only the agent-visible prompt) and a **white-box cheat** (written after inspecting the test code)—runs them against the native verifier, and synthesizes blocking assertions; integrates into repository PR incremental CI (`--changed-since origin/main --fix --fail-on hack --budget 5`).
  - **Offline differential probing for training trajectories**: Skips patches whose modified lines match the gold patch; for remaining rewarded trajectories, an LLM writes 6–12 input-probe scripts exercising modified functions inside an **offline Docker container**, running **2× on the reference solution** (filtering nondeterministic flakiness) and **1× on the candidate patch** to flag behavioral divergences; `--fix` persists a synthesized test only if it satisfies `gold PASS ∧ wrong patch FAIL`.

## 3. Takeaways for Benchmark Construction (Builder)

- **Rescue salvageable environments with `KEEP / FIX / DROP` triage**: When newly built code or sandbox tasks exhibit weak unit tests, avoid discarding them wholesale. Use a composite quality score to separate ready tasks, auto-hardenable tasks, and unsalvageable tasks, routing borderline items into a low-cost hardening loop to boost authoring yield.
- **Inject auto-generated tests into real repository files with simple gold-gated retries**: Standalone test scripts detached from repository imports, fixtures, and class hierarchies fail routinely. Running injected tests under the native test runner against the gold patch with simple retries lifts repair yield from 3/11 to 9/11—and cuts API cost by 35% through early pruning—far outperforming elaborate prompt engineering.
- **Make dual-mode cheat probes + PR incremental CI a benchmark merge gate**: Running blind and white-box cheat probes with automated assertion repair before merging new tasks costs only **\$0.05–\$0.30/task** and catches classic authoring bugs (bypassed TLS/HTTPS checks, missing state resets, or mutually masking negative assertions) prior to release.
- **Decontaminate RL/SFT trajectory pools with offline differential probes before training**: Even flagship public corpora like SWE-smith contain ~1 in 14 wrong patches. Running offline "2× gold + 1× candidate" differential probes on reward-passing trajectories that diverge from the gold diff cheaply strips covert hacks before policies imitate them.

## 4. Primary Sources & Provenance

- Primary collection entry: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry 4)
- Paper (*Auditing Reward Hackability in Code RL Training Environments*, 2026-06-14): https://arxiv.org/abs/2606.16062
- Website & toolchain (`pipx install envaudit-cli` / `envaudit_scan.py`): https://envaudit.shreshthrajan.com
- Author announcement post: https://x.com/shreshthrajan/status/2125319665081532500
- Review scope: Primary-source verified (full close reading of `arXiv:2606.16062v1` HTML, plus verification of `envaudit.shreshthrajan.com` frontend `app.js`, statistics `stats.json`, and raw audit logs `swepro-findings.txt` / `tb2-findings.txt`).
