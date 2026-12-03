---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 23-embodied-robotics-benchmark
one_liner: Unified Harbor robotics framework spanning 35 suites, 47 robots, and 1,156 tasks across three paired physical-constraint tiers.
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

**English** | [中文](./embodied-first-exam.zh.md)

> **Overview**: Jointly released by eight universities—Northwestern, CMU, UC Berkeley, Stanford, and collaborators—Embodied First Exam (EFE, `arXiv:2611.12177`, 2026-11-09) is a unified robotics evaluation framework for general-purpose coding agents spanning **35 simulation suites** (**9 newly built** + **26 adapted from existing benchmarks**), **47 robot embodiments** (9 morphological categories), **1,156 tasks**, and **2,288 tests** (with **456 tasks / 901 tests** curated as the hard core set). Built on the **Harbor container framework**, EFE removes the fixed visuomotor-policy (VLA) I/O interface of prior robotics benchmarks so unmodified coding agents can freely choose among three control paradigms (**direct control / code-to-control / policy training**), while evaluating paired **Privileged (oracle-like upper bound)**, **Standard (realistic sensors without resets)**, and **Realtime (continuously advancing wall-clock simulation)** tiers under identical initial scenes and success criteria. The headline finding is stark: on 391 paired core tasks, the strongest agent, GPT-6 Astra (Codex), solves **77%** under Privileged but collapses to **30%** under Standard (**33.6%** across all 456 core tasks), while **63%** of Realtime tasks remain unsolved by every agent; controlled ablations prove that **allowing resets and state save/load (28% → 53%) closes far more of the gap than supplying exact object states (28% → 45%)**, especially during precision-alignment phases.

## 1. Overview

- **Core Problem**: As general-purpose coding agents begin controlling robots by emitting direct actions, writing planning/control code, or training policies in simulation, neither existing visuomotor policy benchmarks (locked to fixed observation–action tensors) nor purely digital coding benchmarks (lacking realistic physical sensors, irreversible actions, and real-time clock progression) capture their true capability frontier prior to physical deployment.
- **Three Design Pillars**:
  1. **Diverse Coverage Beyond Pick-and-Place**: Alongside adapting 26 prior robotics benchmarks (745 tasks, 618 centered on single-arm, bimanual, or mobile manipulation), EFE introduces **9 challenging new suites (411 tasks)** in three groups:
     - *Contact-rich, deformable, and multi-part precision manipulation*: `RoboARC` (106 tasks: untying knots, rope threading, ring disassembly, buzz-wire traversal without contact, IKEA furniture assembly), `DexHandExam` (30 tasks: dexterous-hand page turning, bottle-cap unscrewing, USB insertion driven purely by contact and gravity), and `RoboPaint` (43 tasks: brush painting and calligraphy).
     - *Dynamic objects and adversarial timing control*: `RoboDynamicExam` (25 tasks: ball catching/throwing, air-hockey striking), `Embodied Olympics - Fun` (79 tasks: humanoid athletic events such as slalom dribbling and consecutive headers), and `Embodied Olympics - Match` (14 tasks: full matches in table tennis, badminton, soccer, foosball, and fencing).
     - *Visual goals, physical safety, and sim-to-sim dynamics identification*: `iSpatialGym` (12 tasks: specified solely by a target head-camera image), `Embodied Safety Exam` (72 tasks: paired hazardous and benign instructions scored on physical simulation outcomes for safe refusal vs. execution), and `RoboEngineer` (30 tasks: tuning controllers in a nominal simulator, deploying to a hidden heterogeneous-dynamics simulator, and iterating from feedback).
  2. **Three Paired Physical-Constraint Tiers (`<task–setting>` pairing)**: Every task shares a frozen initial scene, success predicate, and wall-clock limit while varying only observability, reset budget, and time flow:
     - **Privileged Setting**: The agent shares a container with the simulator, can read exact full-object states, and enjoys unlimited resets; it submits a low-level action trajectory (or control program) scored via replay in an isolated container—serving as an approximate upper bound and an oracle trajectory search engine.
     - **Standard Setting**: The simulator runs as an isolated HTTP service container; the agent communicates via a client exposing only proprioception, calibrated RGB-D images, and action-chunk execution. Simulation pauses between requests, and resets are disabled by default (only 9 suites grant a finite budget of 3–50 resets).
     - **Realtime Setting**: Shares the Standard API, but once physics first advances, simulation runs continuously at fixed speed $1/S$ (default $S=1$) without waiting for model reasoning, forcing agents to write background closed-loop controllers (currently covering 54 dynamic core tasks).
  3. **Unified Unmodified-Harness Infrastructure & Control-Paradigm Freedom**: A single command drives arbitrary model + harness pairs (Codex / Claude Code / Antigravity CLI / DeepSeek Harness), letting the agent choose **Direct control**, **Code to control** (open-loop, closed-loop, or parameter search), or **Train a policy**.

### Key Experimental Findings & Limitations

- **Headline Results for 8 Coding Agents on 456 Hard Core Tasks (Section 3.1 & Appendix D, 1 run per test, high effort)**:
  - **Sharp gap between the top three and the rest**: On the 456 Standard core tasks, **GPT-6 Astra (Codex)** solves **33.6%**, **Claude Opus 5.5 (Claude Code)** solves **25.0%**, and **Gemini 4 Argon (Antigravity CLI)** solves **24.1%** (combined union: **48%**; among the 5 weaker agents, the strongest is Kimi 3.1 Pro at just 9% on 391 tasks, with 93%–100% of its solved tasks already covered by the top three). On the 54 Realtime tasks, GPT-6 Astra solves 23 Standard / 17 Realtime, Gemini 4 Argon 15 / 5, and Opus 5.5 10 / 4—**63% of Realtime tasks remain unsolved by all agents** (vs. 50% on the same 54 tasks in Standard).
  - Note: The live leaderboard on the project website (updated through 2026-11-24 and expanded to 481 core tasks) adds **GPT-6.2 Astra** (54%) and **Claude Fable 5.2** (47%).
  - **Cost profile**: Under Standard, GPT-6 Astra averages **\$27.1/run** (~4× Opus 5.5 or Gemini 4 Argon), and across every agent, **failed runs have a higher median cost than successful runs**.
- **Controlled Attribution of the Privileged → Standard Collapse (Section 3.2, GPT-6 Astra on 391 tasks)**:
  - Baseline Standard **28%** → adding exact object-state queries **45%** → adding unlimited resets and state save/load **53%** (with 66% of successes resuming from saved checkpoints to avoid replaying early phases) → adding both **68%** (compared with Privileged **77%**).
  - **Precision vs. coarse stages**: Moving to Standard spikes failure rates in **precision phases** (tight clearances, target poses, moving-object contact) by **+24 to +46 pp** (e.g., assembly 34% → 80%), whereas coarse stages rise by only +1 to +20 pp. On precision-stage failures, adding state queries rescues only **21%** (barely above the 19% no-success-signal rerun baseline), whereas adding resets rescues **36%** (31/33 recoveries rely on reset/state-load).
- **Automatic Control-Paradigm Switching by Environment & Compute (Section 3.5, 1,489 sampled attempts)**:
  - Under pause-and-wait Standard, **61%** of attempts use frame-by-frame **direct control**; under full-state Privileged, **82%** write control code; under continuously ticking Realtime, **97%** write code (82% background closed-loop).
  - **Hardware resources directly decide paradigm winners**: In bipedal soccer (Embodied Olympics - Match), providing a GPU plus RL libraries and training examples leads 10/12 Standard and 7/8 Realtime attempts to train RL policies, and **every single victory comes from a trained policy** (GPT-6 Astra wins 10–8 via RL). On the CPU-only variant without a GPU, every model hand-crafts gaits and loses (0 wins; GPT-6 Astra loses 3–13).
- **Preliminary Real-Robot Validation (Appendix I)**: Connecting the same Standard-style sensor and discrete-command interface to a physical robot arm on the buzz-wire task (8 consecutive trials), GPT-6 Astra averages 93.8% progress across the last 4 rounds (100% completion in rounds 7 and 8), while Opus 5.5 reaches 62.5%—matching the Standard simulation ranking.
- **Limitations & Boundaries (Appendix J)**:
  1. Each test runs only **once**, conflating model capability with single-run variance.
  2. Pre-filtering easy tasks from the core set using `GPT-6 Luna` may introduce systematic negative selection bias against its same-family sibling `GPT-6 Astra`.
  3. **392 of 1,156 tasks lack reference solutions** (relying on upstream success criteria and manual inspection), so solvability across every setting is not strictly proven for all tasks.
  4. `Embodied Olympics - Fun` permits outbound internet access, the 26 adapted public suites carry potential pretraining-memorization exposure, and primary results remain in simulation.

## 2. Task, Environment & Data Construction

- **Standardized Harbor Multi-Container Packaging (Appendices A & C)**:
  - Every task conforms to the Harbor directory contract: `instruction.md` (declaring goals, coordinate frames, units, action layout, client usage, reset budget, and non-inferable conventions), `task.toml` (wall-clock cap 30 min–4 h, 2–16 CPU cores, 4–39 GiB RAM, GPU VRAM and disk quotas, metadata), `environment/` (agent workspace `Dockerfile`, multi-container `docker-compose.yaml`, and **frozen `instance.json` with hash verification**), `tests/` (isolated offline verifier container), and `solution/solve.sh` (686 full + 78 partial reference solutions). All base images pin immutable tags/digests for cross-host reproducibility.
- **"Simulator-as-a-Service" HTTP Decoupling Across Five Physics Engines (Appendices C.1 & C.3)**:
  - Integrates **MuJoCo** (primary engine, including robosuite, dm_control, and MyoSuite), **NVIDIA Isaac Sim / Isaac Lab / OmniGibson (PhysX)**, **SAPIEN 3 / ManiSkill 3**, **Genesis**, and **MuJoCo + Learned Dynamics** (fitted to real flight aerodynamics and wind fields), spanning rigid bodies, GPU deformable cloth/ropes, fluid particles, and musculoskeletal actuation.
  - Under Standard and Realtime, the simulator is isolated in a separate container behind an HTTP service exposing only four controlled endpoint groups (robot specs, observation/stepping, action-chunk execution returning video, optional FK/IK and bounded resets), **completely hiding object poses, segmentation masks, scene files, random seeds, and success predicates**, and returning images as binaries for local agent processing rather than forcing them into LLM context.
- **Hard Physical-Realism Contracts & Non-Determinism Routing (Appendix C.3)**:
  - Newly built suites forbid "magnetic rigid-grasp cheats" and teleportation velocities, enforcing manufacturer motor torque–speed curves and rotor inertias (with at most 1.5–2× explicitly documented relaxation when required)—for instance, DexHandExam relies purely on contact friction and gravity, and RoboARC furniture assembly relies strictly on finger friction.
  - Replay determinism is empirically tested during construction: if GPU deformable/fluid physics prevents reliable offline replay (e.g., RoboDojo cloth and liquids), **the task is automatically restricted to live-scored Standard Setting**, avoiding noisy Privileged evaluations.
- **Anti-Leakage Sanitization for Adapted Benchmarks**: When porting 26 public robotics benchmarks, EFE freezes initial scenes, tightens success predicates where needed, and **strips all built-in expert policies and demonstration data** so coding agents cannot copy solutions directly from container files.

## 3. Takeaways for Benchmark Construction (Builder)

- **Paired multi-constraint tiers (`Privileged / Standard / Realtime`) double as capability diagnostics and data engines**:
  - Offering both an omniscient resettable variant and a realistic sensor-limited non-resettable variant on the same frozen scene gives Privileged an explicit capability ceiling and turns it into an efficient oracle-trajectory search engine, while the paired drop (77% → 30%) cleanly separates planning bottlenecks from partial-observability and irreversibility bottlenecks.
- **Model compute and operational quotas (GPU, resets, timeouts) as first-class task variables**:
  - The soccer experiment proves that whether a GPU and RL libraries are provisioned dictates whether agents leap from brittle hand-coded scripts to trained RL policies (0 wins → victory). Builders of tool- and compute-intensive benchmarks must explicitly calibrate and lock per-task CPU, RAM, GPU, reset, and per-call API timeout budgets.
- **Guard against single-family selection bias when filtering hard core subsets**:
  - The authors acknowledge that filtering out easy tasks solely with `GPT-6 Luna` may systematically disadvantage the GPT-6 family. When pre-screening difficult subsets with weaker models, use **cross-family multi-model consensus** (dropping an item only when models from at least 2–3 distinct providers solve it).
- **Route non-deterministic physical tasks at environment-design time**: For GPU physics engines where bit-exact offline replay is infeasible, do not force trajectory-replay grading—route those tasks directly to isolated online simulator-service scoring while keeping hash verification for replayable tasks.

### Implications for Closed Loops & Evolution

- **Task-graph-driven targeted hard-case synthesis**: Decomposing 427 tasks into 2,411 directed stages (5.6 stages/task) reveals that frontier models stall at the **exact same bottleneck stage** far above chance (56% vs. 31% random), with material-transformation (66% failure), whole-body balance/locomotion (45% failure), and precision alignment being the deadliest phases. Future automated benchmark builders can reuse stage-graph diagnostics to synthesize targeted training and evaluation variants around high-frequency choke points.

## 4. Primary Sources & Provenance

- Primary collection entry: [23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md) (Entry 1)
- Paper (arXiv): https://arxiv.org/abs/2611.12177 (HTML version: https://arxiv.org/html/2611.12177)
- Code & Harbor framework repository: https://github.com/mll-lab-nu/embodied-first-exam
- Official project homepage & live leaderboard: https://www.embodied-first-exam.ai/
- Hugging Face datasets (public task suite & failure analysis): https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public · https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis
- Review scope: Primary-source verified (full close reading of `arXiv:2611.12177v1` HTML including main text and Appendices A–K, official GitHub `README.md`, and live leaderboard page).
