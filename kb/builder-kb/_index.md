# Builder KB Index（造题、环境与数据合成知识库 · Layer 1）

> **回答的核心问题**：*“给定评测需求 $Q$ 与原始数据 $D_{\text{raw}}$，如何构造高质量、高区分度、可执行、难被捷径破解的题目、沙箱环境、可靠真值与高信噪比筛选子集？”*
>
> **严守双库边界**：本库与 `kb/judge-kb/` 物理分离（参见 [`SCHEMA.md`](../../SCHEMA.md) 与 [`AGENTS.md`](../../AGENTS.md)）。在 AutoBench 两阶段飞轮中，前 $N$ 轮校准期收敛后 `kb/judge-kb/` 全部 **冻结（frozen）**，进入生产期（$t > N$）后由 `Editor Agent` 持续演化本库与 `Builder Agent System`。

- **总计原子模式（`BuilderPattern`）**：**12 篇**（P0 核心配方 **10 篇**，P1 进阶配方 **2 篇**）
- **覆盖生产阶段**：5 大全生命周期阶段（`task-framing` → `env-runtime` → `ground-truth` → `difficulty-scaling` → `probe-filtering`）
- **实证溯源覆盖**：锚定 [`kb/sources/_index.md`](../sources/_index.md) 全部 **36 项**原始文献/基准卡片（含 3 项显式标注 `partial-access` 的透明边界条目）

---

## 一、角色路由指南（Progressive Disclosure）

### 1. 给 `Builder Agent`（只读加载 · 构造并行 Subagent + Verifier 流水线）
**严禁一次全量读入全部 12 张卡片**；请按当前合成流水线的活动阶段与 `Trigger` 精确钻取对应高权重卡片，并在内部按如下标准拓扑编排并行 Subagent：
1. **规划与锚定子代理（Planner Subagent · Stage 1）**：优先加载 `bkb-trajectory-mining-and-failure-slicing`（有真实 Trace/日志时）或 `bkb-psychometric-blueprint-and-grounded-spec`（从高层需求 $Q$ 起步时），锁定 Blueprint、只读哈希 Grounding 语料与去线索化规格。
2. **结构化执行与环境子代理池（Parallel Executor / Env-Builder Subagents · Stages 1–3）**：以 `bkb-structured-executor-and-contrastive-refinement` 为微状态机骨架并发执行单题构造；有状态交互/多服务任务强制加载 `bkb-single-source-of-truth-world-scene-task` 与 `bkb-recipe-runtime-and-harbor-containerization`，涉及外部知识或对抗安全必加 `bkb-generator-discriminator-isolation-and-frozen-snapshots`；按领域分流加载 `bkb-formula-and-programmatic-oracle-synthesis`（计算/代码/Infra/办公）或 `bkb-multi-source-asymmetry-and-cross-verification`（多跳检索/多模态 RAG/跨服务）。
3. **加压与防饱和子代理（Difficulty Scaler · Stage 4）**：可建物理/预算上界任务加载 `bkb-continuous-upper-bound-and-budget-asymmetry`；存量饱和数据重铸与效率指标加压加载 `bkb-recasting-saturated-benchmarks-and-efficiency-metrics`。
4. **独立验证与探针过滤子代理（Independent Verifier & Probe Gate · Stage 5）**：在任何题目入库前，强制串联 `bkb-behavior-probe-and-solvability-bucketing`（极速冒烟 → 参考解准入 → 白盒三联/变异测试 → 双模式作弊攻防 → 闭卷+多基线分桶），并按 `bkb-irt-sparse-selection-and-heldout-anti-overfit` 切分泄漏组、执行稀疏精选并永远保留零反馈环外 Held-Out 审计。

### 2. 给 `Editor Agent`（生产期 $t > N$ 演化维护 · 严格区分长期 KB vs 短期 Prompt）
在 `kb/judge-kb/` **完全冻结**前提下，每轮基于冻结 Judge 的四维报告与 `Builder` 运行 Trace 执行棘轮更新时，**必须强制执行“长短期双轨分流”**：
- **写入长期 `kb/builder-kb/`（跨任务通用资产，改配方或调 `weight`）**：仅当某失败模式、反作弊漏洞、分桶阈值缺陷或高收益构题机制在**多个独立任务/批次重复出现**，且可抽象为与具体业务数据解耦的通用工程方法时，才修改对应 `BuilderPattern` 卡片正文、调整 `weight`，并将**含回滚失败诊断（Lessons）**记录到该卡「演化与优化笔记」与 `kb/log.md`（遵循 `EvalOpt` / `Trackinizer` 原则：回滚丢代码但永不丢诊断）。
- **注入短期 `Builder Agent System`（当前任务 Prompt / 运行上下文，绝不污染 KB）**：凡与单批任务强绑定的具体资产——如本次 Grounding 语料路径、具体业务脱敏词表/白名单常量、当前轮次 `Guidance Agent` 生成的特定子任务指南 $g_i^{(t)}$、特定硬件芯片频率/隐藏基线表 $T_b$、单题 Dockerfile/Python 局部修复堆栈以及本次实验的 Canary GUID——一律仅作用于当前 `Builder Agent System` 临时提示词与运行配置，**严禁写回 `kb/builder-kb/`**。

---

## 二、按 5 大合成阶段全量索引矩阵

### Stage 1 · `01-task-and-spec-framing/`（任务提炼、规格建模与执行编排 · `stage: task-framing`）

| Pattern（点击精读） | ID | Priority | Weight | Trigger（核心加载条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [生产轨迹挖矿与故障前夕切片造题](./01-task-and-spec-framing/trajectory-mining-and-failure-slicing.md) | `bkb-trajectory-mining-and-failure-slicing` | `P0` | `0.94` | 存在真实 Agent 返工日志、生产 Trace 或社区长问答 $D_{\text{raw}}$，需 TBM 归并与故障前夕无泄密切片 | 7 |
| [心理测量学蓝图规划与高保真 Grounding 规格化](./01-task-and-spec-framing/psychometric-blueprint-and-grounded-spec.md) | `bkb-psychometric-blueprint-and-grounded-spec` | `P0` | `0.95` | 需从高层需求 $Q$ 规划配额蓝图、挂载一手只读 Grounding 语料并用盲上下文/中性 PRD 去捷径 | 10 |
| [规划-执行分层状态机与错题对比精炼](./01-task-and-spec-framing/structured-executor-and-contrastive-refinement.md) | `bkb-structured-executor-and-contrastive-refinement` | `P0` | `0.93` | 自由单 Agent 造题良率低，需大脑规划-小脑六步执行状态机、双向纠偏路由与验真后错题对比精炼 | 6 |

### Stage 2 · `02-environment-and-runtime-synthesis/`（环境、运行时与快照隔离 · `stage: env-runtime`）

| Pattern（点击精读） | ID | Priority | Weight | Trigger（核心加载条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [World → Scene → Task 单一真值源派生](./02-environment-and-runtime-synthesis/single-source-of-truth-world-scene-task.md) | `bkb-single-source-of-truth-world-scene-task` | `P0` | `0.96` | 构造多轮交互/多服务环境或公式对照基准，须由唯一 `setup→make_task(data)` 同步派生题干/角色事实/Checker | 5 |
| [Recipe + Runtime 解耦与 Harbor/OCI 标准化容器封装](./02-environment-and-runtime-synthesis/recipe-runtime-and-harbor-containerization.md) | `bkb-recipe-runtime-and-harbor-containerization` | `P0` | `0.94` | 需封装跨 Harness 断网 Harbor/OCI 容器、三作业隔离、离线 MCP、进度心跳中继与去等待噪声基建 | 13 |
| [生成-判别上下文隔离与冻结静态快照](./02-environment-and-runtime-synthesis/generator-discriminator-isolation-and-frozen-snapshots.md) | `bkb-generator-discriminator-isolation-and-frozen-snapshots` | `P0` | `0.92` | 安全对抗定标需隔离题干上下文，或依赖易漂移网页/代码/金融 API 须构建日期冻结静态快照与防泄漏护栏 | 10 |

### Stage 3 · `03-ground-truth-and-cross-verification/`（真值生成与多源交叉核验 · `stage: ground-truth`）

| Pattern（点击精读） | ID | Priority | Weight | Trigger（核心加载条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [先验公式逆向设题与可执行程序 Oracle 合成](./03-ground-truth-and-cross-verification/formula-and-programmatic-oracle-synthesis.md) | `bkb-formula-and-programmatic-oracle-synthesis` | `P0` | `0.94` | 存在公式引擎/可执行参考/活公式/多分支代码，须用程序算准真值、逆向遮蔽并解耦语义参考与计分基线 | 9 |
| [多源信息差设题与交叉池化核验](./03-ground-truth-and-cross-verification/multi-source-asymmetry-and-cross-verification.md) | `bkb-multi-source-asymmetry-and-cross-verification` | `P0` | `0.93` | 构造跨文档/跨服务/跨模态多跳任务，须结合异构 BM25+稠密 Oracle 池化、高召回预筛、Span 盲审与全要点门禁 | 8 |

### Stage 4 · `04-difficulty-and-saturation-breaking/`（难度爬坡与抗饱和设计 · `stage: difficulty-scaling`）

| Pattern（点击精读） | ID | Priority | Weight | Trigger（核心加载条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [连续物理上界与高优化空间任务构造](./04-difficulty-and-saturation-breaking/continuous-upper-bound-and-budget-asymmetry.md) | `bkb-continuous-upper-bound-and-budget-asymmetry` | `P0` | `0.95` | 传统 0/1 或相对加速比易饱和/失真，须锚定硬件 SOL 物理上界、单杠杆预算博弈与噪声带 Elo 排序 | 7 |
| [饱和数据集重铸与宽深效率多维加压](./04-difficulty-and-saturation-breaking/recasting-saturated-benchmarks-and-efficiency-metrics.md) | `bkb-recasting-saturated-benchmarks-and-efficiency-metrics` | `P1` | `0.91` | 需低成本重铸 80%–100% 已饱和旧数据集，或通过宽表查全/多缺陷/跨文件组合/反先验解耦/经济价值加权破局 | 11 |

### Stage 5 · `05-behavior-probe-and-filtering/`（行为探针、排雷与防过拟合筛选 · `stage: probe-filtering`）

| Pattern（点击精读） | ID | Priority | Weight | Trigger（核心加载条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [多基线行为探针、对抗排雷与可解性分桶](./05-behavior-probe-and-filtering/behavior-probe-and-solvability-bucketing.md) | `bkb-behavior-probe-and-solvability-bucketing` | `P0` | `0.96` | 候选任务入库/送训前须跑极速冒烟、参考解准入、Docker 金标准/变异测、盲白盒作弊攻击与连续三桶过滤 | 13 |
| [心理测量学 IRT 稀疏筛选与环外 Held-Out 防过拟合](./05-behavior-probe-and-filtering/irt-sparse-selection-and-heldout-anti-overfit.md) | `bkb-irt-sparse-selection-and-heldout-anti-overfit` | `P1` | `0.92` | 需将冗余大题库压缩至 <3% 高区分度锚点集，并建立互斥双集、零反馈环外 Held-Out 与密封/OOD 防火墙 | 9 |
