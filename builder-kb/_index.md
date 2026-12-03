# Builder KB Index（造题、环境与数据合成知识库）

> 聚焦**“给定需求与原始数据，如何构造高保真、可执行、高区分度、低废题率的题目、沙箱环境、可靠真值与筛选子集”**。
> 本库由两部分组成：**`core/`**（跨任务复用的 12 篇核心合成专题）与 **`experiences/`**（每次构造完一个 Benchmark 后按时间后缀追加的实战经验总结）。

---

## 一、实战经验总结（按时间倒序 · 可持续追加）

- 完整时间线与提交说明见 [`experiences/_index.md`](./experiences/_index.md)，新增总结请参照 [`experiences/TEMPLATE.md`](./experiences/TEMPLATE.md) 以 `<benchmark-slug>_YYYY-MM-DD.md` 命名提交。
- **最新总结**：[`kb-bootstrap-builder-summary_2026-12-03.md`](./experiences/kb-bootstrap-builder-summary_2026-12-03.md) — 冷启动建库总结：36 项前沿工作中的 Benchmark 造题与环境合成核心经验（`2026-12-03`）

---

## 二、核心合成专题（`core/` · 5 阶段 × 12 篇）

### Stage 1 · 任务提炼、规格建模与执行编排（`stage: task-framing`）

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [生产轨迹挖矿与故障前夕切片造题](./core/01-task-and-spec-framing/trajectory-mining-and-failure-slicing.md) | `bkb-trajectory-mining-and-failure-slicing` | `P0` | `0.94` | 存在真实 Agent 返工日志、生产 Trace 或社区长问答，需 TBM 归并与故障前夕无泄密切片 | 7 |
| [心理测量学蓝图规划与高保真 Grounding 规格化](./core/01-task-and-spec-framing/psychometric-blueprint-and-grounded-spec.md) | `bkb-psychometric-blueprint-and-grounded-spec` | `P0` | `0.95` | 需从高层需求规划配额蓝图、挂载一手只读 Grounding 语料并用盲上下文/中性 PRD 去捷径 | 10 |
| [规划-执行分层状态机与错题对比精炼](./core/01-task-and-spec-framing/structured-executor-and-contrastive-refinement.md) | `bkb-structured-executor-and-contrastive-refinement` | `P0` | `0.93` | 自由单次造题良率低，需规划-六步执行状态机、双向纠偏路由与验真后错题对比精炼 | 6 |

### Stage 2 · 环境、运行时与快照隔离（`stage: env-runtime`）

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [World → Scene → Task 单一真值源派生](./core/02-environment-and-runtime-synthesis/single-source-of-truth-world-scene-task.md) | `bkb-single-source-of-truth-world-scene-task` | `P0` | `0.96` | 构造多轮交互/多服务环境或公式对照基准，须由唯一 `setup→make_task(data)` 同步派生题干/角色事实/Checker | 5 |
| [Recipe + Runtime 解耦与 Harbor/OCI 标准化容器封装](./core/02-environment-and-runtime-synthesis/recipe-runtime-and-harbor-containerization.md) | `bkb-recipe-runtime-and-harbor-containerization` | `P0` | `0.94` | 需封装跨 Harness 断网 Harbor/OCI 容器、三作业隔离、离线 MCP、进度心跳中继与去等待噪声基建 | 13 |
| [生成-判别上下文隔离与冻结静态快照](./core/02-environment-and-runtime-synthesis/generator-discriminator-isolation-and-frozen-snapshots.md) | `bkb-generator-discriminator-isolation-and-frozen-snapshots` | `P0` | `0.92` | 安全对抗定标需隔离题干上下文，或依赖易漂移网页/代码/金融 API 须构建日期冻结静态快照与防泄漏护栏 | 10 |

### Stage 3 · 真值生成与多源交叉核验（`stage: ground-truth`）

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [先验公式逆向设题与可执行程序 Oracle 合成](./core/03-ground-truth-and-cross-verification/formula-and-programmatic-oracle-synthesis.md) | `bkb-formula-and-programmatic-oracle-synthesis` | `P0` | `0.94` | 存在公式引擎/可执行参考/活公式/多分支代码，须用程序算准真值、逆向遮蔽并解耦语义参考与计分基线 | 9 |
| [多源信息差设题与交叉池化核验](./core/03-ground-truth-and-cross-verification/multi-source-asymmetry-and-cross-verification.md) | `bkb-multi-source-asymmetry-and-cross-verification` | `P0` | `0.93` | 构造跨文档/跨服务/跨模态多跳任务，须结合异构 BM25+稠密 Oracle 池化、高召回预筛、Span 盲审与全要点门禁 | 8 |

### Stage 4 · 难度爬坡与抗饱和设计（`stage: difficulty-scaling`）

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [连续物理上界与高优化空间任务构造](./core/04-difficulty-and-saturation-breaking/continuous-upper-bound-and-budget-asymmetry.md) | `bkb-continuous-upper-bound-and-budget-asymmetry` | `P0` | `0.95` | 传统 0/1 或相对加速比易饱和/失真，须锚定硬件 SOL 物理上界、单杠杆预算博弈与噪声带 Elo 排序 | 7 |
| [饱和数据集重铸与宽深效率多维加压](./core/04-difficulty-and-saturation-breaking/recasting-saturated-benchmarks-and-efficiency-metrics.md) | `bkb-recasting-saturated-benchmarks-and-efficiency-metrics` | `P1` | `0.91` | 需低成本重铸 80%–100% 已饱和旧数据集，或通过宽表查全/多缺陷/跨文件组合/反先验解耦/经济价值加权破局 | 11 |

### Stage 5 · 行为探针、排雷与防过拟合筛选（`stage: probe-filtering`）

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [多基线行为探针、对抗排雷与可解性分桶](./core/05-behavior-probe-and-filtering/behavior-probe-and-solvability-bucketing.md) | `bkb-behavior-probe-and-solvability-bucketing` | `P0` | `0.96` | 候选任务入库/送训前须跑极速冒烟、参考解准入、Docker 金标准/变异测、盲白盒作弊攻击与连续三桶过滤 | 13 |
| [心理测量学 IRT 稀疏筛选与环外 Held-Out 防过拟合](./core/05-behavior-probe-and-filtering/irt-sparse-selection-and-heldout-anti-overfit.md) | `bkb-irt-sparse-selection-and-heldout-anti-overfit` | `P1` | `0.92` | 需将冗余大题库压缩至 <3% 高区分度锚点集，并建立互斥双集、零反馈环外 Held-Out 与密封/OOD 防火墙 | 9 |
