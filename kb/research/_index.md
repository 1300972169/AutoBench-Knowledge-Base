# Research Synthesis Index（Auto-Research 初步综合研究层 · Layer 1）

> **给 Agent 与研究者的导航说明**：本目录沉淀基于全部 **36 篇一手 `SourceCard`** 编译而成的 4 篇跨文献 Auto-Research 综合报告（`ResearchSynthesis`）。遵循 L0 → L1 → L2 渐进式披露原则，请先依据下方「何时加载（When-to-Read）」与核心结论按需钻取目标报告，切忌盲目全量加载原始文献。

- **已编译报告总数**：**4 篇**（全部覆盖 `sources_covered: 36`，最后更新 `2026-12-03`）
- **关联索引**：[`kb/INDEX.md`](../INDEX.md) · [`kb/judge-kb/_index.md`](../judge-kb/_index.md) · [`kb/builder-kb/_index.md`](../builder-kb/_index.md) · [`kb/sources/_index.md`](../sources/_index.md)

---

## 一、四篇综合报告总览与按需触发路由

| 编号与报告入口 | `id` / `research_type` | 核心定位与执行要点（Executive Takeaway） | 何时必须加载（When-to-Read Triggers） |
| :--- | :--- | :--- | :--- |
| **01 · [Auto-Research 与闭环自演化前沿综述](./01-auto-research-landscape.md)** | `res-auto-research-landscape`<br>`landscape` | 梳理四大闭环范式与六大失效陷阱（91% 自我验收盲区、67.44% 空壳测试、97.79%–100% 继承配方混淆、AHE 25.8% 崩溃），提出 AutoBench 共享核心引擎与四智能体的 **7 项可执行架构决策**（认识论记忆、`CHECK_IMPL`/`CHECK_EFF` 双分离、缺陷路由、双哈希防漂移、OOD 分层护栏）与 8 项启动体检表。 | 设计或改造 `AutoBench` 底层闭环引擎、`Editor Agent` 演进棘轮、失败回滚诊断协议或跨轮记忆管理时。 |
| **02 · [Judge KB vs. Builder KB 双知识库切分范式](./02-judge-vs-builder-taxonomy.md)** | `res-judge-vs-builder-taxonomy`<br>`taxonomy` | 以四大硬实证（`Soft-SVeRL` Always-Yes 暴跌 18.8 pp、`EnvAudit` 61.9% 坏增强测试、`EvoCowork` 白盒与人类排序倒挂、`Recursive`/`SOL-ExecBench` 14.5% 作弊）证明双库隔离与非对称冻结的必然性；给出**全量 36 篇文献归属矩阵**、Phase-1/Phase-2 数据流契约及 **12×12 `JudgePattern`×`BuilderPattern` 攻防配对全图**。 | 排查“既当裁判又当选手”污染风险、配置 Phase-1 冻结与 Phase-2 读写边界、检索某篇源文献归属或查询双库模式配对关系时。 |
| **03 · [首版「Benchmark 大众点评」跨领域质量审计](./03-benchmark-dianping-audit.md)** | `res-benchmark-dianping-audit`<br>`benchmark-audit` | 按 AutoBench 四维（$s^{(1)}\text{–}s^{(4)}$）+ 验证范式 + Harbor 就绪度 + 反作弊强度 + 饱和风险，系统横评 **6 大领域 22 套垂域基准**；提炼各领域“最值得抄”与“千万别踩的坑”，直接给出面向 Phase-2 目标方向（**Infra、表格问答/Office-Excel、写作风格/开放域、Finance、Retrieval**）的实战建库组装配方。 | `Builder Agent` 启动新领域造题选型、`Judge Agent` 设定某垂域基线标尺，或人类团队评审外部/内部 Benchmark 质量时。 |
| **04 · [跨文献五大深层矛盾与 Auto-Research 核心假设（H1–H6）](./04-open-tensions-and-hypotheses.md)** | `res-open-tensions-and-hypotheses`<br>`hypotheses` | 提炼 36 篇文献间的 **5 组未收敛张力**（白盒 vs 人类倒挂、静态冻结 vs 协同反作弊、职场真实模糊 vs 清晰可验、域内提分 vs OOD 崩塌、构造成本 vs 统计区分度），据此制定 **6 条带对照实验、量化指标与明确证伪标准的假设 `H1–H6`** 及 Phase 2–3 优先级路线图。 | 规划 AutoBench Phase 2/3 核心消融实验、立项下一代 Auto-Research 科研子课题或执行周期性知识库语义 `Lint` 时。 |

---

## 二、按 Agent 角色快速阅读路径

- **`Editor Agent` / 引擎开发者**：`01`（闭环架构与路由表） → `02`（双库读写权限与交接契约） → `04`（`H1`/`H2`/`H4`/`H5` 实验护栏）。
- **`Builder Agent`（Phase-2 生产新基准）**：`03`（先查目标领域的“大众点评”与实战组装配方） → [`../builder-kb/_index.md`](../builder-kb/_index.md) → `02`（核对输出契约 `BenchmarkRecipeBundle`）。
- **`Judge Agent`（Phase-1 校准与审计）**：`02`（双库边界与 `MultiDimJudgeReport` 契约） → [`../judge-kb/_index.md`](../judge-kb/_index.md) → `03`（核对各领域已知作弊漏洞与标杆判分协议）。
- **`Auto-Research` / 人类架构师**：`04`（直击五大矛盾与 `H1–H6` 优先级矩阵） → `01` → `03` → `02`。
