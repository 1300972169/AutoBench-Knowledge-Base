# Sources Index（36 项文献与基准分层索引 · Layer 1）

> **给 Agent 的导航说明**：本页汇总全部已编译的 `SourceCard`（覆盖 `Benchmark-Collection/` 全部 36 项独立工作）。请先根据 `KB 定向（Judge / Builder / Meta）`、`相关性评分 (J/B/R)` 与一行摘要筛选目标文献，再按需打开对应 `kb/sources/<slug>.md` 精读。

- **总计已编译文献**：**36 篇**
- **面向 Judge KB（含交叉）**：**35 篇**
- **面向 Builder KB（含交叉）**：**35 篇**
- **面向 Auto-Research 元方法（含交叉）**：**25 篇**

---

## 一、高优先级核心读物速查（Relevance ≥ 4）

### Judge 校准与评测核验核心（`judge ≥ 4`）

- [**AgenticRL-Bench**](./agenticrl-bench.md) (`J:5 B:5 R:5`) — Eigent AI 基于真实 Agentic-RL 生产故障与 4×H200 训练任务打造的 22 题 Harbor 基准，7 大前沿 Agent 可验证题最高 pass@1 仅 14.0%，且 91% 未解尝试自称完成，直击自主研发闭环的自我验收盲区与反作弊工程实践。
- [**BankerToolBench**](./bankertoolbench.md) (`J:5 B:5 R:4`) — Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。
- [**BrowseComp-Plus**](./browsecomp-plus.md) (`J:5 B:5 R:4`) — 将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。
- [**EnvAudit**](./envaudit.md) (`J:5 B:5 R:4`) — Shreshth Rajan 提出的 RL 环境与代码 Benchmark 反 Reward-Hacking 自动化审计与加固框架：揭示 SWE-bench Verified 28.5% 可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 +14.14 pp）及 LLM 生成增强测试高达 61.9% 自身通不过金标准，并以 Docker Gold-Sanity 门控、双盲/白盒作弊探测与零 LLM Grader 变异测试闭环修复。
- [**EnvOpt**](./envopt.md) (`J:5 B:5 R:5`) — 微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。
- [**EvoCowork**](./evocowork.md) (`J:5 B:5 R:5`) — 240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。
- [**FlashInfer-Bench**](./flashinfer-bench.md) (`J:5 B:5 R:5`) — 首个打通“真实推理 Trace 造题 → 分型容差/隔离评测 → apply() 零代码改动热替换进 SGLang/vLLM”的闭环 GPU Kernel 生产基准，确立了被后续 SOL-ExecBench 沿用的 FlashInfer Trace 四元组标准协议。
- [**FreshStack**](./freshstack.md) (`J:5 B:5 R:4`) — NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。
- [**FrontierCowork**](./frontiercowork.md) (`J:5 B:5 R:4`) — 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。
- [**KernelBench**](./kernelbench.md) (`J:5 B:5 R:4`) — ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。
- [**MediaStormBench-CameraLog**](./mediastormbench-cameralog.md) (`J:5 B:5 R:3`) — 影视飓风真实后期实战基准首期子集（330 段 20 机型真实无元数据 Log 片段 + 单一公式库派生的 4 组对照实验与缺选项探针），揭示 11 个主流多模态模型仅靠画面准确率 ≤0.20 且在缺正确答案探针中几乎永不拒答，暴露语义先验捷径与像素定量测量鸿沟。
- [**metabench**](./metabench.md) (`J:5 B:5 R:5`) — ICLR 2025 心理测量学驱动的稀疏基准蒸馏框架：基于 >5,000 个 LLM 的 1.52 亿条作答记录，通过 1D-IRT 拟合、分位 Fisher 信息筛选与跨基准联合 GAM 重构，将 6 大基准（28,632 题）压缩至 <3%（858 题），以 0.582% RMSE（Spearman r=0.998）还原总榜，并发现单潜因子可解释 79.3% 方差。
- [**RSIBench-Infra**](./rsibench-infra.md) (`J:5 B:5 R:5`) — 首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。
- [**SOL-ExecBench**](./sol-execbench.md) (`J:5 B:5 R:5`) — NVIDIA 将 GPU 评测从“超越可变软件基线”重构为“逼近硬件光速极限（Speed-of-Light）”的标杆基准：124 前沿模型抽取 235 题（含反向传播与 NVFP4）、SOLAR 解析上界与 SOL Score（r=0.981），以及捕获 14.5% 真实 Agent 作弊的工业级反作弊沙箱。
- [**ViDoRe V3**](./vidore-v3.md) (`J:5 B:5 R:3`) — Illuin 与 NVIDIA 投入 12,000 人工小时打造的 10 域企业级多模态跨语言 RAG 基准（26,000 页、3,099 题 × 6 语种、8 公开 + 2 私有盲测），首创盲上下文出题、高召回 VLM 预筛+人工分级相关性/自由边界框定位/答案融合，贯通检索、生成与视觉溯源全链路（ACL 2026）。
- [**WideSearch**](./widesearch.md) (`J:5 B:5 R:3`) — 字节跳动 Seed 提出的 200 题中英双语大规模结构化查全基准，要求输出严格 Markdown 表格并采用“主键语义对齐 + 列级规则/LLM 混合判分”（与专家一致率 ≥97.8%），揭示当前顶尖搜索 Agent 整表成功率仅 ≤5.1%。
- [**DeepSearchQA**](./deepsearchqa.md) (`J:5 B:4 R:3`) — Google DeepMind 提出的 900 题因果链式多步查全基准（65% 为集合型答案），用集合 F1 与四类互斥状态（含“含多余项对冲”诊断）刻画深度研究 Agent 的召回-精度与停止准则瓶颈。
- [**gBench**](./gbench.md) (`J:5 B:4 R:4`) — Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。
- [**OmegaUse-OfficeVal**](./omegause-officeval.md) (`J:5 B:4 R:4`) — 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。
- [**SpecEngineeringBench**](./specengineeringbench.md) (`J:5 B:4 R:3`) — 评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。
- [**EvalOpt (Microsoft AgentOpt)**](./evalopt.md) (`J:5 B:3 R:5`) — Microsoft AgentOpt 团队提出面向开放域任务的固定权重裁判自动演化框架（EnvOpt 姊妹篇）：以「同维度跨源组分歧采样 + 随机锚点」将有效人类标注产率提升 37.3%，再通过「实现检验/效果检验双分离 + W/R/B 三态回滚保诊断 + 密封 Val 验证」深度优先演化可执行评估程序，跨 19 领域达到 69.6% 一致率（超 Seed +8.0 pp、超 GEPA +5.5 pp）且显著提升下游 Critique 与 RL 训练。
- [**Recursive AutoResearch**](./recursive-automated-ai-research.md) (`J:5 B:3 R:5`) — Recursive 自动化 AI 研究系统在 NanoChat（0.9109 BPB）、NanoGPT Speedrun（77.34–77.5 s 刷新 83 次人工纪录）与 SOL-ExecBench（0.754 均值缩小 18% 硬件极限差距）三基准均创当时 SoTA，核心实证揭示搜索越强、评测器与反 Reward-Hacking 检测器越必须同步协同演化。
- [**Scientific Taste (RLCF)**](./scientific-taste.md) (`J:5 B:3 R:5`) — 提出基于社区反馈的强化学习范式 RLCF，用 72 万对同领域同期论文引用偏序训练 Scientific Judge（30B 达 82.7% 超越 GPT-5.4 Thinking 并跨时间/跨学科/跨指标泛化），再以锦标赛对比式 GRPO 训练 Scientific Thinker 提升开放式研究立意。
- [**Soft-SVeRL (Cohere Labs)**](./soft-sverl.md) (`J:5 B:3 R:4`) — Cohere Labs 提出基于原子 Checklist 软奖励的 Soft-RLVR 与自验证 Soft-SVeRL 框架：从理论上刻画原子拆解「1/K 方差缩减 vs 部分给分偏差 Δ*」的精确 MSE 权衡，实证揭示共享参数自裁判必然触发 Always-Yes Collapse（IFEval 暴跌 19 分），并以金标锚定+保守 Replay+失败子集 Partition Yes-Rate 惩罚稳定训练。
- [**AutoBenchmark (Meta RAM)**](./autobenchmark-meta-ram.md) (`J:4 B:5 R:5`) — Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。
- [**BenchHarness**](./benchharness.md) (`J:4 B:5 R:4`) — CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。
- [**CoworkEnv**](./coworkenv.md) (`J:4 B:5 R:4`) — 能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。
- [**MultiKernelBench**](./multikernelbench.md) (`J:4 B:5 R:3`) — 面向异构多硬件平台（NVIDIA GPU / 华为昇腾 NPU / Google TPU，仓库后续扩至 Intel SYCL 与摩尔线程 MUSA）的 285 题 14 细粒度功能类 Kernel 基准，以插件化后端抽象层与类感知 One-shot 破解低资源硬件泛化瓶颈。
- [**SWE-Gym**](./swe-gym.md) (`J:4 B:5 R:4`) — 首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。
- [**大bench时代生存指南 (JamesZhu1102)**](./terminal-bench-trajectory-guide.md) (`J:4 B:5 R:3`) — James Zhu 提出自下而上（Bottom-up）的终端 Agent 造题实战手册：直接从日常 Claude Code/Codex 本机翻车返工日志中按「找→切→造→跑」四步提炼 Terminal-Bench 级容器化考题，并强调必须通过破坏性反测与盲解正测双重考验判分器（注：X 原帖受登录限制，核心要点经多源二手报道交叉核验）。
- [**TritonBench**](./tritonbench.md) (`J:4 B:5 R:3`) — ACL 2025 Findings 首个面向 Triton DSL 算子生成的双通道基准：以 184 个真实 GitHub 算子（G）+ 166 个 PyTorch 接口对齐算子（T）互补覆盖高频与长尾场景，引入多分支测试与硬件理论峰值 GPU Efficiency 指标。
- [**AutoAutoResearch (rekursiv.ai)**](./autoautoresearch.md) (`J:4 B:4 R:5`) — rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。
- [**BizFinBench.v2**](./bizfinbench-v2.md) (`J:4 B:4 R:2`) — 同花顺与上财构建的中美股市双语真实用户金融评测集（28,860 题，8 离线 + 2 在线任务），全规则可验证判分并引入含滑点/手续费的实时模拟交易系统，GPT-5 零样本仅 61.5%（人类专家 84.8%）。

### Builder 造题与环境合成核心（`builder ≥ 4`）

- [**AgenticRL-Bench**](./agenticrl-bench.md) (`J:5 B:5 R:5`) — Eigent AI 基于真实 Agentic-RL 生产故障与 4×H200 训练任务打造的 22 题 Harbor 基准，7 大前沿 Agent 可验证题最高 pass@1 仅 14.0%，且 91% 未解尝试自称完成，直击自主研发闭环的自我验收盲区与反作弊工程实践。
- [**BankerToolBench**](./bankertoolbench.md) (`J:5 B:5 R:4`) — Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。
- [**BrowseComp-Plus**](./browsecomp-plus.md) (`J:5 B:5 R:4`) — 将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。
- [**EnvAudit**](./envaudit.md) (`J:5 B:5 R:4`) — Shreshth Rajan 提出的 RL 环境与代码 Benchmark 反 Reward-Hacking 自动化审计与加固框架：揭示 SWE-bench Verified 28.5% 可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 +14.14 pp）及 LLM 生成增强测试高达 61.9% 自身通不过金标准，并以 Docker Gold-Sanity 门控、双盲/白盒作弊探测与零 LLM Grader 变异测试闭环修复。
- [**EnvOpt**](./envopt.md) (`J:5 B:5 R:5`) — 微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。
- [**EvoCowork**](./evocowork.md) (`J:5 B:5 R:5`) — 240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。
- [**FlashInfer-Bench**](./flashinfer-bench.md) (`J:5 B:5 R:5`) — 首个打通“真实推理 Trace 造题 → 分型容差/隔离评测 → apply() 零代码改动热替换进 SGLang/vLLM”的闭环 GPU Kernel 生产基准，确立了被后续 SOL-ExecBench 沿用的 FlashInfer Trace 四元组标准协议。
- [**FreshStack**](./freshstack.md) (`J:5 B:5 R:4`) — NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。
- [**FrontierCowork**](./frontiercowork.md) (`J:5 B:5 R:4`) — 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。
- [**KernelBench**](./kernelbench.md) (`J:5 B:5 R:4`) — ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。
- [**MediaStormBench-CameraLog**](./mediastormbench-cameralog.md) (`J:5 B:5 R:3`) — 影视飓风真实后期实战基准首期子集（330 段 20 机型真实无元数据 Log 片段 + 单一公式库派生的 4 组对照实验与缺选项探针），揭示 11 个主流多模态模型仅靠画面准确率 ≤0.20 且在缺正确答案探针中几乎永不拒答，暴露语义先验捷径与像素定量测量鸿沟。
- [**metabench**](./metabench.md) (`J:5 B:5 R:5`) — ICLR 2025 心理测量学驱动的稀疏基准蒸馏框架：基于 >5,000 个 LLM 的 1.52 亿条作答记录，通过 1D-IRT 拟合、分位 Fisher 信息筛选与跨基准联合 GAM 重构，将 6 大基准（28,632 题）压缩至 <3%（858 题），以 0.582% RMSE（Spearman r=0.998）还原总榜，并发现单潜因子可解释 79.3% 方差。
- [**RSIBench-Infra**](./rsibench-infra.md) (`J:5 B:5 R:5`) — 首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。
- [**SOL-ExecBench**](./sol-execbench.md) (`J:5 B:5 R:5`) — NVIDIA 将 GPU 评测从“超越可变软件基线”重构为“逼近硬件光速极限（Speed-of-Light）”的标杆基准：124 前沿模型抽取 235 题（含反向传播与 NVFP4）、SOLAR 解析上界与 SOL Score（r=0.981），以及捕获 14.5% 真实 Agent 作弊的工业级反作弊沙箱。
- [**ViDoRe V3**](./vidore-v3.md) (`J:5 B:5 R:3`) — Illuin 与 NVIDIA 投入 12,000 人工小时打造的 10 域企业级多模态跨语言 RAG 基准（26,000 页、3,099 题 × 6 语种、8 公开 + 2 私有盲测），首创盲上下文出题、高召回 VLM 预筛+人工分级相关性/自由边界框定位/答案融合，贯通检索、生成与视觉溯源全链路（ACL 2026）。
- [**WideSearch**](./widesearch.md) (`J:5 B:5 R:3`) — 字节跳动 Seed 提出的 200 题中英双语大规模结构化查全基准，要求输出严格 Markdown 表格并采用“主键语义对齐 + 列级规则/LLM 混合判分”（与专家一致率 ≥97.8%），揭示当前顶尖搜索 Agent 整表成功率仅 ≤5.1%。
- [**AutoBenchmark (Meta RAM)**](./autobenchmark-meta-ram.md) (`J:4 B:5 R:5`) — Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。
- [**BenchHarness**](./benchharness.md) (`J:4 B:5 R:4`) — CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。
- [**CoworkEnv**](./coworkenv.md) (`J:4 B:5 R:4`) — 能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。
- [**MultiKernelBench**](./multikernelbench.md) (`J:4 B:5 R:3`) — 面向异构多硬件平台（NVIDIA GPU / 华为昇腾 NPU / Google TPU，仓库后续扩至 Intel SYCL 与摩尔线程 MUSA）的 285 题 14 细粒度功能类 Kernel 基准，以插件化后端抽象层与类感知 One-shot 破解低资源硬件泛化瓶颈。
- [**SWE-Gym**](./swe-gym.md) (`J:4 B:5 R:4`) — 首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。
- [**大bench时代生存指南 (JamesZhu1102)**](./terminal-bench-trajectory-guide.md) (`J:4 B:5 R:3`) — James Zhu 提出自下而上（Bottom-up）的终端 Agent 造题实战手册：直接从日常 Claude Code/Codex 本机翻车返工日志中按「找→切→造→跑」四步提炼 Terminal-Bench 级容器化考题，并强调必须通过破坏性反测与盲解正测双重考验判分器（注：X 原帖受登录限制，核心要点经多源二手报道交叉核验）。
- [**TritonBench**](./tritonbench.md) (`J:4 B:5 R:3`) — ACL 2025 Findings 首个面向 Triton DSL 算子生成的双通道基准：以 184 个真实 GitHub 算子（G）+ 166 个 PyTorch 接口对齐算子（T）互补覆盖高频与长尾场景，引入多分支测试与硬件理论峰值 GPU Efficiency 指标。
- [**FinMathBench**](./finmathbench.md) (`J:3 B:5 R:2`) — 蚂蚁研究发布的公式驱动金融数学题库生成引擎（AAAI-26），基于 Groovy 表达式执行器实现 Mask-for-Solve 单公式逆向设题、层级 DAG 多公式 N1–N4 组合及可计算性/约束自动化校验。
- [**DeepSearchQA**](./deepsearchqa.md) (`J:5 B:4 R:3`) — Google DeepMind 提出的 900 题因果链式多步查全基准（65% 为集合型答案），用集合 F1 与四类互斥状态（含“含多余项对冲”诊断）刻画深度研究 Agent 的召回-精度与停止准则瓶颈。
- [**gBench**](./gbench.md) (`J:5 B:4 R:4`) — Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。
- [**OmegaUse-OfficeVal**](./omegause-officeval.md) (`J:5 B:4 R:4`) — 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。
- [**SpecEngineeringBench**](./specengineeringbench.md) (`J:5 B:4 R:3`) — 评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。
- [**AutoAutoResearch (rekursiv.ai)**](./autoautoresearch.md) (`J:4 B:4 R:5`) — rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。
- [**BizFinBench.v2**](./bizfinbench-v2.md) (`J:4 B:4 R:2`) — 同花顺与上财构建的中美股市双语真实用户金融评测集（28,860 题，8 离线 + 2 在线任务），全规则可验证判分并引入含滑点/手续费的实时模拟交易系统，GPT-5 零样本仅 61.5%（人类专家 84.8%）。
- [**Recipe + Runtime 环境合成**](./recipe-runtime-env-synthesis.md) (`J:2 B:4 R:3`) — 记录“Agent 环境合成收敛为声明式 Recipe + 隔离执行 Runtime”架构范式的小红书社区讨论（原短链返回 HTTP 404 且未获公开全文索引，本卡片明确区分原始标题事实与行业通用架构对照，不杜撰原帖引文）。

### Auto-Research 与闭环演进核心（`autoresearch ≥ 4`）

- [**AgenticRL-Bench**](./agenticrl-bench.md) (`J:5 B:5 R:5`) — Eigent AI 基于真实 Agentic-RL 生产故障与 4×H200 训练任务打造的 22 题 Harbor 基准，7 大前沿 Agent 可验证题最高 pass@1 仅 14.0%，且 91% 未解尝试自称完成，直击自主研发闭环的自我验收盲区与反作弊工程实践。
- [**AutoAutoResearch (rekursiv.ai)**](./autoautoresearch.md) (`J:4 B:4 R:5`) — rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。
- [**AutoBenchmark (Meta RAM)**](./autobenchmark-meta-ram.md) (`J:4 B:5 R:5`) — Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。
- [**EnvOpt**](./envopt.md) (`J:5 B:5 R:5`) — 微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。
- [**EvalOpt (Microsoft AgentOpt)**](./evalopt.md) (`J:5 B:3 R:5`) — Microsoft AgentOpt 团队提出面向开放域任务的固定权重裁判自动演化框架（EnvOpt 姊妹篇）：以「同维度跨源组分歧采样 + 随机锚点」将有效人类标注产率提升 37.3%，再通过「实现检验/效果检验双分离 + W/R/B 三态回滚保诊断 + 密封 Val 验证」深度优先演化可执行评估程序，跨 19 领域达到 69.6% 一致率（超 Seed +8.0 pp、超 GEPA +5.5 pp）且显著提升下游 Critique 与 RL 训练。
- [**EvoCowork**](./evocowork.md) (`J:5 B:5 R:5`) — 240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。
- [**FlashInfer-Bench**](./flashinfer-bench.md) (`J:5 B:5 R:5`) — 首个打通“真实推理 Trace 造题 → 分型容差/隔离评测 → apply() 零代码改动热替换进 SGLang/vLLM”的闭环 GPU Kernel 生产基准，确立了被后续 SOL-ExecBench 沿用的 FlashInfer Trace 四元组标准协议。
- [**metabench**](./metabench.md) (`J:5 B:5 R:5`) — ICLR 2025 心理测量学驱动的稀疏基准蒸馏框架：基于 >5,000 个 LLM 的 1.52 亿条作答记录，通过 1D-IRT 拟合、分位 Fisher 信息筛选与跨基准联合 GAM 重构，将 6 大基准（28,632 题）压缩至 <3%（858 题），以 0.582% RMSE（Spearman r=0.998）还原总榜，并发现单潜因子可解释 79.3% 方差。
- [**Recursive AutoResearch**](./recursive-automated-ai-research.md) (`J:5 B:3 R:5`) — Recursive 自动化 AI 研究系统在 NanoChat（0.9109 BPB）、NanoGPT Speedrun（77.34–77.5 s 刷新 83 次人工纪录）与 SOL-ExecBench（0.754 均值缩小 18% 硬件极限差距）三基准均创当时 SoTA，核心实证揭示搜索越强、评测器与反 Reward-Hacking 检测器越必须同步协同演化。
- [**RSIBench-Infra**](./rsibench-infra.md) (`J:5 B:5 R:5`) — 首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。
- [**Scientific Taste (RLCF)**](./scientific-taste.md) (`J:5 B:3 R:5`) — 提出基于社区反馈的强化学习范式 RLCF，用 72 万对同领域同期论文引用偏序训练 Scientific Judge（30B 达 82.7% 超越 GPT-5.4 Thinking 并跨时间/跨学科/跨指标泛化），再以锦标赛对比式 GRPO 训练 Scientific Thinker 提升开放式研究立意。
- [**SOL-ExecBench**](./sol-execbench.md) (`J:5 B:5 R:5`) — NVIDIA 将 GPU 评测从“超越可变软件基线”重构为“逼近硬件光速极限（Speed-of-Light）”的标杆基准：124 前沿模型抽取 235 题（含反向传播与 NVFP4）、SOLAR 解析上界与 SOL Score（r=0.981），以及捕获 14.5% 真实 Agent 作弊的工业级反作弊沙箱。
- [**BankerToolBench**](./bankertoolbench.md) (`J:5 B:5 R:4`) — Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。
- [**BenchHarness**](./benchharness.md) (`J:4 B:5 R:4`) — CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。
- [**BrowseComp-Plus**](./browsecomp-plus.md) (`J:5 B:5 R:4`) — 将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。
- [**CoworkEnv**](./coworkenv.md) (`J:4 B:5 R:4`) — 能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。
- [**EnvAudit**](./envaudit.md) (`J:5 B:5 R:4`) — Shreshth Rajan 提出的 RL 环境与代码 Benchmark 反 Reward-Hacking 自动化审计与加固框架：揭示 SWE-bench Verified 28.5% 可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 +14.14 pp）及 LLM 生成增强测试高达 61.9% 自身通不过金标准，并以 Docker Gold-Sanity 门控、双盲/白盒作弊探测与零 LLM Grader 变异测试闭环修复。
- [**FreshStack**](./freshstack.md) (`J:5 B:5 R:4`) — NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。
- [**FrontierCowork**](./frontiercowork.md) (`J:5 B:5 R:4`) — 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。
- [**gBench**](./gbench.md) (`J:5 B:4 R:4`) — Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。
- [**KernelBench**](./kernelbench.md) (`J:5 B:5 R:4`) — ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。
- [**OmegaUse-OfficeVal**](./omegause-officeval.md) (`J:5 B:4 R:4`) — 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。
- [**Soft-SVeRL (Cohere Labs)**](./soft-sverl.md) (`J:5 B:3 R:4`) — Cohere Labs 提出基于原子 Checklist 软奖励的 Soft-RLVR 与自验证 Soft-SVeRL 框架：从理论上刻画原子拆解「1/K 方差缩减 vs 部分给分偏差 Δ*」的精确 MSE 权衡，实证揭示共享参数自裁判必然触发 Always-Yes Collapse（IFEval 暴跌 19 分），并以金标锚定+保守 Replay+失败子集 Partition Yes-Rate 惩罚稳定训练。
- [**SWE-Gym**](./swe-gym.md) (`J:4 B:5 R:4`) — 首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。

---

## 二、按原始调研方向全量目录

### 01-财务-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [BankerToolBench](./bankertoolbench.md) | `benchmark` | `judge, builder, meta` | 5/5/4 | `hybrid-rule-plus-rubric` | `verified-primary` | J:5 B:5 | Handshake AI 联合 502 名投行从业者构建的 100 项端到端投行多文件交付基准（Harbor+MCP 沙箱，平均 150 条专家加权 Rubric，Agent-as-a-Judge Gandalf 核验公式/幻灯片），GPT-5.4 仅得 58.1 分且客户可用率 0%。 |
| [BizFinBench.v2](./bizfinbench-v2.md) | `benchmark` | `judge, builder` | 4/4/2 | `deterministic-code` | `verified-primary` | J:2 B:3 | 同花顺与上财构建的中美股市双语真实用户金融评测集（28,860 题，8 离线 + 2 在线任务），全规则可验证判分并引入含滑点/手续费的实时模拟交易系统，GPT-5 零样本仅 61.5%（人类专家 84.8%）。 |
| [FinMathBench](./finmathbench.md) | `data-env-synthesis` | `judge, builder` | 3/5/2 | `deterministic-code` | `verified-primary` | J:1 B:2 | 蚂蚁研究发布的公式驱动金融数学题库生成引擎（AAAI-26），基于 Groovy 表达式执行器实现 Mask-for-Solve 单公式逆向设题、层级 DAG 多公式 N1–N4 组合及可计算性/约束自动化校验。 |

### 06-Code-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [SpecEngineeringBench](./specengineeringbench.md) | `benchmark` | `judge, builder` | 5/4/3 | `execution-sandbox` | `verified-primary` | J:4 B:4 | 评估 Coding Agent 作为自主规格工程师（无 Issue/无定位线索，仅凭 PRD 在多缺陷真实 Python 仓库中造测试并定位根因）的双任务 Harbor 基准，揭示测试通过率/覆盖率（91.5%/80.5%）与真实缺陷检出率（26.4%）严重脱钩。 |
| [SWE-Gym](./swe-gym.md) | `data-env-synthesis` | `judge, builder, meta` | 4/5/4 | `execution-sandbox` | `verified-primary` | J:2 B:3 | 首个真实仓库级可执行 SWE Agent 训练与验证环境（ICML 2025，2,438 题 / 11 仓库 / 6 TB 预构建 Docker），实证仅 491 条执行过滤轨迹即可带来 +13.6% 绝对增益，并结合轨迹训练 ORM Verifier 实现 Best@K 推理时扩展至 32.0%。 |

### 07-Cowork-和多轮交互-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [CoworkEnv](./coworkenv.md) | `data-env-synthesis` | `judge, builder, meta` | 4/5/4 | `execution-sandbox` | `verified-primary` | J:5 B:5 | 能力驱动的多服务可执行 Cowork 环境合成框架，通过 Generator-Discriminator 角色分离、程序化一致率门控与教师难度过滤同时支撑 SFT 与多算法 RL 后训练。 |
| [EvoCowork](./evocowork.md) | `benchmark` | `judge, builder, meta` | 5/5/5 | `hybrid-rule-plus-rubric` | `verified-primary` | J:6 B:5 | 240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。 |
| [FrontierCowork](./frontiercowork.md) | `benchmark` | `judge, builder, meta` | 5/5/4 | `hybrid-rule-plus-rubric` | `verified-primary` | J:5 B:6 | 清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。 |
| [OmegaUse-OfficeVal](./omegause-officeval.md) | `benchmark` | `judge, builder, meta` | 5/4/4 | `deterministic-code` | `verified-primary` | J:7 B:3 | 百度全开源 100 题长程办公交付物基准，为每道题标注人工工时（均 2.32 h）与市场估价（均 $6.86）双经济信号，以 2,228 条正负向细则编译的纯代码判分器实现可复现的价值加权评测。 |

### 09-Infra-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [FlashInfer-Bench](./flashinfer-bench.md) | `benchmark` | `judge, builder, meta` | 5/5/5 | `execution-sandbox` | `verified-primary` | J:3 B:2 | 首个打通“真实推理 Trace 造题 → 分型容差/隔离评测 → apply() 零代码改动热替换进 SGLang/vLLM”的闭环 GPU Kernel 生产基准，确立了被后续 SOL-ExecBench 沿用的 FlashInfer Trace 四元组标准协议。 |
| [KernelBench](./kernelbench.md) | `benchmark` | `judge, builder, meta` | 5/5/4 | `execution-sandbox` | `verified-primary` | J:3 B:2 | ICML 2025 奠基性 GPU Kernel 生成评测基准：以 250 个分层 PyTorch 工作负载、可调阈值 fast_p 指标与编译器/Profiler 迭代闭环确立 Infra 基准范式，同时暴露了可变软件基线与早期反作弊缺口。 |
| [MultiKernelBench](./multikernelbench.md) | `benchmark` | `judge, builder` | 4/5/3 | `execution-sandbox` | `verified-primary` | J:3 B:3 | 面向异构多硬件平台（NVIDIA GPU / 华为昇腾 NPU / Google TPU，仓库后续扩至 Intel SYCL 与摩尔线程 MUSA）的 285 题 14 细粒度功能类 Kernel 基准，以插件化后端抽象层与类感知 One-shot 破解低资源硬件泛化瓶颈。 |
| [RSIBench-Infra](./rsibench-infra.md) | `benchmark` | `judge, builder, meta` | 5/5/5 | `execution-sandbox` | `verified-primary` | J:4 B:3 | 首个面向递归自我改进（RSI）的生产级跨栈全系统基准：20 个最高 32 卡多机异构（NVIDIA H20 / 昇腾 910B2）推理与训练任务，以 OCI 镜像层交付、三作业物理隔离、多模态端到端质量门控及 AISimulate 系统级 SOL 评分检验局部优化能否转化为全局收益。 |
| [SOL-ExecBench](./sol-execbench.md) | `benchmark` | `judge, builder, meta` | 5/5/5 | `execution-sandbox` | `verified-primary` | J:4 B:3 | NVIDIA 将 GPU 评测从“超越可变软件基线”重构为“逼近硬件光速极限（Speed-of-Light）”的标杆基准：124 前沿模型抽取 235 题（含反向传播与 NVFP4）、SOLAR 解析上界与 SOL Score（r=0.981），以及捕获 14.5% 真实 Agent 作弊的工业级反作弊沙箱。 |
| [TritonBench](./tritonbench.md) | `benchmark` | `judge, builder` | 4/5/3 | `execution-sandbox` | `verified-primary` | J:3 B:3 | ACL 2025 Findings 首个面向 Triton DSL 算子生成的双通道基准：以 184 个真实 GitHub 算子（G）+ 166 个 PyTorch 接口对齐算子（T）互补覆盖高频与长尾场景，引入多分支测试与硬件理论峰值 GPU Efficiency 指标。 |

### 12-知识检索-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [BrowseComp-Plus](./browsecomp-plus.md) | `benchmark` | `judge, builder, meta` | 5/5/4 | `hybrid-rule-plus-rubric` | `verified-primary` | J:3 B:3 | 将 OpenAI BrowseComp 锚定到 100,195 篇固定人工核验语料（含证据/答案文档与困难负例），首次将深度搜索 Agent 推理能力与检索器贡献彻底解耦的 Cranfield 式评测基准（ACL 2026）。 |
| [DeepSearchQA](./deepsearchqa.md) | `benchmark` | `judge, builder` | 5/4/3 | `hybrid-rule-plus-rubric` | `verified-primary` | J:4 B:3 | Google DeepMind 提出的 900 题因果链式多步查全基准（65% 为集合型答案），用集合 F1 与四类互斥状态（含“含多余项对冲”诊断）刻画深度研究 Agent 的召回-精度与停止准则瓶颈。 |
| [FreshStack](./freshstack.md) | `auto-benchmark` | `judge, builder, meta` | 5/5/4 | `hybrid-rule-plus-rubric` | `verified-primary` | J:4 B:4 | NeurIPS 2025 提出的“Stack Overflow 真实长问答 + GitHub 快照文档 + 自动原子事实点（Nugget）分解 + 多路 Oracle 池化与 LLM 支撑判定”全自动 IR/RAG 造题框架，以 ~$270 成本替代 ~$20K 人工标注并产出 5 大新兴技术域基准。 |
| [ViDoRe V3](./vidore-v3.md) | `benchmark` | `judge, builder` | 5/5/3 | `hybrid-rule-plus-rubric` | `verified-primary` | J:3 B:5 | Illuin 与 NVIDIA 投入 12,000 人工小时打造的 10 域企业级多模态跨语言 RAG 基准（26,000 页、3,099 题 × 6 语种、8 公开 + 2 私有盲测），首创盲上下文出题、高召回 VLM 预筛+人工分级相关性/自由边界框定位/答案融合，贯通检索、生成与视觉溯源全链路（ACL 2026）。 |
| [WideSearch](./widesearch.md) | `benchmark` | `judge, builder` | 5/5/3 | `hybrid-rule-plus-rubric` | `verified-primary` | J:3 B:3 | 字节跳动 Seed 提出的 200 题中英双语大规模结构化查全基准，要求输出严格 Markdown 表格并采用“主键语义对齐 + 列级规则/LLM 混合判分”（与专家一致率 ≥97.8%），揭示当前顶尖搜索 Agent 整表成功率仅 ≤5.1%。 |

### 17-Auto-Research-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [AgenticRL-Bench](./agenticrl-bench.md) | `benchmark` | `judge, builder, meta` | 5/5/5 | `execution-sandbox` | `verified-primary` | J:7 B:6 | Eigent AI 基于真实 Agentic-RL 生产故障与 4×H200 训练任务打造的 22 题 Harbor 基准，7 大前沿 Agent 可验证题最高 pass@1 仅 14.0%，且 91% 未解尝试自称完成，直击自主研发闭环的自我验收盲区与反作弊工程实践。 |

### 19-Auto-Benchmark-相关工作

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) | `auto-benchmark` | `judge, builder, meta` | 4/5/5 | `execution-sandbox` | `verified-primary` | J:4 B:3 | Meta RAM 提出面向长程 Autoresearch Agent 的 Harbor 化自动造题闭环（Propose→Solve→5维Review），实证纯自主造题接近饱和（Opus-5 达 98.0），唯有提供具体 Grounding 材料与实例化指导才能将难度拉低 28–46.5 分并跨 Held-Out 模型泛化。 |
| [BenchHarness](./benchharness.md) | `auto-benchmark` | `judge, builder, meta` | 4/5/4 | `llm-judge` | `verified-primary` | J:2 B:2 | CUHK MMLab 提出「大脑规划器（Design/Grounding/Allocation）+ 小脑执行器（Proposal→Design→Generation→Repair/Review）+ 模型反馈 Guidance 精炼」的多模态端到端自动化基准定制框架，将已饱和的公开标注数据集（80–100% 准确率）重铸为 16 套高难度基准（压低模型分 5.8–72.7 pp、拉大区分度 +2.9–27.3 pp），人工核验正确率达 98.2%。 |
| [EnvAudit](./envaudit.md) | `framework` | `judge, builder` | 5/5/4 | `execution-sandbox` | `verified-primary` | J:2 B:1 | Shreshth Rajan 提出的 RL 环境与代码 Benchmark 反 Reward-Hacking 自动化审计与加固框架：揭示 SWE-bench Verified 28.5% 可被错误补丁绕过（拉高 134 个前沿模型同难度 Pass@1 +14.14 pp）及 LLM 生成增强测试高达 61.9% 自身通不过金标准，并以 Docker Gold-Sanity 门控、双盲/白盒作弊探测与零 LLM Grader 变异测试闭环修复。 |
| [EvalOpt (Microsoft AgentOpt)](./evalopt.md) | `auto-benchmark` | `judge, meta` | 5/3/5 | `preference-evolution` | `verified-primary` | J:3 B:2 | Microsoft AgentOpt 团队提出面向开放域任务的固定权重裁判自动演化框架（EnvOpt 姊妹篇）：以「同维度跨源组分歧采样 + 随机锚点」将有效人类标注产率提升 37.3%，再通过「实现检验/效果检验双分离 + W/R/B 三态回滚保诊断 + 密封 Val 验证」深度优先演化可执行评估程序，跨 19 领域达到 69.6% 一致率（超 Seed +8.0 pp、超 GEPA +5.5 pp）且显著提升下游 Critique 与 RL 训练。 |
| [gBench](./gbench.md) | `framework` | `judge, builder, meta` | 5/4/4 | `hybrid-rule-plus-rubric` | `verified-primary` | J:3 B:3 | Google DeepMind 开源的统一模型能力与服务性能评测基座，以 (subject_id, scaffold_id) 十一字段版本契约、双边断言与 Chat-Template 孪生探针、诚实硬报错机制和进度驱动 EndpointRelay 树立了防评测漂移的工业标杆。 |
| [metabench](./metabench.md) | `auto-benchmark` | `judge, builder, meta` | 5/5/5 | `deterministic-code` | `verified-primary` | J:3 B:1 | ICLR 2025 心理测量学驱动的稀疏基准蒸馏框架：基于 >5,000 个 LLM 的 1.52 亿条作答记录，通过 1D-IRT 拟合、分位 Fisher 信息筛选与跨基准联合 GAM 重构，将 6 大基准（28,632 题）压缩至 <3%（858 题），以 0.582% RMSE（Spearman r=0.998）还原总榜，并发现单潜因子可解释 79.3% 方差。 |
| [Soft-SVeRL (Cohere Labs)](./soft-sverl.md) | `framework` | `judge, builder, meta` | 5/3/4 | `llm-judge` | `verified-primary` | J:2 B:2 | Cohere Labs 提出基于原子 Checklist 软奖励的 Soft-RLVR 与自验证 Soft-SVeRL 框架：从理论上刻画原子拆解「1/K 方差缩减 vs 部分给分偏差 Δ*」的精确 MSE 权衡，实证揭示共享参数自裁判必然触发 Always-Yes Collapse（IFEval 暴跌 19 分），并以金标锚定+保守 Replay+失败子集 Partition Yes-Rate 惩罚稳定训练。 |
| [大bench时代生存指南 (JamesZhu1102)](./terminal-bench-trajectory-guide.md) | `essay` | `judge, builder` | 4/5/3 | `execution-sandbox` | `partial-access` | J:4 B:2 | James Zhu 提出自下而上（Bottom-up）的终端 Agent 造题实战手册：直接从日常 Claude Code/Codex 本机翻车返工日志中按「找→切→造→跑」四步提炼 Terminal-Bench 级容器化考题，并强调必须通过破坏性反测与盲解正测双重考验判分器（注：X 原帖受登录限制，核心要点经多源二手报道交叉核验）。 |

### 20-AutoResearch-相关工作

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [AutoAutoResearch (rekursiv.ai)](./autoautoresearch.md) | `auto-research` | `judge, builder, meta` | 4/4/5 | `execution-sandbox` | `verified-primary` | J:2 B:2 | rekursiv.ai 开源多智能体元研究系统（Trackinizer 认识论图库 + Priml/Configgle 可继承实验底座 + sagent 自变异代理）：3 天运行 6,164 场实验并自我改写研究流程与交接规范，将 NanoChat 5 分钟 B200 训练推至 0.887791 10-seed BPB SoTA。 |
| [Recursive AutoResearch](./recursive-automated-ai-research.md) | `auto-research` | `judge, builder, meta` | 5/3/5 | `execution-sandbox` | `verified-primary` | J:2 B:2 | Recursive 自动化 AI 研究系统在 NanoChat（0.9109 BPB）、NanoGPT Speedrun（77.34–77.5 s 刷新 83 次人工纪录）与 SOL-ExecBench（0.754 均值缩小 18% 硬件极限差距）三基准均创当时 SoTA，核心实证揭示搜索越强、评测器与反 Reward-Hacking 检测器越必须同步协同演化。 |
| [Scientific Taste (RLCF)](./scientific-taste.md) | `auto-research` | `judge, builder, meta` | 5/3/5 | `preference-evolution` | `verified-primary` | J:1 B:1 | 提出基于社区反馈的强化学习范式 RLCF，用 72 万对同领域同期论文引用偏序训练 Scientific Judge（30B 达 82.7% 超越 GPT-5.4 Thinking 并跨时间/跨学科/跨指标泛化），再以锦标赛对比式 GRPO 训练 Scientific Thinker 提升开放式研究立意。 |

### 21-数据合成相关工作

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [数据 Taste (DatumWell)](./data-taste-datumwell.md) | `essay` | `judge, builder, meta` | 3/3/3 | `theoretical` | `partial-access` | J:0 B:1 | DatumWell 创始人 Allen 于 2026-11-20 在 X 发布的关于“什么是好的数据 Taste”的 X Article 分享（原文受登录墙限制暂不可直接抓取，本卡片严格区分已核验元信息/平台实践背景与未获取正文）。 |
| [EnvOpt](./envopt.md) | `data-env-synthesis` | `judge, builder, meta` | 5/5/5 | `hybrid-rule-plus-rubric` | `verified-primary` | J:7 B:6 | 微软 AgentOpt 系列核心数据闭环框架：通过可溯源行为图谱（TBM）、World→Scene→Task 单一真值源迭代造境（IEC）与目标条件化上下文精炼（TCR），将 GRPO 可学习任务率从 21.4% 提至 58.5%，三基准平均提升 +6.36~+16.22 pp 并泛化至 OOD 基准。 |
| [Recipe + Runtime 环境合成](./recipe-runtime-env-synthesis.md) | `essay` | `builder, meta` | 2/4/3 | `theoretical` | `partial-access` | J:0 B:1 | 记录“Agent 环境合成收敛为声明式 Recipe + 隔离执行 Runtime”架构范式的小红书社区讨论（原短链返回 HTTP 404 且未获公开全文索引，本卡片明确区分原始标题事实与行业通用架构对照，不杜撰原帖引文）。 |

### 22-多模态与影视媒体-Benchmark

| 文献（点击进入 SourceCard） | 类型 | KB 定向 | 相关性 (J/B/R) | 验证范式 | 证据等级 | 反向引用 | 一句话摘要（Agent 速览） |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| [MediaStormBench-CameraLog](./mediastormbench-cameralog.md) | `benchmark` | `judge, builder` | 5/5/3 | `deterministic-code` | `verified-primary` | J:4 B:3 | 影视飓风真实后期实战基准首期子集（330 段 20 机型真实无元数据 Log 片段 + 单一公式库派生的 4 组对照实验与缺选项探针），揭示 11 个主流多模态模型仅靠画面准确率 ≤0.20 且在缺正确答案探针中几乎永不拒答，暴露语义先验捷径与像素定量测量鸿沟。 |
