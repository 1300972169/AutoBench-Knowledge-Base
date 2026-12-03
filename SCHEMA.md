# SCHEMA.md — AutoBench Dual Knowledge Base Specification

本规范定义了 `AutoBench-Knowledge-Base` 的分层结构、对象类型（Object Types）、YAML Frontmatter 协议、`Judge KB` 与 `Builder KB` 的切分边界，以及面向 Auto-Research 流程的标准操作（Ingest / Query / Synthesize / Evolve / Lint）。

本架构综合吸收了四类最佳实践：
1. **Karpathy LLM Wiki 模式**：区分不可变原始层（`Benchmark-Collection/`）、Agent 编译维护层（`kb/`）与操作契约层（`AGENTS.md` + `SCHEMA.md`），辅以 `INDEX.md`、`log.md` 与定期 `Lint`，让知识跨会话复利增长而不是每次 RAG 重新拼凑。
2. **Karpathy `autoresearch` 演进范式**：以 Git 历史和结构化日志作为研究记忆，用客观指标 / 人工偏序作为棘轮（Ratchet）决定保留或回滚知识更新。
3. **Capacities 对象化图谱模式**：每篇知识文档都是带强类型 YAML 属性的显式 Object（`SourceCard` / `JudgePattern` / `BuilderPattern` / `ResearchSynthesis`），通过可校验相对链接构成知识图谱。
4. **AutoBench 双知识库 + 渐进式披露（L0 → L1 → L2 → L3）**：严格分离评价知识（`Judge KB`）与造题知识（`Builder KB`），支持按角色、维度、阶段与权重按需加载，避免上下文污染。

---

## 1. 四层架构（Progressive Disclosure Hierarchy）

| 层级 | 路径 | 面向读者 | 职责与 Token 策略 |
| :---: | :--- | :--- | :--- |
| **L0 契约层** | `AGENTS.md`, `SCHEMA.md` | 所有 Agent 启动必读 | 定义路由规则、读写权限、对象 Schema 与操作协议（极低 Token 开销）。 |
| **L1 索引层** | `kb/INDEX.md`, `kb/index.json`, `kb/*/_index.md`, `kb/log.md` | 检索与规划阶段的 Agent | 提供全库目录、一行摘要、维度/阶段矩阵与机器可查 JSON，决定下一步只读哪些 L2 文件。 |
| **L2 编译层** | `kb/sources/`, `kb/judge-kb/`, `kb/builder-kb/`, `kb/research/` | 按需精读的 Agent | 沉淀结构化论文卡片、原子级 Judge/Builder 方法论（含动态 `weight`）与跨论文 Auto-Research 综合报告。 |
| **L3 原始层** | `Benchmark-Collection/` | 人类贡献者 & Creator Agent | 不可变的人类 PR 调研收集表（Source of Truth）；继续承接团队各方向 PR，不破坏既有路径。 |

---

## 2. `Judge KB` 与 `Builder KB` 的严格边界

在 AutoBench 的两阶段数据飞轮中，`Judge KB` 会在前 $N=3$ 轮校准后**冻结**，随后全自动迭代 `Builder KB` 与 `Builder Agent System`。因此必须从知识入库起就清晰拆分两类知识，避免评判标准与造题技巧混杂导致“既当裁判又当选手”的闭环失真。

### 2.1 `kb/judge-kb/`（评价、核验与校准知识库）
回答的核心问题：**“如何判断一个 Benchmark、一道题或一个判分器本身是否好、是否对齐人类偏好、是否可解且防作弊？”**

按 AutoBench 四维评价体系 + 校准元方法拆为 5 个子目录：

| 目录 | 对应维度 (`dimension`) | 核心涵盖内容 |
| :--- | :--- | :--- |
| `01-question-alignment/` | `question` ($s^{(1)}$ · Direction) | 题目是否源自真实业务痛点与高频工作流、避免玩具题/脱离场景、跨领域任务真实性判准。 |
| `02-rubric-design/` | `rubric` ($s^{(2)}$ · Direction) | 原子级 Checklist / Rubric 拆解、加权评分（工时/价值加权）、开放域与交付物评审规范、防套话/格式偏置。 |
| `03-solvability-verification/` | `solvability` ($s^{(3)}$ · Quality) | 题干信息完备性检查、歧义排查、标准答案正确性与推理链路可复现性核验。 |
| `04-rule-based-quality-and-antihack/` | `rule-based-quality` ($s^{(4)}$ · Quality) | 评测代码正确性、容器/ENV 信息泄漏排查（Git 历史/日志/环境变量）、计时隔离、Reward Hacking 自动化审计。 |
| `05-judge-calibration-and-meta-eval/` | `calibration` (Meta) | 人类偏序对齐校准、分歧驱动主动偏好采样（如 `EvalOpt`）、`CHECK`/`CONFIRM` 双验证与回滚保诊断、Judge 一致率度量。 |

### 2.2 `kb/builder-kb/`（造题、环境与数据合成知识库）
回答的核心问题：**“给定需求 $Q$ 与原始数据 $D_{\text{raw}}$，如何构造高质量、高区分度、可执行、难被捷径破解的题目、环境与参考解？”**

按 Benchmark 生产生命周期拆为 5 个子目录：

| 目录 | 对应阶段 (`stage`) | 核心涵盖内容 |
| :--- | :--- | :--- |
| `01-task-and-spec-framing/` | `task-framing` | 从真实 Agent 轨迹/生产工单/专业流程提炼高价值任务、需求规格（Spec）建模、多轮协作与动态干扰注入。 |
| `02-environment-and-runtime-synthesis/` | `env-runtime` | `World → Scene → Task` 单一真值源派生、`Recipe + Runtime` 环境合成、Harbor/Docker/OCI 标准化容器封装。 |
| `03-ground-truth-and-cross-verification/` | `ground-truth` | 多路数据源交叉核验与信息差设题、先验规则反向设题、公式/程序化可计算参考解生成、状态优先 Checker 同步派生。 |
| `04-difficulty-and-saturation-breaking/` | `difficulty-scaling` | 预算差与高优化空间任务（如 Speed-of-Light 连续加速比）、饱和主指标转测效率/轮数/Token、稀有高价值稀疏子集构建。 |
| `05-behavior-probe-and-filtering/` | `probe-filtering` | 白盒正负例契约测试（`validation_cases`）、多强弱基线行为探针（Behavior Probe）剔除全对/全错/不可解废题、分布与方差控制。 |

### 2.3 跨界内容归属原则
- 一篇论文往往**同时贡献** Judge 与 Builder 资产（例如 `EnvOpt` 的状态优先 Checker 与白盒契约测试进入 `Judge KB`，其 `World→Scene→Task` 派生与行为探针闭环进入 `Builder KB`）。
- 归属规则：**源论文只保留一份规范 `SourceCard`（在 `kb/sources/`）**，再分别将可复用模式拆解沉淀到 `kb/judge-kb/` 与 `kb/builder-kb/` 的原子卡片中，并通过 `sources` 字段双向溯源。
- 关于 **Auto-Research 闭环框架本身**（如搜索策略、科学品味学习、双库耦合博弈、跨 Benchmark 横向评级“大众点评”），统一沉淀到 `kb/research/`。

---

## 3. 四类对象 Schema（YAML Frontmatter 规范）

所有 `kb/` 下的 L2 文档必须包含合法的 YAML Frontmatter，由 `scripts/lint_kb.py` 自动校验并由 `scripts/build_index.py` 编译到 `kb/index.json`。

### 3.1 `SourceCard`（`kb/sources/<slug>.md`）
```yaml
---
object_type: SourceCard
id: src-<slug>
title: "完整标题"
short_name: "简短常用名"
year: 2026
authors_or_org: "主要团队或作者"
source_type: benchmark | auto-benchmark | auto-research | data-env-synthesis | framework | essay
domains:
  - finance | code | cowork | office | long-horizon | infra | retrieval | auto-research | multimodal | general
raw_categories:
  - "01-财务-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question | rubric | solvability | rule-based-quality | calibration
builder_stages:
  - task-framing | env-runtime | ground-truth | difficulty-scaling | probe-filtering
relevance_scores:
  judge: 1-5
  builder: 1-5
  autoresearch: 1-5
verification_paradigm: deterministic-code | execution-sandbox | hybrid-rule-plus-rubric | llm-judge | preference-evolution | theoretical
evidence_level: verified-primary | verified-secondary | partial-access
primary_urls:
  paper: ""
  code: ""
  blog: ""
  dataset: ""
  social: ""
one_liner: "一句话高密度摘要（供 Agent 在 L1 索引快速判断是否钻取阅读）"
status: active
ingested_at: "2026-12-03"
---
```

### 3.2 `JudgePattern`（`kb/judge-kb/<pillar>/<slug>.md`）
```yaml
---
object_type: JudgePattern
id: jkb-<slug>
title: "可执行的评判/校准模式名称"
dimension: question | rubric | solvability | rule-based-quality | calibration
priority: P0 | P1 | P2
weight: 0.85            # 初始先验权重 [0.0, 1.0]，供 Editor Agent 在校准期动态调整
confidence: high | medium | exploratory
status: active          # active | frozen | experimental | deprecated
applicable_domains:
  - general
trigger_conditions:
  - "触发加载本条判准的明确条件"
sources:
  - src-evalopt
related_builder_patterns:
  - bkb-single-source-of-truth-derivation
last_updated: "2026-12-03"
---
```

### 3.3 `BuilderPattern`（`kb/builder-kb/<stage>/<slug>.md`）
```yaml
---
object_type: BuilderPattern
id: bkb-<slug>
title: "可执行的造题/环境合成模式名称"
stage: task-framing | env-runtime | ground-truth | difficulty-scaling | probe-filtering
priority: P0 | P1 | P2
weight: 0.85            # 初始先验权重 [0.0, 1.0]，供 Editor Agent 在生产期动态调整
confidence: high | medium | exploratory
status: active          # active | experimental | deprecated
applicable_domains:
  - general
trigger_conditions:
  - "触发加载本条配方的明确条件"
sources:
  - src-envopt
related_judge_patterns:
  - jkb-whitebox-contract-and-antihack-audit
last_updated: "2026-12-03"
---
```

### 3.4 `ResearchSynthesis`（`kb/research/<slug>.md`）
```yaml
---
object_type: ResearchSynthesis
id: res-<slug>
title: "综合研究报告标题"
research_type: landscape | taxonomy | benchmark-audit | hypotheses
kb_target:
  - judge
  - builder
  - meta
sources_covered: 36
status: active
last_updated: "2026-12-03"
---
```

---

## 4. 标准工作流（Karpathy Operations × AutoBench Flywheel）

1. **`Ingest`（新文献入库 — `Creator Agent`）**
   - 当 `Benchmark-Collection/` 合并新 PR 后，识别尚未生成 `SourceCard` 的新工作。
   - 优先抓取并精读原始论文（arXiv/ACL/NeurIPS）、官方 GitHub README/文档或博客，生成 `kb/sources/<slug>.md`。
   - 抽取其中对 `Judge KB` 与 `Builder KB` 的增量启示，更新或新增对应 Pattern 卡片的 `sources` 列表与实证段落。
   - 运行 `python3 scripts/build_index.py && python3 scripts/lint_kb.py`，向 `kb/log.md` 追加 `## [YYYY-MM-DD] ingest | ...` 记录。
2. **`Query & Synthesize`（研究提问与复利沉淀 — `Auto-Research`）**
   - 严禁绕过索引全量扫描。先读 `kb/INDEX.md` / `kb/index.json` 与子目录 `_index.md`，再按需精读 L2 卡片。
   - 高价值的横向对比、矛盾发现或新架构设计，必须反写沉淀至 `kb/research/`，而非停留在临时对话中。
3. **`Evolve`（飞轮演化 — `Editor Agent`）**
   - **Judge 校准阶段（$1 < t \le N$）**：根据人工各维度偏序真值与 `Judge Agent` 预测偏差，调整 `kb/judge-kb/` 中的检查项与 `weight`；若某次修改未提升人类偏序一致率而回滚，需将失败诊断写入卡片的「演化与校准笔记」避免重复试错；校准收敛后将所有 `JudgePattern` 的 `status` 置为 `frozen`。
   - **Benchmark 生产阶段（$t > N$）**：在 `Judge KB` 冻结前提下，根据 `Judge` 多维评分/报告与 `Builder` 运行 Trace，把跨任务长期通用经验写回 `kb/builder-kb/`（调整配方与 `weight`），把当前任务短期调整直接作用于 `Builder Agent System` 的提示词与上下文。
4. **`Lint`（知识库体检 — 自动化 + 周期性 Agent 审计）**
   - **确定性体检**：执行 `python3 scripts/lint_kb.py`，校验 Frontmatter 完整性、枚举值合法性、所有相对链接可达性、`sources` ID 存在性、`Benchmark-Collection/` 覆盖率与孤立文件检测。
   - **语义体检**：由 Agent 周期性检查矛盾观点、过期权重、低证据支撑条目与值得新立项的研究假设，结果记录到 `kb/log.md` 与 `kb/research/04-open-tensions-and-hypotheses.md`。
