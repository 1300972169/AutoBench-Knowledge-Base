---
object_type: AutoResearchNote
id: ar-builder-kb-bootstrap-2026-12-03
kb_type: builder
title: "冷启动 Auto-Research 总结：35 篇文献中的 Builder 造题与环境合成观察"
benchmark_or_topic: kb-bootstrap
date: "2026-12-03"
domains:
  - general
  - infra
  - finance
  - code
  - cowork
  - office
  - retrieval
  - multimodal
sources:
  - bnote-envopt
  - bnote-benchharness
  - bnote-autobenchmark-meta-ram
  - bnote-coworkenv
  - bnote-finmathbench
  - bnote-sol-execbench
  - bnote-rsibench-infra
  - bnote-freshstack
  - bnote-widesearch
  - bnote-vidore-v3
  - bnote-metabench
  - bnote-mediastormbench-cameralog
  - bnote-evocowork
  - bnote-autoautoresearch
status: active
---

# 冷启动 Auto-Research 总结：35 篇文献中的 Builder 造题与环境合成观察（2026-12-03）

> 本篇为 `builder-kb/auto-research/` 的第一篇带时间后缀记录，汇总建库阶段精读 35 篇 Builder 相关文献后的核心造题观察、各领域标杆速览与开放问题，供后续实验自主探索。按阶段查找全部论文笔记请见 [`../_index.md`](../_index.md)。

## 1. 实证中最反复出现的有效机制

- **单一真值源同步派生**：[EnvOpt](../notes/envopt.md) 从同一个 `World → Scene → Task` 真值对象同步派生用户请求、用户事实与状态优先 Checker，配合白盒契约测与行为探针，将可学习任务率从 21.4% 提至 58.5%（2.7×）；[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.md) 用一套厂商公式代码库同时派生正负例与解析基线。
- **有抓手的 Grounding 与结构化造题流程**：[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.md) 证明无约束自主造题迅速饱和（Opus-5 98.0），挂载细粒度 Spec + 只读 Grounding 语料后得分立降 28–46.5 分；[BenchHarness](../notes/benchharness.md) 显示结构化执行状态机将终审通过率从 18.8% 拉升至 76.7%。
- **隔离容器与冻结快照**：高口碑基准普遍采用 Harbor/Docker 断网沙箱与日期冻结快照（[CoworkEnv](../notes/coworkenv.md)、[BrowseComp-Plus](../notes/browsecomp-plus.md)、[BankerToolBench](../notes/bankertoolbench.md)）；[FreshStack](../notes/freshstack.md) 用固定 GitHub 快照 + 多检索器 Oracle 池化把整套造题成本压到约 270 美元。
- **程序化真值与连续/稀疏指标破饱和**：[FinMathBench](../notes/finmathbench.md) 用 148 条可执行公式 + 反向变量遮蔽保证答案零误差；[SOL-ExecBench](../notes/sol-execbench.md) 用硬件光速上界 `SOL Score`（$r=0.981$）替代失真的相对加速比（$r=0.10$）；[metabench](../notes/metabench.md) 用 IRT 稀疏选点以 <3% 题量达成 0.582% 总榜 RMSE。

## 2. 各领域代表性造题路线速览

| 领域 | 代表工作（直达 Builder 笔记） | 造题亮点 |
| :--- | :--- | :--- |
| **Infra / 性能** | [SOL-ExecBench](../notes/sol-execbench.md)、[RSIBench-Infra](../notes/rsibench-infra.md)、[FlashInfer-Bench](../notes/flashinfer-bench.md)、[KernelBench](../notes/kernelbench.md) | 11 维分层子图抽取、对抗 Agent 探针排雷、生产 Trace 四元组、OCI 镜像与多机任务 |
| **Cowork / Office** | [EvoCowork](../notes/evocowork.md)、[FrontierCowork](../notes/frontiercowork.md)、[OmegaUse-OfficeVal](../notes/omegause-officeval.md)、[CoworkEnv](../notes/coworkenv.md) | Harbor 12 服务/四模态交付物容器、1,715→100 专家漏斗、生成器-判别器隔离 |
| **财务金融** | [BankerToolBench](../notes/bankertoolbench.md)、[FinMathBench](../notes/finmathbench.md)、[BizFinBench.v2](../notes/bizfinbench-v2.md) | 502 人心理测量学蓝图、离线冻结 MCP、可执行公式 DAG 反向遮蔽、真实股市模拟盘 |
| **代码工程** | [SpecEngineeringBench](../notes/specengineeringbench.md)、[SWE-Gym](../notes/swe-gym.md)、[Terminal-Bench 指南](../notes/terminal-bench-trajectory-guide.md) | 去 Issue 给中性 PRD、531 多共存缺陷、本机翻车日志切片、Per-Instance Capping |
| **知识检索 / RAG** | [BrowseComp-Plus](../notes/browsecomp-plus.md)、[WideSearch](../notes/widesearch.md)、[FreshStack](../notes/freshstack.md)、[ViDoRe V3](../notes/vidore-v3.md)、[DeepSearchQA](../notes/deepsearchqa.md) | 固定人工核验语料、盲上下文去抽取偏置、宽表查全、低成本 GitHub 快照池化 |

## 3. 最值得警惕的失效案例

- **闭卷直答与事后线索泄漏**：[BrowseComp-Plus](../notes/browsecomp-plus.md)、[WideSearch](../notes/widesearch.md)、[ViDoRe V3](../notes/vidore-v3.md) 均需用闭卷面板淘汰纯记忆题；轨迹切题严禁泄露修复思路。
- **域内过拟合与盲改代码崩溃**：[EvoCowork](../notes/evocowork.md) 中自动进化在域内提分但跨文件迁移归零/负迁移，AHE 盲改代码崩溃 31/120 次；[AutoAutoResearch](../notes/autoautoresearch.md) 警示继承配方混淆可解释 97.79%–100% 表面增益，需做好基线对照与 Held-Out 验证。
- **环境缺陷与规划缺陷混淆**：[EnvOpt](../notes/envopt.md) 提醒需区分工具/状态 Bug（修环境）与题干歧义（修规划）。

## 4. 后续实验待探索问题

1. **成本与区分度甜点**：结合真实 Grounding 语料与多基线行为探针，最低多少构建成本即可达到稳定的高区分度？
2. **跨任务泛化**：造题经验沉淀到 `builder-kb/auto-research/` 后，哪些经验在跨领域迁移时依然有效、哪些只对单域生效？
3. **后续回写约定**：每次造完一个新 Benchmark 后，在本目录新增 `<benchmark>_YYYY-MM-DD.md`，重点记录**候选到入库的真实留存率、有效合成策略、废题根因与踩坑教训**。
