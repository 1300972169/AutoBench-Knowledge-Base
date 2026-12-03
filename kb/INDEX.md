# AutoBench Knowledge Base Master Index（Layer 1 总导航地图）

> **Agent 导航提示**：请从本页或程序化索引 [`index.json`](./index.json) 出发，按角色与任务目标只加载所需子目录的 `_index.md`，不要全量读取 `sources/` 下的 36 个文件。完整操作契约见 [`../AGENTS.md`](../AGENTS.md) 与 [`../SCHEMA.md`](../SCHEMA.md)。

---

## 1. 当前知识库全景统计（Cold-Start v1.0 · 2026-12-03）

| 层级与模块 | 入口索引 | 对象类型 | 数量 | 核心职责 |
| :--- | :--- | :---: | :---: | :--- |
| **原始收集层（L3 · 不可变）** | [`Benchmark-Collection/README.md`](../Benchmark-Collection/README.md) | Raw Tables | 22 分类（36 项独立工作 / 41 行） | 团队人类 PR 调研源数据（Source of Truth） |
| **文献精读层（L2A）** | [`sources/_index.md`](./sources/_index.md) | `SourceCard` | **36 篇**（33 篇 `verified-primary`，3 篇 `partial-access`） | 逐篇一手精读卡片，含 Judge / Builder / Auto-Research 定向拆解 |
| **评判知识库（L2B · Dual KB #1）** | [`judge-kb/_index.md`](./judge-kb/_index.md) | `JudgePattern` | **12 条**（覆盖 4 维判准 + 校准元方法） | 服务 `Judge Agent` 评测、反作弊审计与前 3 轮人类偏序校准（校准后冻结） |
| **造题知识库（L2C · Dual KB #2）** | [`builder-kb/_index.md`](./builder-kb/_index.md) | `BuilderPattern` | **12 条**（覆盖 5 大合成生命周期阶段） | 服务 `Builder Agent System` 造题、环境合成、真值构造与行为探针过滤 |
| **Auto-Research 综合层（L2D）** | [`research/_index.md`](./research/_index.md) | `ResearchSynthesis` | **4 篇** | 闭环引擎综述、双库切分范式、首版「Benchmark 大众点评」与核心假设 `H1–H6` |
| **机器索引与演化日志（L1）** | [`index.json`](./index.json) · [`log.md`](./log.md) | Index / Audit | 1 JSON + 1 Log | 供 Agent 按字段/权重/反向引用程序化查询，记录全部增量与回滚诊断 |

---

## 2. 按任务场景快速路由

### 场景 A：设计或校准 Judge / Verifier（Phase 1 · 1 < t ≤ N）
1. 进入 [`judge-kb/_index.md`](./judge-kb/_index.md)，按维度查阅 `Question`、`Rubric`、`Solvability`、`Rule-based Quality` 与 `Calibration` 的 P0 检查清单。
2. 必读综合指南：[`research/02-judge-vs-builder-taxonomy.md`](./research/02-judge-vs-builder-taxonomy.md)（为什么必须分离并冻结 Judge）。
3. 核心一手源文献速达：[`evalopt.md`](./sources/evalopt.md)、[`envaudit.md`](./sources/envaudit.md)、[`soft-sverl.md`](./sources/soft-sverl.md)、[`sol-execbench.md`](./sources/sol-execbench.md)、[`evocowork.md`](./sources/evocowork.md)、[`omegause-officeval.md`](./sources/omegause-officeval.md)。

### 场景 B：从需求 Q 与原始数据合成新 Benchmark 与环境（Phase 2 · t > N）
1. 进入 [`builder-kb/_index.md`](./builder-kb/_index.md)，沿 `Task Framing → Env/Runtime → Ground Truth → Difficulty Scaling → Probe Filtering` 五阶段组装造题流水线。
2. 查目标领域标杆与反面案例：[`research/03-benchmark-dianping-audit.md`](./research/03-benchmark-dianping-audit.md)（「Benchmark 大众点评」）。
3. 核心一手源文献速达：[`envopt.md`](./sources/envopt.md)、[`benchharness.md`](./sources/benchharness.md)、[`autobenchmark-meta-ram.md`](./sources/autobenchmark-meta-ram.md)、[`coworkenv.md`](./sources/coworkenv.md)、[`finmathbench.md`](./sources/finmathbench.md)、[`metabench.md`](./sources/metabench.md)。

### 场景 C：设计 AutoBench 底层 Auto-Research 闭环引擎与实验方案
1. 读 [`research/01-auto-research-landscape.md`](./research/01-auto-research-landscape.md)（闭环引擎设计总蓝图）与 [`research/04-open-tensions-and-hypotheses.md`](./research/04-open-tensions-and-hypotheses.md)（5 大跨文献矛盾与 6 条可检验研究假设 `H1–H6`）。
2. 核心一手源文献速达：[`autoautoresearch.md`](./sources/autoautoresearch.md)、[`recursive-automated-ai-research.md`](./sources/recursive-automated-ai-research.md)、[`scientific-taste.md`](./sources/scientific-taste.md)、[`agenticrl-bench.md`](./sources/agenticrl-bench.md)、[`gbench.md`](./sources/gbench.md)。

### 场景 D：合入新调研 PR 后更新知识库（Creator Agent Ingest）
1. 查阅 [`../SCHEMA.md`](../SCHEMA.md) 第 4 节标准 `Ingest` 流程。
2. 生成新 `kb/sources/<slug>.md` 并更新相关 Pattern 的 `sources` 引用。
3. 运行 `python3 scripts/build_index.py --write-sources-index && python3 scripts/lint_kb.py`，向 [`log.md`](./log.md) 追加操作记录。
