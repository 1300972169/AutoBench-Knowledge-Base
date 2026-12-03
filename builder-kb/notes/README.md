# Builder KB · Notes by Domain

**English** | [中文](./README.zh.md)

41 notes grouped by `Material-Collection/` domain. Browse by tag in [../README.md](../README.md).

## [01. Finance Benchmarks](../../Material-Collection/01-finance-benchmark.md)

- **[BankerToolBench](./bankertoolbench.md)** ([Paper](https://arxiv.org/abs/2604.11304) · [Code](https://github.com/Handshake-AI-Research/bankertoolbench) · [Blog](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [Dataset](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)) — End-to-end IB deliverable benchmark built with 502 bankers using a psychometric blueprint and date-frozen offline MCP sandboxes.
- **[BizFinBench.v2](./bizfinbench-v2.md)** ([Paper](https://arxiv.org/abs/2601.06401) · [Code](https://github.com/HiThink-Research/BizFinBench.v2) · [Blog](https://hithink-research.github.io/BizFinBench.v2/) · [Dataset](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)) — Bilingual US/China stock benchmark mined from real user queries, spanning 8 offline QA tasks and 2 online market-decision tasks.
- **[FinMathBench](./finmathbench.md)** ([Paper](https://doi.org/10.1609/aaai.v40i37.40358) · [Code](https://github.com/ant-research/FinMathBench)) — Ant Research's formula-driven financial math synthesis engine using 148 seed formulas and reverse masking for zero-error arithmetic problems.

## [06. Code Benchmarks](../../Material-Collection/06-code-benchmark.md)

- **[FrontierCode 2.0](./frontiercode-2.md)** ([Blog](https://cognition.com/blog/frontier-code-2.0)) — 132-task production mergeability benchmark by 20+ maintainers using concise underspecified prompts and 80% revised reference patches.
- **[SpecEngineeringBench](./specengineeringbench.md)** ([Paper](https://arxiv.org/abs/2611.32973) · [Code](https://github.com/TokenWave-AI/SpecEngineeringBench) · [Blog](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [Dataset](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)) — Strips issue clues to provide only neutral PRDs, evaluating autonomous test generation and localization across 531 coexisting defects in 78 repositories.
- **[SWE-Gym](./swe-gym.md)** ([Paper](https://arxiv.org/abs/2412.21139) · [Code](https://github.com/SWE-Gym/SWE-Gym) · [Dataset](https://huggingface.co/SWE-Gym)) — 2,438 zero-overlap pre-built Docker SWE tasks showing strong gains from execution-filtered trajectories and per-instance capping.

## [07. Cowork & Multi-Turn Interaction Benchmarks](../../Material-Collection/07-cowork-multi-turn-benchmark.md)

- **[CoworkEnv](./coworkenv.md)** ([Paper](https://arxiv.org/abs/2610.24960) · [Code](https://github.com/HKUST-KnowComp/CoworkEnv) · [Blog](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)) — Capability-driven 12-service Harbor environment synthesis framework powering both SFT and online RL from one unified runtime.
- **[EvoCowork](./evocowork.md)** ([Paper](https://arxiv.org/abs/2610.14828) · [Code](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)) — 240-task, four-modality Harbor office benchmark showing single-modality self-evolution gains fail to transfer to cross-file collaboration.
- **[FrontierCowork](./frontiercowork.md)** ([Paper](https://arxiv.org/abs/2611.41685) · [Code](https://github.com/nf202/FrontierCowork)) — Harbor-containerized benchmark spanning 6 professional domains and 21 task archetypes, vetted by six expert construction gates.
- **[OmegaUse-OfficeVal](./omegause-officeval.md)** ([Paper](https://arxiv.org/abs/2607.27155) · [Code](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [Blog](https://omegause-officeval.github.io/) · [Dataset](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)) — 100 long-horizon office tasks filtered from 1,715 practitioner proposals via a four-stage expert funnel, averaging 2.32 human labor hours each.
- **[SWE-CoWork](./swe-cowork.md)** ([Paper](https://arxiv.org/abs/2611.20218) · [Code](https://github.com/TokenWave-AI/swe-cowork-bench) · [Blog](https://tokenwave-ai.github.io/swe-cowork-page) · [Dataset](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)) — Organizational coding benchmark across 101 repositories with 26 rule-gated digital colleagues, where frontier models hit ~63% F2P but under 8% task pass rate.

## [08. Long-Horizon Benchmarks](../../Material-Collection/08-long-horizon-benchmark.md)

- **[GDPx (SemiAnalysis)](./gdpx.md)** ([Blog](https://gdpx.semianalysis.com/)) — 206 long-horizon tasks across 11 high-ROI domains co-built with 14 vertical RL environment partners, replacing environment-free single-turn QA.

## [09. Infra Benchmarks](../../Material-Collection/09-infra-benchmark.md)

- **[FlashInfer-Bench](./flashinfer-bench.md)** ([Paper](https://arxiv.org/abs/2601.00227) · [Code](https://github.com/flashinfer-ai/flashinfer-bench) · [Blog](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [Dataset](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)) — Defines the four-tuple FlashInfer Trace protocol and deploys generated kernels non-invasively into SGLang/vLLM via apply().
- **[KernelBench](./kernelbench.md)** ([Paper](https://arxiv.org/abs/2502.10517) · [Code](https://github.com/ScalingIntelligence/KernelBench) · [Blog](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [Dataset](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)) — Organizes PyTorch-to-GPU kernel optimization tasks across four difficulty tiers with execution- and profiler-driven multi-turn refinement.
- **[MultiKernelBench](./multikernelbench.md)** ([Paper](https://arxiv.org/abs/2507.17773) · [Code](https://github.com/wzzll123/MultiKernelBench)) — Heterogeneous hardware kernel benchmark across 14 fine-grained operator categories with a pluggable backend exposing wide inter-category difficulty variance.
- **[RSIBench-Infra](./rsibench-infra.md)** ([Paper](https://arxiv.org/abs/2611.24395) · [Blog](https://rsibench-infra.github.io)) — Cross-stack training and inference optimization benchmark scaling up to 32 accelerators and multimodal models, with a 5-task single-GPU Lite set.
- **[SOL-ExecBench](./sol-execbench.md)** ([Paper](https://arxiv.org/abs/2603.19173) · [Code](https://github.com/NVIDIA/sol-execbench) · [Blog](https://research.nvidia.com/benchmarks/sol-execbench) · [Dataset](https://huggingface.co/datasets/nvidia/SOL-ExecBench)) — Stratified-samples 235 B200 kernel tasks from 124 frontier models and uses adversarial agent probes to eliminate specification loopholes.
- **[TritonBench](./tritonbench.md)** ([Paper](https://arxiv.org/abs/2502.14752) · [Code](https://github.com/thunlp/TritonBench) · [Dataset](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)) — Dual-channel benchmark pairing 184 real GitHub Triton kernels with 166 PyTorch-aligned operators to cover high-frequency and long-tail workloads.

## [12. Knowledge Retrieval Benchmarks](../../Material-Collection/12-knowledge-retrieval-benchmark.md)

- **[BrowseComp-Plus](./browsecomp-plus.md)** ([Paper](https://aclanthology.org/2026.acl-long.1023/) · [Code](https://github.com/texttron/BrowseComp-Plus) · [Blog](https://texttron.github.io/BrowseComp-Plus/) · [Dataset](https://huggingface.co/datasets/Tevatron/browsecomp-plus)) — Constructs a fixed 100K web snapshot corpus with hard negatives to keep deep-search benchmarks reproducible long term.
- **[DeepSearchQA](./deepsearchqa.md)** ([Paper](https://arxiv.org/abs/2601.20975) · [Code](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [Blog](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [Dataset](https://huggingface.co/datasets/google/deepsearchqa)) — Google DeepMind's 900-task, 17-domain time-anchored causal-chain recall benchmark where 65% of items require exhaustive set answers.
- **[FreshStack](./freshstack.md)** ([Paper](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [Code](https://github.com/fresh-stack/freshstack) · [Blog](https://fresh-stack.github.io/) · [Dataset](https://huggingface.co/datasets/freshstack/queries-oct-2024)) — Automated RAG benchmark generator for emerging tech domains using fixed GitHub snapshots and multi-retriever pooling for ~USD 270.
- **[ViDoRe V3](./vidore-v3.md)** ([Paper](https://aclanthology.org/2026.acl-long.755/) · [Code](https://github.com/illuin-tech/vidore-benchmark) · [Blog](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [Dataset](https://huggingface.co/collections/vidore/vidore-benchmark-v3)) — 10-domain, 26k-page, 6-language multimodal RAG benchmark pioneering blind-context summary query generation to eliminate extractive bias.
- **[WideSearch](./widesearch.md)** ([Paper](https://arxiv.org/abs/2508.07999) · [Code](https://github.com/ByteDance-Seed/WideSearch) · [Blog](https://widesearch-seed.github.io/) · [Dataset](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)) — Broad web-search table benchmark averaging 44 pages and ~1,000–2,000 cells per task, where SOTA full-table success remains below 5.1%.

## [15. Math & Physics Benchmarks](../../Material-Collection/15-math-physics-benchmark.md)

- **[FrontierPhysics](./frontierphysics.md)** ([Paper](https://arxiv.org/abs/2611.06910) · [Code](https://github.com/benchflow-ai/benchflow) · [Blog](https://www.benchflow.ai/frontierphysics)) — 56 end-to-end physics research tasks authored from 42 physicists' own projects via a 182-to-56 dual-review funnel.

## [17. Auto Research Benchmarks](../../Material-Collection/17-auto-research-benchmark.md)

- **[AgenticRL-Bench](./agenticrl-bench.md)** ([Code](https://github.com/eigent-ai/agenticrl-bench) · [Blog](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [Dataset](https://huggingface.co/datasets/EigentAI/agenticrl-bench)) — A 22-task Harbor benchmark of real agentic-RL bugs and training tasks with difficulty calibration and wait-noise removal.

## [19. Auto-Benchmark Research](../../Material-Collection/19-auto-benchmark.md)

- **[AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md)** ([Paper](https://arxiv.org/abs/2610.38882) · [Code](https://github.com/facebookresearch/RAM) · [Blog](https://facebookresearch.github.io/RAM/blogs/autobench/)) — Meta RAM's 10-round benchmark synthesis loop showing fine-grained specs and curated grounding corpora break autonomous saturation.
- **[BenchHarness](./benchharness.md)** ([Paper](https://arxiv.org/abs/2606.06462) · [Code](https://github.com/Shiyun-x/Benchmark-Agent) · [Blog](https://benchmarkagent.github.io/)) — A planner–executor synthesis framework that reforges saturated legacy datasets into hard, anti-saturation multimodal benchmarks.
- **[Benchmarks' Last Exam](./benchmarks-last-exam.md)** ([Paper](https://arxiv.org/abs/2611.27622) · [Code](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [Blog](https://benchmarks-last-exam.com/)) — Audits 749 tasks across 8 benchmarks and 86 lifespans, showing 2026 half-life fell to 3.8 months and only new environments resist saturation.
- **[EnvAudit](./envaudit.md)** ([Paper](https://arxiv.org/abs/2606.16062) · [Blog](https://envaudit.shreshthrajan.com) · [Social](https://x.com/shreshthrajan/status/2125319665081532500)) — Automated toolchain for auditing and hardening RL/code evaluation environments via dual-mode cheat probes and gold-gated test repair.
- **[gBench](./gbench.md)** ([Code](https://github.com/google-deepmind/gbench)) — Engineered evaluation runtime for multi-suite and long-horizon agents featuring progress-heartbeat relays and leak-free credential sandboxes.
- **[metabench](./metabench.md)** ([Paper](https://arxiv.org/abs/2407.12844) · [Code](https://github.com/adkipnis/metabench) · [Dataset](https://huggingface.co/datasets/HCAI/metabench)) — Data-driven sparse benchmark distillation across 6,875 LLMs, with disjoint A/B splits and option permutation to deter memorization.
- **[Soft-SVeRL (Cohere Labs)](./soft-sverl.md)** ([Paper](https://arxiv.org/abs/2605.28561) · [Blog](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [Social](https://x.com/Cohere_Labs/status/2125269188172464243)) — Replaces strict binary grading with offline atomic checklist soft rewards and stabilizes self-verified RL using a conservative replay buffer.
- **[Terminal-Bench Trajectory Guide (JamesZhu1102)](./terminal-bench-trajectory-guide.md)** ([Social](https://x.com/JamesZhu1102/status/2126350662892138733)) — Practical Find-Cut-Setup-Run guide for mining terminal tasks from local agent failure logs (original X post login-walled; secondary synthesis).

## [20. AutoResearch Related Work](../../Material-Collection/20-auto-research.md)

- **[AutoAutoResearch (rekursiv.ai)](./autoautoresearch.md)** ([Code](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [Blog](https://rekursiv.ai/blog/autoautoresearch/)) — Open-source multi-agent research stack (Trackinizer, Configgle, sagent) running 6,164 experiments in 3 days to set NanoChat SoTA.
- **[Recursive AutoResearch](./recursive-automated-ai-research.md)** ([Code](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [Blog](https://recursive.com/updates/first-steps-toward-automated-ai-research)) — Parallel multi-thread automated AI research system distilling three benchmark selection criteria suited to iterative automated discovery.
- **[Scientific Taste (RLCF)](./scientific-taste.md)** ([Paper](https://arxiv.org/abs/2603.14473) · [Code](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [Blog](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [Dataset](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)) — Constructs preference pairs via same-field, contemporaneous citation order and same-author deconfounding, then improves research ideation with comparison-based GRPO.

## [21. Data & Environment Synthesis](../../Material-Collection/21-data-synthesis.md)

- **[Data Taste (DatumWell)](./data-taste-datumwell.md)** ([Blog](https://datumwell.io/zh/blog) · [Social](https://x.com/allen_datumwell/status/2123813175644782633)) — DatumWell X Article on Data Taste (body behind login wall; records only verified public information).
- **[EnvOpt](./envopt.md)** ([Paper](https://arxiv.org/abs/2611.41901) · [Code](https://github.com/microsoft/EnvOpt) · [Blog](https://microsoft.github.io/EnvOpt/) · [Social](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)) — Closed-loop environment synthesis using a World→Scene→Task single source of truth and behavior probes, lifting learnable task rate from 21.4% to 58.5%.
- **[Recipe + Runtime Environment Synthesis](./recipe-runtime-env-synthesis.md)** ([Social](https://xhslink.cn/o/1NiK7fJbNnM)) — Xiaohongshu discussion on the "Recipe + Runtime" environment synthesis paradigm (original short link returns HTTP 404; background context only).

## [22. Multimodal & Video/Media Benchmarks](../../Material-Collection/22-multimodal-media-benchmark.md)

- **[MediaStormBench-CameraLog](./mediastormbench-cameralog.md)** ([Paper](https://arxiv.org/abs/2611.32172) · [Code](https://github.com/MediaStorm-Tech/MediaStormBench) · [Blog](https://tech.ysjf.com/mediastormbench) · [Dataset](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [Social](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)) — MediaStorm's production benchmark deriving positives, graded negatives, synthetic charts, and analytical baselines from one vendor-formula codebase.

## [23. Embodied AI & Robotics Benchmarks](../../Material-Collection/23-embodied-robotics-benchmark.md)

- **[Embodied First Exam](./embodied-first-exam.md)** ([Paper](https://arxiv.org/abs/2611.12177) · [Code](https://github.com/mll-lab-nu/embodied-first-exam) · [Blog](https://www.embodied-first-exam.ai/) · [Dataset](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)) — Unified Harbor robotics framework spanning 35 suites, 47 robots, and 1,156 tasks across three paired physical-constraint tiers.
