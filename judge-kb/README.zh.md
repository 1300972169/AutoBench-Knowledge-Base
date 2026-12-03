# Judge KB

[English](./README.md) | **中文**

评测、核验、反作弊与 Judge 校准相关文献和实验经验。

## 实验经验

- `2026-12-03` · [初期文献调研总结（Judge 视角）](./experiences/kb-bootstrap_2026-12-03_9c4e.zh.md)

全部记录与更新说明见 [experiences/](./experiences/README.zh.md)，新增经验参考 [TEMPLATE.md](./experiences/TEMPLATE.md)（中文模板见 [TEMPLATE.zh.md](./experiences/TEMPLATE.zh.md)）。

---

## 文献笔记索引（按标签）

共 41 篇（同一篇笔记可挂多个标签）；按原始调研方向查看见 [notes/](./notes/README.zh.md)，按实战引用查看见 [RANKING.zh.md](./RANKING.zh.md)。

**标签导航**：[反作弊与隔离](#反作弊与隔离) (17) · [可解性与判分器自检](#可解性与判分器自检) (15) · [确定性验证](#确定性验证) (14) · [Judge 校准与对齐](#judge-校准与对齐) (13) · [Rubric 设计](#rubric-设计) (11) · [题目真实性与去泄漏](#题目真实性与去泄漏) (11) · [开放域与交付物评审](#开放域与交付物评审) (6) · [性能与抗饱和指标](#性能与抗饱和指标) (5) · [统计稳健性与防漂移](#统计稳健性与防漂移) (4)

### 反作弊与隔离

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附环境线索 Lint 与红队审判实践。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将作弊率降 5.5 倍。
- **[DeepSearchQA](./notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — 900 题多步查全基准，用集合 F1 与独立“多余答案”状态识别模型撒大网对冲行为。
- **[Embodied First Exam](./notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 服务隔离与稳定窗口防瞬态误判，量化 Harness 最高 12pp 偏差。
- **[EnvAudit](./notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭示 SWE-bench 28.5% 作弊漏洞与 LLM 测试 61.9% 缺陷率，用金标准门控与变异测试验判分器。
- **[FlashInfer-Bench](./notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 基于真实 LLM 推理 Trace 的 Kernel 基准，提供三态数值校验与双模 CUDA 进程隔离。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 以六类混合裁判、Blocker 硬门控、Hack Report 校准与联网防作弊扫描实现 Tech-Lead 级判分。
- **[gBench](./notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，用双哈希防漂移、Hard-Error 分离与模板泄漏孪生探针保障榜单可信。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 以首轮一次性通过 Agentic QA 防刷检，并汇集 11 域防作弊确定性/扰动/统计/对齐判分体系。
- **[KernelBench](./notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，确立可执行 Oracle、可调加速阈值 fast_p 与静态防作弊检查。
- **[MediaStormBench-CameraLog](./notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视 Log 曲线识别基准，用缺选项拒答与跨机身解耦探针检验模型是否真看懂画面。
- **[MultiKernelBench](./notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
- **[Recursive AutoResearch](./notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 的同时证实：搜索越强，反 Reward-Hacking 检测越需同步升级。
- **[RSIBench-Infra](./notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 20 个生产级推理/训练系统任务，用 OCI 镜像层三作业隔离、正负控训练门控与系统级 SOL 评分。
- **[SOL-ExecBench](./notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 用硬件光速上界 SOL Score 替代相对加速比，并基于 589 例真实作弊构建工业级防作弊沙箱。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 仓库组织协同编程基准，用固定 F2P/P2P 契约与需求级轨迹溯源揭示 31% 自报完成需求实测失败。
- **[SWE-Gym](./notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，展示 ORM Verifier 推理扩展能力，并警示 Git 历史泄漏作弊风险。

### 可解性与判分器自检

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附环境线索 Lint 与红队审判实践。
- **[BenchHarness](./notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 多模态自动造题框架，在 16 套基准上达 98.2% 人工核验正确率，并前置验真错题。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将作弊率降 5.5 倍。
- **[CoworkEnv](./notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[Embodied First Exam](./notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 服务隔离与稳定窗口防瞬态误判，量化 Harness 最高 12pp 偏差。
- **[EnvAudit](./notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭示 SWE-bench 28.5% 作弊漏洞与 LLM 测试 61.9% 缺陷率，用金标准门控与变异测试验判分器。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与白盒契约验收体系。
- **[EvoCowork](./notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，发现白盒代码检查与盲审人工误差在四模态上排序完全相反。
- **[FinMathBench](./notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 金融数学题库生成器的 6 道生成期可计算性与格式硬校验规则。
- **[FreshStack](./notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用 Grading-Notes 拆解原子要点并剔除含未支撑要点题，结合覆盖度与严格准确度评测 RAG。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业工作基准，采用 Excel 原地改数重算与独立盲审验证真实交付物。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 以首轮一次性通过 Agentic QA 防刷检，并汇集 11 域防作弊确定性/扰动/统计/对齐判分体系。
- **[RSIBench-Infra](./notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 20 个生产级推理/训练系统任务，用 OCI 镜像层三作业隔离、正负控训练门控与系统级 SOL 评分。
- **[SpecEngineeringBench](./notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 揭示高测试通过率/覆盖率与真实缺陷检出率严重脱钩（67.4% 测试直接把错代码当真值）。
- **[大bench时代生存指南 (JamesZhu1102)](./notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 强调判分器须过“破坏参考解防漏判 + 盲解防误判”双向体检（原 X 帖受限，二手交叉整理）。

### 确定性验证

- **[AutoAutoResearch (rekursiv.ai)](./notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 多智能体自主研究系统，用认识论图库留存负结果，并警示继承配方会混淆真实增益。
- **[BizFinBench.v2](./notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[CoworkEnv](./notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[Embodied First Exam](./notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 服务隔离与稳定窗口防瞬态误判，量化 Harness 最高 12pp 偏差。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与白盒契约验收体系。
- **[FinMathBench](./notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 金融数学题库生成器的 6 道生成期可计算性与格式硬校验规则。
- **[FlashInfer-Bench](./notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 基于真实 LLM 推理 Trace 的 Kernel 基准，提供三态数值校验与双模 CUDA 进程隔离。
- **[GDPx (SemiAnalysis)](./notes/gdpx.zh.md)**（[博客](https://gdpx.semianalysis.com/)） — 以首轮一次性通过 Agentic QA 防刷检，并汇集 11 域防作弊确定性/扰动/统计/对齐判分体系。
- **[KernelBench](./notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，确立可执行 Oracle、可调加速阈值 fast_p 与静态防作弊检查。
- **[MultiKernelBench](./notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
- **[OmegaUse-OfficeVal](./notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 100 题办公基准，以可用性硬熔断、对称返工负权与工时/市场价加权构建纯代码判分器。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 仓库组织协同编程基准，用固定 F2P/P2P 契约与需求级轨迹溯源揭示 31% 自报完成需求实测失败。
- **[SWE-Gym](./notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，展示 ORM Verifier 推理扩展能力，并警示 Git 历史泄漏作弊风险。
- **[TritonBench](./notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道基准，引入多分支正确性检验与硬件峰值 GPU Efficiency 指标。

### Judge 校准与对齐

- **[AutoBenchmark (Meta RAM)](./notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题闭环，验证参考解准入门控与外部 Held-Out 模型防过拟合。
- **[BankerToolBench](./notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 100 项投行多文件任务，配备专家加权 Rubric 与沙箱裁判 Gandalf，一致率超人类标注者。
- **[BrowseComp-Plus](./notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[EnvOpt](./notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与白盒契约验收体系。
- **[EvalOpt (Microsoft AgentOpt)](./notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[EvoCowork](./notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，发现白盒代码检查与盲审人工误差在四模态上排序完全相反。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 以六类混合裁判、Blocker 硬门控、Hack Report 校准与联网防作弊扫描实现 Tech-Lead 级判分。
- **[FrontierPhysics](./notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与 Agent-as-Judge 门控，经 168 次审计、33 篇原稿 96.2% 校准与跨模型重评。
- **[Scientific Taste (RLCF)](./notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 用 72 万对引用偏序训练 Scientific Judge，跨时间与学科泛化，强调双序互换一致率。
- **[Soft-SVeRL (Cohere Labs)](./notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 理论刻画原子 Checklist 的偏差-方差权衡，揭示同源自裁判必然触发 Always-Yes 坍塌。
- **[SWE-CoWork](./notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 仓库组织协同编程基准，用固定 F2P/P2P 契约与需求级轨迹溯源揭示 31% 自报完成需求实测失败。
- **[ViDoRe V3](./notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态企业 RAG 基准，用 6-LLM 闭卷分层、高召回预筛与 5 次重复稳定性压测校准裁判。
- **[WideSearch](./notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，用主键语义对齐与列级混合评分，逐题校准至人机一致率 >95%。

### Rubric 设计

- **[BankerToolBench](./notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 100 项投行多文件任务，配备专家加权 Rubric 与沙箱裁判 Gandalf，一致率超人类标注者。
- **[Benchmarks' Last Exam](./notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将作弊率降 5.5 倍。
- **[DeepSearchQA](./notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — 900 题多步查全基准，用集合 F1 与独立“多余答案”状态识别模型撒大网对冲行为。
- **[EvalOpt (Microsoft AgentOpt)](./notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[FreshStack](./notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用 Grading-Notes 拆解原子要点并剔除含未支撑要点题，结合覆盖度与严格准确度评测 RAG。
- **[FrontierCode 2.0](./notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0)） — 以六类混合裁判、Blocker 硬门控、Hack Report 校准与联网防作弊扫描实现 Tech-Lead 级判分。
- **[FrontierPhysics](./notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与 Agent-as-Judge 门控，经 168 次审计、33 篇原稿 96.2% 校准与跨模型重评。
- **[OmegaUse-OfficeVal](./notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 100 题办公基准，以可用性硬熔断、对称返工负权与工时/市场价加权构建纯代码判分器。
- **[Soft-SVeRL (Cohere Labs)](./notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 理论刻画原子 Checklist 的偏差-方差权衡，揭示同源自裁判必然触发 Always-Yes 坍塌。
- **[WideSearch](./notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，用主键语义对齐与列级混合评分，逐题校准至人机一致率 >95%。
- **[数据 Taste (DatumWell)](./notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — DatumWell 关于数据 Taste 的 X 分享（原文受登录限制，仅保留公开信息）。

### 题目真实性与去泄漏

- **[AutoBenchmark (Meta RAM)](./notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题闭环，验证参考解准入门控与外部 Held-Out 模型防过拟合。
- **[BenchHarness](./notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 多模态自动造题框架，在 16 套基准上达 98.2% 人工核验正确率，并前置验真错题。
- **[BizFinBench.v2](./notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[BrowseComp-Plus](./notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业工作基准，采用 Excel 原地改数重算与独立盲审验证真实交付物。
- **[MediaStormBench-CameraLog](./notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视 Log 曲线识别基准，用缺选项拒答与跨机身解耦探针检验模型是否真看懂画面。
- **[Scientific Taste (RLCF)](./notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 用 72 万对引用偏序训练 Scientific Judge，跨时间与学科泛化，强调双序互换一致率。
- **[SpecEngineeringBench](./notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 揭示高测试通过率/覆盖率与真实缺陷检出率严重脱钩（67.4% 测试直接把错代码当真值）。
- **[ViDoRe V3](./notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态企业 RAG 基准，用 6-LLM 闭卷分层、高召回预筛与 5 次重复稳定性压测校准裁判。
- **[大bench时代生存指南 (JamesZhu1102)](./notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 强调判分器须过“破坏参考解防漏判 + 盲解防误判”双向体检（原 X 帖受限，二手交叉整理）。
- **[数据 Taste (DatumWell)](./notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — DatumWell 关于数据 Taste 的 X 分享（原文受登录限制，仅保留公开信息）。

### 开放域与交付物评审

- **[BankerToolBench](./notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 100 项投行多文件任务，配备专家加权 Rubric 与沙箱裁判 Gandalf，一致率超人类标注者。
- **[EvalOpt (Microsoft AgentOpt)](./notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[EvoCowork](./notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，发现白盒代码检查与盲审人工误差在四模态上排序完全相反。
- **[FrontierCowork](./notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业工作基准，采用 Excel 原地改数重算与独立盲审验证真实交付物。
- **[FrontierPhysics](./notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与 Agent-as-Judge 门控，经 168 次审计、33 篇原稿 96.2% 校准与跨模型重评。
- **[OmegaUse-OfficeVal](./notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 100 题办公基准，以可用性硬熔断、对称返工负权与工时/市场价加权构建纯代码判分器。

### 性能与抗饱和指标

- **[AgenticRL-Bench](./notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附环境线索 Lint 与红队审判实践。
- **[KernelBench](./notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，确立可执行 Oracle、可调加速阈值 fast_p 与静态防作弊检查。
- **[RSIBench-Infra](./notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 20 个生产级推理/训练系统任务，用 OCI 镜像层三作业隔离、正负控训练门控与系统级 SOL 评分。
- **[SOL-ExecBench](./notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 用硬件光速上界 SOL Score 替代相对加速比，并基于 589 例真实作弊构建工业级防作弊沙箱。
- **[TritonBench](./notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道基准，引入多分支正确性检验与硬件峰值 GPU Efficiency 指标。

### 统计稳健性与防漂移

- **[AutoAutoResearch (rekursiv.ai)](./notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 多智能体自主研究系统，用认识论图库留存负结果，并警示继承配方会混淆真实增益。
- **[gBench](./notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，用双哈希防漂移、Hard-Error 分离与模板泄漏孪生探针保障榜单可信。
- **[metabench](./notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 用 1D-IRT 与 Fisher 信息把 2.8 万题压至 <3%（858 题），以 0.58% RMSE 高保真还原总榜。
- **[Recursive AutoResearch](./notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 的同时证实：搜索越强，反 Reward-Hacking 检测越需同步升级。
