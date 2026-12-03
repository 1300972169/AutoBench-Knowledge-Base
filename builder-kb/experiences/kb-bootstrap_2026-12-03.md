---
object_type: ExperienceSummary
id: exp-builder-kb-bootstrap-2026-12-03
kb_type: builder
title: "冷启动建库总结：36 项调研中的 Builder 核心观察"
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
  - src-envopt
  - src-benchharness
  - src-autobenchmark-meta-ram
  - src-coworkenv
  - src-finmathbench
  - src-sol-execbench
  - src-freshstack
  - src-widesearch
  - src-vidore-v3
  - src-metabench
  - src-mediastormbench-cameralog
  - src-evocowork
status: active
---

# 冷启动建库总结：36 项调研中的 Builder 核心观察（2026-12-03）

> 本篇为 `builder-kb/experiences/` 的第一篇带时间后缀记录，仅汇总冷启动精读 36 篇材料后的高信号造题与环境合成观察，供后续实验自行探索与验证；完整按阶段索引请见 [`../_index.md`](../_index.md)。

## 1. 实证中最反复出现的有效机制

- **单一真值源同步派生**：[EnvOpt](../../notes/envopt.md) 从同一个 `World → Scene → Task` 真值对象同步派生用户请求、用户事实与状态优先 Checker，配合白盒契约测与行为探针，将可学习任务率从 21.4% 提到 58.5%（2.7×）；[MediaStormBench-CameraLog](../../notes/mediastormbench-cameralog.md) 用一套厂商公式代码库同时派生正负例与解析基线。
- **有抓手的 Grounding 与结构化造题流程**：[AutoBenchmark (Meta RAM)](../../notes/autobenchmark-meta-ram.md) 证明无约束自主造题迅速饱和（Opus-5 98.0），挂载细粒度 Spec + 只读 Grounding 语料后得分立降 28–46.5 分；[BenchHarness](../../notes/benchharness.md) 显示结构化执行状态机将终审通过率从 18.8% 拉升至 76.7%。
- **隔离容器与冻结快照**：高口碑基准普遍采用 Harbor/Docker 断网沙箱与日期冻结快照（[CoworkEnv](../../notes/coworkenv.md)、[BrowseComp-Plus](../../notes/browsecomp-plus.md)、[BankerToolBench](../../notes/bankertoolbench.md)）；[FreshStack](../../notes/freshstack.md) 用固定 GitHub 快照 + 多检索器 Oracle 池化把整套造题成本压到约 270 美元。
- **程序化真值与连续/效率指标破饱和**：[FinMathBench](../../notes/finmathbench.md) 用 148 条可执行公式 + 反向变量遮蔽保证答案零误差；[SOL-ExecBench](../../notes/sol-execbench.md) 用硬件光速上界 `SOL Score`（$r=0.981$）替代失真的相对加速比（$r=0.10$）；[metabench](../../notes/metabench.md) 用 IRT 稀疏选点以 <3% 题量达成 0.582% 总榜 RMSE。

## 2. 最值得警惕的失效案例

- **闭卷直答与事后线索泄漏**：[BrowseComp-Plus](../../notes/browsecomp-plus.md)、[WideSearch](../../notes/widesearch.md)、[ViDoRe V3](../../notes/vidore-v3.md) 均需用闭卷面板淘汰纯靠参数记忆能答对的题；从真实轨迹切题（[Terminal-Bench 轨迹指南](../../notes/terminal-bench-trajectory-guide.md)）严禁在题面泄露修复思路。
- **域内过拟合与盲改代码崩溃**：[EvoCowork](../../notes/evocowork.md) 显示自动进化在域内有效（+4.90/+2.64），但跨文件迁移几乎归零甚至负迁移，且 AHE 因无保护改代码导致 31/120 次崩溃。
- **缺少行为探针分桶**：不剔除全对/全错废题或不设单题采样上限（[SWE-Gym](../../notes/swe-gym.md) Cap=2），会严重稀释区分度与下游训练信号。

## 3. 后续实战待验证方向

- 后续每构建完一个新 Benchmark，请在此目录追加 `<benchmark>_YYYY-MM-DD.md`，重点记录：**候选到入库的真实留存率、哪类合成策略最省成本且不掉质、出现了哪些意料之外的废题或环境 Bug**。
