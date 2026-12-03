# Judge KB · Notes by Domain

**English** | [中文](./README.zh.md)

41 notes grouped by `Material-Collection/` domain. Browse by tag in [../README.md](../README.md).

## [01. Finance Benchmarks](../../Material-Collection/01-finance-benchmark.md)

- **[BankerToolBench](./bankertoolbench.md)** ([Paper](https://arxiv.org/abs/2604.11304) · [Code](https://github.com/Handshake-AI-Research/bankertoolbench) · [Blog](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [Dataset](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)) — 100 multi-file IB tasks with weighted expert rubrics and Gandalf, a sandboxed Agent-as-a-Judge surpassing human inter-rater agreement.
- **[BizFinBench.v2](./bizfinbench-v2.md)** ([Paper](https://arxiv.org/abs/2601.06401) · [Code](https://github.com/HiThink-Research/BizFinBench.v2) · [Blog](https://hithink-research.github.io/BizFinBench.v2/) · [Dataset](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)) — 28,860-task bilingual financial benchmark scored strictly via deterministic rules alongside a realistic simulated live market with slippage and fees.
- **[FinMathBench](./finmathbench.md)** ([Paper](https://doi.org/10.1609/aaai.v40i37.40358) · [Code](https://github.com/ant-research/FinMathBench)) — Six build-time computability and format hard-validation gates in a formula-driven financial math generator.

## [06. Code Benchmarks](../../Material-Collection/06-code-benchmark.md)

- **[FrontierCode 2.0](./frontiercode-2.md)** ([Blog](https://cognition.com/blog/frontier-code-2.0)) — Tech-Lead-grade grading via six hybrid verifiers, blocker zero-gates, Hack Report calibration, and two-tier web anti-cheat scanning.
- **[SpecEngineeringBench](./specengineeringbench.md)** ([Paper](https://arxiv.org/abs/2611.32973) · [Code](https://github.com/TokenWave-AI/SpecEngineeringBench) · [Blog](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [Dataset](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)) — Exposes severe decoupling between test pass rate/coverage and defect detection, as 67.4% of agent-written tests treat buggy code as oracle.
- **[SWE-Gym](./swe-gym.md)** ([Paper](https://arxiv.org/abs/2412.21139) · [Code](https://github.com/SWE-Gym/SWE-Gym) · [Dataset](https://huggingface.co/SWE-Gym)) — Repo-level SWE execution suite demonstrating ORM verifier test-time scaling while warning of Git-history shortcut exploits.

## [07. Cowork & Multi-Turn Interaction Benchmarks](../../Material-Collection/07-cowork-multi-turn-benchmark.md)

- **[CoworkEnv](./coworkenv.md)** ([Paper](https://arxiv.org/abs/2610.24960) · [Code](https://github.com/HKUST-KnowComp/CoworkEnv) · [Blog](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)) — Multi-service Cowork environment synthesis pairing a synthetic grading triplet gate and teacher three-bucket filtering for solvability.
- **[EvoCowork](./evocowork.md)** ([Paper](https://arxiv.org/abs/2610.14828) · [Code](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)) — 240-task office deliverable benchmark revealing that white-box grader audits and blind human error rank the four modalities in exact reverse order.
- **[FrontierCowork](./frontiercowork.md)** ([Paper](https://arxiv.org/abs/2611.41685) · [Code](https://github.com/nf202/FrontierCowork)) — 120-task 6-domain workplace benchmark verifying deliverables via in-place Excel recalculation, hash receipts, and blind active-inspection VLM review.
- **[OmegaUse-OfficeVal](./omegause-officeval.md)** ([Paper](https://arxiv.org/abs/2607.27155) · [Code](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [Blog](https://omegause-officeval.github.io/) · [Dataset](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)) — 100-task office benchmark pairing deterministic code graders, multiplicative usability gates, symmetric rework penalties, and labor/price weighting.
- **[SWE-CoWork](./swe-cowork.md)** ([Paper](https://arxiv.org/abs/2611.20218) · [Code](https://github.com/TokenWave-AI/swe-cowork-bench) · [Blog](https://tokenwave-ai.github.io/swe-cowork-page) · [Dataset](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)) — Organizational coding benchmark pairing fixed F2P/P2P contracts with requirement-level trajectory auditing, showing 31% of self-reported completed requirements fail tests.

## [08. Long-Horizon Benchmarks](../../Material-Collection/08-long-horizon-benchmark.md)

- **[GDPx (SemiAnalysis)](./gdpx.md)** ([Blog](https://gdpx.semianalysis.com/)) — Enforces first-try-pass Agentic QA against QA gaming alongside an 11-domain arsenal of deterministic, perturbation, statistical, and alignment verifiers.

## [09. Infra Benchmarks](../../Material-Collection/09-infra-benchmark.md)

- **[FlashInfer-Bench](./flashinfer-bench.md)** ([Paper](https://arxiv.org/abs/2601.00227) · [Code](https://github.com/flashinfer-ai/flashinfer-bench) · [Blog](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [Dataset](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)) — Real-trace LLM kernel benchmark featuring three-tier numerical verification and dual-mode CUDA process isolation.
- **[KernelBench](./kernelbench.md)** ([Paper](https://arxiv.org/abs/2502.10517) · [Code](https://github.com/ScalingIntelligence/KernelBench) · [Blog](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [Dataset](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)) — 250-task GPU kernel benchmark establishing executable oracles, the tunable fast_p speedup metric, and static anti-cheating checks.
- **[MultiKernelBench](./multikernelbench.md)** ([Paper](https://arxiv.org/abs/2507.17773) · [Code](https://github.com/wzzll123/MultiKernelBench)) — Cross-platform 285-task kernel benchmark spanning GPU, NPU, and TPU with AST allowlist/blocklist auditing to block library-call cheating.
- **[RSIBench-Infra](./rsibench-infra.md)** ([Paper](https://arxiv.org/abs/2611.24395) · [Blog](https://rsibench-infra.github.io)) — 20 production-scale training and inference tasks pairing OCI-layer three-job isolation, positive/negative training gates, and system-level SOL scoring.
- **[SOL-ExecBench](./sol-execbench.md)** ([Paper](https://arxiv.org/abs/2603.19173) · [Code](https://github.com/NVIDIA/sol-execbench) · [Blog](https://research.nvidia.com/benchmarks/sol-execbench) · [Dataset](https://huggingface.co/datasets/nvidia/SOL-ExecBench)) — Replaces relative speedup with hardware-bounded SOL Score and builds an industrial anti-cheating sandbox informed by 589 real reward hacks.
- **[TritonBench](./tritonbench.md)** ([Paper](https://arxiv.org/abs/2502.14752) · [Code](https://github.com/thunlp/TritonBench) · [Dataset](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)) — Dual-channel Triton operator benchmark introducing multi-branch correctness checks and hardware-peak GPU Efficiency metrics.

## [12. Knowledge Retrieval Benchmarks](../../Material-Collection/12-knowledge-retrieval-benchmark.md)

- **[BrowseComp-Plus](./browsecomp-plus.md)** ([Paper](https://aclanthology.org/2026.acl-long.1023/) · [Code](https://github.com/texttron/BrowseComp-Plus) · [Blog](https://texttron.github.io/BrowseComp-Plus/) · [Dataset](https://huggingface.co/datasets/Tevatron/browsecomp-plus)) — Anchors BrowseComp to 100K human-verified static documents and uses an open-weight judge to disentangle reasoning from retrieval.
- **[DeepSearchQA](./deepsearchqa.md)** ([Paper](https://arxiv.org/abs/2601.20975) · [Code](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [Blog](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [Dataset](https://huggingface.co/datasets/google/deepsearchqa)) — 900-task multi-step recall benchmark pairing set F1 with an explicit "extraneous answers" state to expose hedging.
- **[FreshStack](./freshstack.md)** ([Paper](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [Code](https://github.com/fresh-stack/freshstack) · [Blog](https://fresh-stack.github.io/) · [Dataset](https://huggingface.co/datasets/freshstack/queries-oct-2024)) — Decomposes answers into Grading-Notes nuggets, filters unsupported queries, and evaluates RAG with Coverage@20 and strict accuracy.
- **[ViDoRe V3](./vidore-v3.md)** ([Paper](https://aclanthology.org/2026.acl-long.755/) · [Code](https://github.com/illuin-tech/vidore-benchmark) · [Blog](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [Dataset](https://huggingface.co/collections/vidore/vidore-benchmark-v3)) — Enterprise multimodal RAG benchmark calibrating evaluation via 6-LLM closed-book stratification, high-recall pre-filtering, and 5-run stability checks.
- **[WideSearch](./widesearch.md)** ([Paper](https://arxiv.org/abs/2508.07999) · [Code](https://github.com/ByteDance-Seed/WideSearch) · [Blog](https://widesearch-seed.github.io/) · [Dataset](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)) — 200-task broad tabular recall benchmark combining semantic primary-key joins, column-level hybrid verifiers, and >95% per-task judge calibration.

## [15. Math & Physics Benchmarks](../../Material-Collection/15-math-physics-benchmark.md)

- **[FrontierPhysics](./frontierphysics.md)** ([Paper](https://arxiv.org/abs/2611.06910) · [Code](https://github.com/benchflow-ai/benchflow) · [Blog](https://www.benchflow.ai/frontierphysics)) — Combines deterministic verifiers with sandboxed Agent-as-Judge gating, audited across 168 runs, 33 author papers (96.2%), and cross-model re-grading.

## [17. Auto Research Benchmarks](../../Material-Collection/17-auto-research-benchmark.md)

- **[AgenticRL-Bench](./agenticrl-bench.md)** ([Code](https://github.com/eigent-ai/agenticrl-bench) · [Blog](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [Dataset](https://huggingface.co/datasets/EigentAI/agenticrl-bench)) — A 22-task agentic-RL benchmark exposing 91% false completion claims, with clue linting and red-teamed graders.

## [19. Auto-Benchmark Research](../../Material-Collection/19-auto-benchmark.md)

- **[AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md)** ([Paper](https://arxiv.org/abs/2610.38882) · [Code](https://github.com/facebookresearch/RAM) · [Blog](https://facebookresearch.github.io/RAM/blogs/autobench/)) — Meta RAM's synthesis loop validating reference-solution admission gates, five-axis review, and held-out anti-overfitting audits.
- **[BenchHarness](./benchharness.md)** ([Paper](https://arxiv.org/abs/2606.06462) · [Code](https://github.com/Shiyun-x/Benchmark-Agent) · [Blog](https://benchmarkagent.github.io/)) — Multimodal synthesis framework achieving 98.2% human-verified item correctness via orthogonal error attribution and pre-refinement error audits.
- **[Benchmarks' Last Exam](./benchmarks-last-exam.md)** ([Paper](https://arxiv.org/abs/2611.27622) · [Code](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [Blog](https://benchmarks-last-exam.com/)) — Audits 749 tasks across 8 benchmarks, finding 71.7% of defects penalize valid solutions while fresh patch containers cut exploits 5.5×.
- **[EnvAudit](./envaudit.md)** ([Paper](https://arxiv.org/abs/2606.16062) · [Blog](https://envaudit.shreshthrajan.com) · [Social](https://x.com/shreshthrajan/status/2125319665081532500)) — Exposes 28.5% SWE-bench hackability and 61.9% LLM test defects, enforcing gold-gated Docker checks and zero-LLM grader mutation tests.
- **[EvalOpt (Microsoft AgentOpt)](./evalopt.md)** ([Paper](https://arxiv.org/abs/2612.02431) · [Code](https://github.com/microsoft/EvalOpt) · [Blog](https://microsoft.github.io/EvalOpt/)) — Evolves pointwise open-ended evaluators via cross-source disagreement mining and split implementation/effectiveness checks, hitting 69.6% agreement across 19 domains.
- **[gBench](./gbench.md)** ([Code](https://github.com/google-deepmind/gbench)) — DeepMind's unified evaluation harness securing leaderboard trustworthiness via dual-hash anti-drift, hard-error separation, and chat-template twin probes.
- **[metabench](./metabench.md)** ([Paper](https://arxiv.org/abs/2407.12844) · [Code](https://github.com/adkipnis/metabench) · [Dataset](https://huggingface.co/datasets/HCAI/metabench)) — Compresses 28,632 items to <3% (858 items) via 1D-IRT and Fisher information, reconstructing aggregate scores at 0.58% RMSE.
- **[Soft-SVeRL (Cohere Labs)](./soft-sverl.md)** ([Paper](https://arxiv.org/abs/2605.28561) · [Blog](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [Social](https://x.com/Cohere_Labs/status/2125269188172464243)) — Theoretically characterizes the atomic-checklist bias-variance trade-off and reveals how parameter-shared self-judges inevitably suffer always-yes collapse.
- **[Terminal-Bench Trajectory Guide (JamesZhu1102)](./terminal-bench-trajectory-guide.md)** ([Social](https://x.com/JamesZhu1102/status/2126350662892138733)) — Enforces dual verifier stress tests—mutation checks against false passes and blind alternatives against overfitting (X post login-walled; secondary synthesis).

## [20. AutoResearch Related Work](../../Material-Collection/20-auto-research.md)

- **[AutoAutoResearch (rekursiv.ai)](./autoautoresearch.md)** ([Code](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [Blog](https://rekursiv.ai/blog/autoautoresearch/)) — Multi-agent research system preserving negative results in an epistemic graph while exposing inherited-recipe confounding.
- **[Recursive AutoResearch](./recursive-automated-ai-research.md)** ([Code](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [Blog](https://recursive.com/updates/first-steps-toward-automated-ai-research)) — Sets SoTA across three AI research benchmarks while showing that anti-reward-hacking detectors must co-evolve alongside search strength.
- **[Scientific Taste (RLCF)](./scientific-taste.md)** ([Paper](https://arxiv.org/abs/2603.14473) · [Code](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [Blog](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [Dataset](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)) — Trains Scientific Judge on 720K citation-preference pairs with strong temporal and cross-discipline generalization, enforcing strict position-swap consistency.

## [21. Data & Environment Synthesis](../../Material-Collection/21-data-synthesis.md)

- **[Data Taste (DatumWell)](./data-taste-datumwell.md)** ([Blog](https://datumwell.io/zh/blog) · [Social](https://x.com/allen_datumwell/status/2123813175644782633)) — DatumWell X Article on Data Taste (body behind login wall; records only verified public information).
- **[EnvOpt](./envopt.md)** ([Paper](https://arxiv.org/abs/2611.41901) · [Code](https://github.com/microsoft/EnvOpt) · [Blog](https://microsoft.github.io/EnvOpt/) · [Social](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)) — State-first checkers, zero-free-credit guards, white-box positive/negative contracts, and meta-verified review from Microsoft's AgentOpt loop.

## [22. Multimodal & Video/Media Benchmarks](../../Material-Collection/22-multimodal-media-benchmark.md)

- **[MediaStormBench-CameraLog](./mediastormbench-cameralog.md)** ([Paper](https://arxiv.org/abs/2611.32172) · [Code](https://github.com/MediaStorm-Tech/MediaStormBench) · [Blog](https://tech.ysjf.com/mediastormbench) · [Dataset](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [Social](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)) — Film-production Log-curve benchmark probing genuine visual perception via answer-absent abstention checks and cross-brand camera decoupling.

## [23. Embodied AI & Robotics Benchmarks](../../Material-Collection/23-embodied-robotics-benchmark.md)

- **[Embodied First Exam](./embodied-first-exam.md)** ([Paper](https://arxiv.org/abs/2611.12177) · [Code](https://github.com/mll-lab-nu/embodied-first-exam) · [Blog](https://www.embodied-first-exam.ai/) · [Dataset](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)) — Pre-inclusion red-team grader gates, HTTP simulator isolation, settle/hold windows, and quantified 12 pp harness variance.
