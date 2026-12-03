# Builder KB

[English](./README.md) | **中文**

任务设计、环境合成、真值构造与筛选相关文献和实验经验。

## 实验经验

- `2026-12-03` · [初期文献调研总结（Builder 视角）](./experiences/kb-bootstrap_2026-12-03_7f3a.zh.md)

全部记录与更新说明见 [experiences/](./experiences/README.zh.md)，新增经验参考 [TEMPLATE.md](./experiences/TEMPLATE.md)（中文模板见 [TEMPLATE.zh.md](./experiences/TEMPLATE.zh.md)）。

---

## 文献笔记索引（按标签）

共 41 篇（同一篇笔记可挂多个标签）；按原始调研方向查看见 [notes/](./notes/README.zh.md)，按实战引用查看见 [RANKING.zh.md](./RANKING.zh.md)。

**标签导航**：[难度与抗饱和](#难度与抗饱和) (21) · [沙箱与 Runtime](#沙箱与-runtime) (20) · [任务设计](#任务设计) (13) · [真值与参考解](#真值与参考解) (9) · [行为探针与筛选](#行为探针与筛选) (9) · [真实轨迹挖矿](#真实轨迹挖矿) (6) · [自动造题闭环](#自动造题闭环) (6) · [检索语料构建](#检索语料构建) (5) · [多智能体与实验编排](#多智能体与实验编排) (3)

### 难度与抗饱和

- **[AutoBenchmark (Meta RAM)](./notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料才能打破自主造题饱和。
- **[BenchHarness](./notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 规划-执行两阶段自动造题框架，能把已饱和旧数据集重铸为高难度多模态基准。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[DeepSearchQA](./notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域时间锚定因果链查全题集，65% 为多元素集合答案。
- **[Embodied First Exam](./notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身统一框架，以三档物理约束评测编码智能体控制边界。
- **[EvoCowork](./notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 20+ 开源维护者构建的 132 题生产代码可合并性基准，以精简欠规格指令与 80% 改写参考解防饱和。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 涵盖 6 大专业领域 21 种任务形态的 Harbor 基准，用六道专家门禁确保挑战真实性。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 真实仿真环境替代单轮无环境问答。
- **[KernelBench](./notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 按 4 级难度组织 PyTorch 到 GPU Kernel 的优化任务，支持基于执行反馈的多轮迭代。
- **[MediaStormBench-CameraLog](./notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视飓风实战基准，由单一厂商公式代码库同步派生正负样本、合成色卡与解析基线。
- **[metabench](./notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 基于 6,875 个模型作答构建的稀疏评测选点方法，配互斥 A/B 双集与选项置换防记忆。
- **[MultiKernelBench](./notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
- **[OmegaUse-OfficeVal](./notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗筛选的真实长流程办公任务集，单题平均人工耗时 2.32 小时。
- **[Recursive AutoResearch](./notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 并行多线自动化 AI 研究系统，总结了三项适合自动化研究迭代的基准选型标准。
- **[RSIBench-Infra](./notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡集群与多模态模型的跨栈系统优化基准，附 5 题单卡 Lite 轻量版。
- **[SOL-ExecBench](./notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 个前沿模型分层抽取 235 个 B200 算子任务，用对抗 Agent 探针排雷规格漏洞。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的组织协同编程基准，头部模型 F2P ~63% 但整题通过率不足 8%。
- **[TritonBench](./notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。
- **[ViDoRe V3](./notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题以消除抽取偏置。
- **[WideSearch](./notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题平均 44 网页、上千单元格的宽搜索表格基准，SOTA 整表成功率仍不足 5.1%。

### 沙箱与 Runtime

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 故障与训练任务构建的 22 题 Harbor 基准，含难度校准与去等待噪声方法。
- **[BankerToolBench](./notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者构建的端到端交付基准，用心理测量学蓝图与冻结 MCP 沙箱造题。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[BizFinBench.v2](./notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[CoworkEnv](./notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[Embodied First Exam](./notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身统一框架，以三档物理约束评测编码智能体控制边界。
- **[EnvAudit](./notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 自动化审计与加固 RL/代码评测环境的工具链，以双模式作弊探针排查坏题与坏环境。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 单一真值源与行为探针闭环造境，将有效任务率从 21.4% 提至 58.5%。
- **[EvoCowork](./notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FlashInfer-Bench](./notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，通过 apply() 将生成算子零侵入接入 SGLang/vLLM 实测。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 涵盖 6 大专业领域 21 种任务形态的 Harbor 基准，用六道专家门禁确保挑战真实性。
- **[gBench](./notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — 面向多套件与长程 Agent 的工程化评测运行时，含进度心跳中继与无密钥泄漏沙箱架构。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 真实仿真环境替代单轮无环境问答。
- **[KernelBench](./notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 按 4 级难度组织 PyTorch 到 GPU Kernel 的优化任务，支持基于执行反馈的多轮迭代。
- **[MultiKernelBench](./notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
- **[Recipe + Runtime 环境合成](./notes/recipe-runtime-env-synthesis.zh.md)**（[原帖](https://xhslink.cn/o/1NiK7fJbNnM)） — 关于“Recipe + Runtime”环境合成范式的小红书讨论（原短链 404，仅保留背景整理）。
- **[RSIBench-Infra](./notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡集群与多模态模型的跨栈系统优化基准，附 5 题单卡 Lite 轻量版。
- **[SOL-ExecBench](./notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 个前沿模型分层抽取 235 个 B200 算子任务，用对抗 Agent 探针排雷规格漏洞。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的组织协同编程基准，头部模型 F2P ~63% 但整题通过率不足 8%。
- **[SWE-Gym](./notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码任务，实证少量执行过滤轨迹与实例上限即可显著提分。

### 任务设计

- **[AutoBenchmark (Meta RAM)](./notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料才能打破自主造题饱和。
- **[BankerToolBench](./notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者构建的端到端交付基准，用心理测量学蓝图与冻结 MCP 沙箱造题。
- **[BenchHarness](./notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 规划-执行两阶段自动造题框架，能把已饱和旧数据集重铸为高难度多模态基准。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 20+ 开源维护者构建的 132 题生产代码可合并性基准，以精简欠规格指令与 80% 改写参考解防饱和。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 涵盖 6 大专业领域 21 种任务形态的 Harbor 基准，用六道专家门禁确保挑战真实性。
- **[FrontierPhysics](./notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理研究者基于本人原研项目构建的 56 题端到端科研基准，经 182→56 专家双审漏斗筛选。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 真实仿真环境替代单轮无环境问答。
- **[OmegaUse-OfficeVal](./notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗筛选的真实长流程办公任务集，单题平均人工耗时 2.32 小时。
- **[SpecEngineeringBench](./notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与定位。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的组织协同编程基准，头部模型 F2P ~63% 但整题通过率不足 8%。
- **[大bench时代生存指南 (JamesZhu1102)](./notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 从本机 Agent 翻车日志按“找-切-造-跑”提炼终端考题的实践经验（原 X 帖受限，二手整理）。
- **[数据 Taste (DatumWell)](./notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — DatumWell 关于数据 Taste 的 X 分享（原文受登录限制，仅保留公开信息）。

### 真值与参考解

- **[BizFinBench.v2](./notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[BrowseComp-Plus](./notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](./notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域时间锚定因果链查全题集，65% 为多元素集合答案。
- **[FinMathBench](./notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁研究开源的金融数学题生成引擎，用 148 条公式库与反向遮蔽构造零误差算术题。
- **[FreshStack](./notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题方案，用 GitHub 固定快照与多检索器池化将成本压至约 270 美元。
- **[MediaStormBench-CameraLog](./notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视飓风实战基准，由单一厂商公式代码库同步派生正负样本、合成色卡与解析基线。
- **[Soft-SVeRL (Cohere Labs)](./notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 用离线原子 Checklist 软奖励替代严格二元判分，并借保守 Replay 稳定自验证 RL 训练。
- **[SpecEngineeringBench](./notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与定位。
- **[TritonBench](./notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。

### 行为探针与筛选

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 故障与训练任务构建的 22 题 Harbor 基准，含难度校准与去等待噪声方法。
- **[CoworkEnv](./notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[EnvAudit](./notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 自动化审计与加固 RL/代码评测环境的工具链，以双模式作弊探针排查坏题与坏环境。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 单一真值源与行为探针闭环造境，将有效任务率从 21.4% 提至 58.5%。
- **[FrontierPhysics](./notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理研究者基于本人原研项目构建的 56 题端到端科研基准，经 182→56 专家双审漏斗筛选。
- **[metabench](./notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 基于 6,875 个模型作答构建的稀疏评测选点方法，配互斥 A/B 双集与选项置换防记忆。
- **[Scientific Taste (RLCF)](./notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以同领域同期引用偏序与同作者去混淆筛选偏好数据，并用对比式 GRPO 提升研究立意。
- **[SOL-ExecBench](./notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 个前沿模型分层抽取 235 个 B200 算子任务，用对抗 Agent 探针排雷规格漏洞。
- **[SWE-Gym](./notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码任务，实证少量执行过滤轨迹与实例上限即可显著提分。

### 真实轨迹挖矿

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 故障与训练任务构建的 22 题 Harbor 基准，含难度校准与去等待噪声方法。
- **[BizFinBench.v2](./notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[FlashInfer-Bench](./notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，通过 apply() 将生成算子零侵入接入 SGLang/vLLM 实测。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 20+ 开源维护者构建的 132 题生产代码可合并性基准，以精简欠规格指令与 80% 改写参考解防饱和。
- **[WideSearch](./notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题平均 44 网页、上千单元格的宽搜索表格基准，SOTA 整表成功率仍不足 5.1%。
- **[大bench时代生存指南 (JamesZhu1102)](./notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 从本机 Agent 翻车日志按“找-切-造-跑”提炼终端考题的实践经验（原 X 帖受限，二手整理）。

### 自动造题闭环

- **[AutoAutoResearch (rekursiv.ai)](./notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 开源多智能体实验框架（Trackinizer + Configgle + sagent），3 天跑 6,164 场实验刷新 NanoChat。
- **[AutoBenchmark (Meta RAM)](./notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料才能打破自主造题饱和。
- **[BenchHarness](./notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 规划-执行两阶段自动造题框架，能把已饱和旧数据集重铸为高难度多模态基准。
- **[CoworkEnv](./notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 单一真值源与行为探针闭环造境，将有效任务率从 21.4% 提至 58.5%。
- **[FinMathBench](./notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁研究开源的金融数学题生成引擎，用 148 条公式库与反向遮蔽构造零误差算术题。

### 检索语料构建

- **[BrowseComp-Plus](./notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](./notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域时间锚定因果链查全题集，65% 为多元素集合答案。
- **[FreshStack](./notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题方案，用 GitHub 固定快照与多检索器池化将成本压至约 270 美元。
- **[ViDoRe V3](./notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题以消除抽取偏置。
- **[WideSearch](./notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题平均 44 网页、上千单元格的宽搜索表格基准，SOTA 整表成功率仍不足 5.1%。

### 多智能体与实验编排

- **[AutoAutoResearch (rekursiv.ai)](./notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 开源多智能体实验框架（Trackinizer + Configgle + sagent），3 天跑 6,164 场实验刷新 NanoChat。
- **[Recursive AutoResearch](./notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 并行多线自动化 AI 研究系统，总结了三项适合自动化研究迭代的基准选型标准。
- **[Scientific Taste (RLCF)](./notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以同领域同期引用偏序与同作者去混淆筛选偏好数据，并用对比式 GRPO 提升研究立意。
