# Reading Notes Index（逐篇阅读笔记总索引 · Layer 2）

> 对应 [`Material-Collection/`](../Material-Collection/README.md) 中全部去重工作的逐篇精读笔记。每行均直接链接至阅读笔记与原始外链。

- **总计**：**36 篇**（一手核验 33 篇，受限标注 3 篇）
- **按主题索引**：[`judge-kb/_index.md`](../judge-kb/_index.md) · [`builder-kb/_index.md`](../builder-kb/_index.md) · [`auto-research/_index.md`](../auto-research/_index.md)

## 01-财务-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [BankerToolBench](./bankertoolbench.md) | [论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench) | `judge, builder, meta` | 5/5/4 | `verified-primary` | Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。 |
| [BizFinBench.v2](./bizfinbench-v2.md) | [论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2) | `judge, builder` | 4/4/2 | `verified-primary` | 同花顺与上财构建的中美股市双语真实用户金融评测集（28,860 题，8 离线 + 2 在线任务），全规则可验证判分并引入含滑点/手续费的实时模拟交易系统，GPT-5 零样本仅 61.5%（人类专家 84.8%）。 |
| [FinMathBench](./finmathbench.md) | [论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench) | `judge, builder` | 3/5/2 | `verified-primary` | 蚂蚁研究发布的公式驱动金融数学题库生成引擎（AAAI-26），基于 Groovy 表达式执行器实现 Mask-for-Solve 单公式逆向设题、层级 DAG 多公式 N1–N4 组合及可计算性/约束自动化校验。 |

## 06-Code-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [SpecEngineeringBench](./specengineeringbench.md) | [论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench) | `judge, builder` | 5/4/3 | `verified-primary` | 评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。 |
| [SWE-Gym](./swe-gym.md) | [论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym) | `judge, builder, meta` | 4/5/4 | `verified-primary` | 首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。 |

## 07-Cowork-和多轮交互-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [CoworkEnv](./coworkenv.md) | [论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1) | `judge, builder, meta` | 4/5/4 | `verified-primary` | 能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。 |
| [EvoCowork](./evocowork.md) | [论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark) | `judge, builder, meta` | 5/5/5 | `verified-primary` | 240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。 |
| [FrontierCowork](./frontiercowork.md) | [论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork) | `judge, builder, meta` | 5/5/4 | `verified-primary` | 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。 |
| [OmegaUse-OfficeVal](./omegause-officeval.md) | [论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal) | `judge, builder, meta` | 5/4/4 | `verified-primary` | 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。 |

## 09-Infra-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [FlashInfer-Bench](./flashinfer-bench.md) | [论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace) | `judge, builder, meta` | 5/5/5 | `verified-primary` | 首个打通“真实推理 Trace 造题 → 分型容差/隔离评测 → apply() 零代码改动热替换进 SGLang/vLLM”的闭环 GPU Kernel 生产基准，确立了被后续 SOL-ExecBench 沿用的 FlashInfer Trace 四元组标准协议。 |
| [KernelBench](./kernelbench.md) | [论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench) | `judge, builder, meta` | 5/5/4 | `verified-primary` | ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。 |
| [MultiKernelBench](./multikernelbench.md) | [论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench) | `judge, builder` | 4/5/3 | `verified-primary` | 面向异构多硬件平台（NVIDIA GPU / 华为昇腾 NPU / Google TPU，仓库后续扩至 Intel SYCL 与摩尔线程 MUSA）的 285 题 14 细粒度功能类 Kernel 基准，以插件化后端抽象层与类感知 One-shot 破解低资源硬件泛化瓶颈。 |
| [RSIBench-Infra](./rsibench-infra.md) | [论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io) | `judge, builder, meta` | 5/5/5 | `verified-primary` | 首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。 |
| [SOL-ExecBench](./sol-execbench.md) | [论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench) | `judge, builder, meta` | 5/5/5 | `verified-primary` | NVIDIA 将 GPU 评测从“超越可变软件基线”重构为“逼近硬件光速极限（Speed-of-Light）”的标杆基准：124 前沿模型抽取 235 题（含反向传播与 NVFP4）、SOLAR 解析上界与 SOL Score（r=0.981），以及捕获 14.5% 真实 Agent 作弊的工业级反作弊沙箱。 |
| [TritonBench](./tritonbench.md) | [论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a) | `judge, builder` | 4/5/3 | `verified-primary` | ACL 2025 Findings 首个面向 Triton DSL 算子生成的双通道基准：以 184 个真实 GitHub 算子（G）+ 166 个 PyTorch 接口对齐算子（T）互补覆盖高频与长尾场景，引入多分支测试与硬件理论峰值 GPU Efficiency 指标。 |

## 12-知识检索-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [BrowseComp-Plus](./browsecomp-plus.md) | [论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus) | `judge, builder, meta` | 5/5/4 | `verified-primary` | 将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。 |
| [DeepSearchQA](./deepsearchqa.md) | [论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa) | `judge, builder` | 5/4/3 | `verified-primary` | Google DeepMind 提出的 900 题因果链式多步查全基准（65% 为集合型答案），用集合 F1 与四类互斥状态（含“含多余项对冲”诊断）刻画深度研究 Agent 的召回-精度与停止准则瓶颈。 |
| [FreshStack](./freshstack.md) | [论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024) | `judge, builder, meta` | 5/5/4 | `verified-primary` | NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。 |
| [ViDoRe V3](./vidore-v3.md) | [论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3) | `judge, builder` | 5/5/3 | `verified-primary` | Illuin 与 NVIDIA 投入 12,000 人工小时打造的 10 域企业级多模态跨语言 RAG 基准（26,000 页、3,099 题 × 6 语种、8 公开 + 2 私有盲测），首创盲上下文出题、高召回 VLM 预筛+人工分级相关性/自由边界框定位/答案融合，贯通检索、生成与视觉溯源全链路（ACL 2026）。 |
| [WideSearch](./widesearch.md) | [论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch) | `judge, builder` | 5/5/3 | `verified-primary` | 字节跳动 Seed 提出的 200 题中英双语大规模结构化查全基准，要求输出严格 Markdown 表格并采用“主键语义对齐 + 列级规则/LLM 混合判分”（与专家一致率 ≥97.8%），揭示当前顶尖搜索 Agent 整表成功率仅 ≤5.1%。 |

## 17-Auto-Research-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [AgenticRL-Bench](./agenticrl-bench.md) | [代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench) | `judge, builder, meta` | 5/5/5 | `verified-primary` | Eigent AI 基于真实 Agentic-RL 生产故障与 4×H200 训练任务打造的 22 题 Harbor 基准，7 大前沿 Agent 可验证题最高 pass@1 仅 14.0%，且 91% 未解尝试自称完成，直击自主研发闭环的自我验收盲区与反作弊工程实践。 |

## 19-Auto-Benchmark-相关工作

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) | [论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/) | `judge, builder, meta` | 4/5/5 | `verified-primary` | Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。 |
| [BenchHarness](./benchharness.md) | [论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/) | `judge, builder, meta` | 4/5/4 | `verified-primary` | CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。 |
| [EnvAudit](./envaudit.md) | [论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [帖子](https://x.com/shreshthrajan/status/2125319665081532500) | `judge, builder` | 5/5/4 | `verified-primary` | Shreshth Rajan 提出的 RL 环境与代码 Benchmark 反 Reward-Hacking 自动化审计与加固框架：揭示 SWE-bench Verified 28.5% 可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 +14.14 pp）及 LLM 生成增强测试高达 61.9% 自身通不过金标准，并以 Docker Gold-Sanity 门控、双盲/白盒作弊探测与零 LLM Grader 变异测试闭环修复。 |
| [EvalOpt (Microsoft AgentOpt)](./evalopt.md) | [论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/) | `judge, meta` | 5/3/5 | `verified-primary` | Microsoft AgentOpt 团队提出面向开放域任务的固定权重裁判自动演化框架（EnvOpt 姊妹篇）：以「同维度跨源组分歧采样 + 随机锚点」将有效人类标注产率提升 37.3%，再通过「实现检验/效果检验双分离 + W/R/B 三态回滚保诊断 + 密封 Val 验证」深度优先演化可执行评估程序，跨 19 领域达到 69.6% 一致率（超 Seed +8.0 pp、超 GEPA +5.5 pp）且显著提升下游 Critique 与 RL 训练。 |
| [gBench](./gbench.md) | [代码](https://github.com/google-deepmind/gbench) | `judge, builder, meta` | 5/4/4 | `verified-primary` | Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。 |
| [metabench](./metabench.md) | [论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench) | `judge, builder, meta` | 5/5/5 | `verified-primary` | ICLR 2025 心理测量学驱动的稀疏基准蒸馏框架：基于 >5,000 个 LLM 的 1.52 亿条作答记录，通过 1D-IRT 拟合、分位 Fisher 信息筛选与跨基准联合 GAM 重构，将 6 大基准（28,632 题）压缩至 <3%（858 题），以 0.582% RMSE（Spearman r=0.998）还原总榜，并发现单潜因子可解释 79.3% 方差。 |
| [Soft-SVeRL (Cohere Labs)](./soft-sverl.md) | [论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [帖子](https://x.com/Cohere_Labs/status/2125269188172464243) | `judge, builder, meta` | 5/3/4 | `verified-primary` | Cohere Labs 提出基于原子 Checklist 软奖励的 Soft-RLVR 与自验证 Soft-SVeRL 框架：从理论上刻画原子拆解「1/K 方差缩减 vs 部分给分偏差 Δ*」的精确 MSE 权衡，实证揭示共享参数自裁判必然触发 Always-Yes Collapse（IFEval 暴跌 19 分），并以金标锚定+保守 Replay+失败子集 Partition Yes-Rate 惩罚稳定训练。 |
| [大bench时代生存指南 (JamesZhu1102)](./terminal-bench-trajectory-guide.md) | [帖子](https://x.com/JamesZhu1102/status/2126350662892138733) | `judge, builder` | 4/5/3 | `partial-access` | James Zhu 提出自下而上（Bottom-up）的终端 Agent 造题实战手册：直接从日常 Claude Code/Codex 本机翻车返工日志中按「找→切→造→跑」四步提炼 Terminal-Bench 级容器化考题，并强调必须通过破坏性反测与盲解正测双重考验判分器（注：X 原帖受登录限制，核心要点经多源二手报道交叉核验）。 |

## 20-AutoResearch-相关工作

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [AutoAutoResearch (rekursiv.ai)](./autoautoresearch.md) | [代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/) | `judge, builder, meta` | 4/4/5 | `verified-primary` | rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。 |
| [Recursive AutoResearch](./recursive-automated-ai-research.md) | [代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research) | `judge, builder, meta` | 5/3/5 | `verified-primary` | Recursive 自动化 AI 研究系统在 NanoChat（0.9109 BPB）、NanoGPT Speedrun（77.34–77.5 s 刷新 83 次人工纪录）与 SOL-ExecBench（0.754 均值缩小 18% 硬件极限差距）三基准均创当时 SoTA，核心实证揭示搜索越强、评测器与反 Reward-Hacking 检测器越必须同步协同演化。 |
| [Scientific Taste (RLCF)](./scientific-taste.md) | [论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste) | `judge, builder, meta` | 5/3/5 | `verified-primary` | 提出基于社区反馈的强化学习范式 RLCF，用 72 万对同领域同期论文引用偏序训练 Scientific Judge（30B 达 82.7% 超越 GPT-5.4 Thinking 并跨时间/跨学科/跨指标泛化），再以锦标赛对比式 GRPO 训练 Scientific Thinker 提升开放式研究立意。 |

## 21-数据合成相关工作

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [数据 Taste (DatumWell)](./data-taste-datumwell.md) | [博客](https://datumwell.io/zh/blog) · [帖子](https://x.com/allen_datumwell/status/2123813175644782633) | `judge, builder, meta` | 3/3/3 | `partial-access` | DatumWell 创始人 Allen 于 2026-11-20 在 X 发布的关于“什么是好的数据 Taste”的 X Article 分享（原文受登录墙限制暂不可直接抓取，本卡片严格区分已核验元信息/平台实践背景与未获取正文）。 |
| [EnvOpt](./envopt.md) | [论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [帖子](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40) | `judge, builder, meta` | 5/5/5 | `verified-primary` | 微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。 |
| [Recipe + Runtime 环境合成](./recipe-runtime-env-synthesis.md) | [博客](https://xhslink.cn/o/1NiK7fJbNnM) · [帖子](https://xhslink.cn/o/1NiK7fJbNnM) | `builder, meta` | 2/4/3 | `partial-access` | 记录“Agent 环境合成收敛为声明式 Recipe + 隔离执行 Runtime”架构范式的小红书社区讨论（原短链返回 HTTP 404 且未获公开全文索引，本卡片明确区分原始标题事实与行业通用架构对照，不杜撰原帖引文）。 |

## 22-多模态与影视媒体-Benchmark

| 笔记入口 | 原始链接 | KB 定向 | 相关性 (J/B/R) | 证据等级 | 一句话摘要 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [MediaStormBench-CameraLog](./mediastormbench-cameralog.md) | [论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [帖子](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw) | `judge, builder` | 5/5/3 | `verified-primary` | 影视飓风真实后期实战基准首期子集（330 段 20 机型真实无元数据 Log 片段 + 单一公式库派生的 4 组对照实验与缺选项探针），揭示 11 个主流多模态模型仅靠画面准确率 ≤0.20 且在缺正确答案探针中几乎永不拒答，暴露语义先验捷径与像素定量测量鸿沟。 |
