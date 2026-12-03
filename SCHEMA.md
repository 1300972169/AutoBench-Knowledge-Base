# SCHEMA.md — AutoBench Knowledge Base Specification

本规范定义 `AutoBench-Knowledge-Base` 的三级存储结构、`Judge KB` 与 `Builder KB` 的内容切分、五类知识对象的 YAML Frontmatter 字段以及经验总结的时间后缀命名约定。

---

## 1. 三级存储架构

| 层级 | 目录 | 职责说明 |
| :---: | :--- | :--- |
| **L1 原始材料层** | `Material-Collection/` | 22 个方向的原始调研表格，统一汇集 Benchmark、论文、开源仓库、技术博客、Twitter/X 与小红书等原始链接。 |
| **L2 阅读笔记层** | `notes/` | 每项去重独立工作对应一份结构化阅读笔记（`ReadingNote`），提供高密度摘要及对 `Judge KB` / `Builder KB` 的定向拆解。 |
| **L3 可编辑经验与方法层** | `judge-kb/`、`builder-kb/`、`research/` | 沉淀可复用的核心专题（`core/`）、每次造完 Benchmark 后追加的时间后缀实战总结（`experiences/`），以及跨文献综合研究报告（`research/`）。 |

---

## 2. `Judge KB` 与 `Builder KB` 的切分边界

### 2.1 `judge-kb/`（评判、核验与校准知识库）
聚焦**“如何判断一个 Benchmark、一道题或一个判分器本身是否好、是否对齐人类偏好、是否可解且防作弊”**：
- `core/01-question-alignment/`（`dimension: question`）：题目真实性、工作流溯源与反提示泄漏
- `core/02-rubric-design/`（`dimension: rubric`）：原子 Checklist、硬熔断、返工负权与混合判分路由
- `core/03-solvability-verification/`（`dimension: solvability`）：参考解门禁、证据闭环与等价解防误杀
- `core/04-rule-based-quality-and-antihack/`（`dimension: rule-based-quality`）：白盒契约/变异测试、沙箱物理隔离、硬件反作弊与防漂移
- `core/05-judge-calibration-and-meta-eval/`（`dimension: calibration`）：人类偏序校准、分歧采样、隔离冻结与去偏控制
- `experiences/`：按时间后缀持续追加的评测与校准实战经验总结（`<topic-or-benchmark>_YYYY-MM-DD.md`）

### 2.2 `builder-kb/`（造题、环境与数据合成知识库）
聚焦**“给定需求与原始数据，如何构造高保真、可执行、高区分度、低废题率的题目、环境与参考解”**：
- `core/01-task-and-spec-framing/`（`stage: task-framing`）：轨迹挖矿切片、构念蓝图与 Grounding、结构化执行状态机
- `core/02-environment-and-runtime-synthesis/`（`stage: env-runtime`）：单一真值源派生、Recipe+Runtime 容器封装、上下文隔离与静态快照
- `core/03-ground-truth-and-cross-verification/`（`stage: ground-truth`）：程序/公式 Oracle 逆向设题、多源信息差与交叉池化核验
- `core/04-difficulty-and-saturation-breaking/`（`stage: difficulty-scaling`）：连续物理上界与预算差、旧基准重铸与效率指标加压
- `core/05-behavior-probe-and-filtering/`（`stage: probe-filtering`）：多模型行为探针分桶、IRT 稀疏精选与 Held-Out 防过拟合
- `experiences/`：每次构造完一个 Benchmark 后追加的实战经验总结（`<benchmark-slug>_YYYY-MM-DD.md`）

---

## 3. 五类对象 YAML Frontmatter 规范

### 3.1 `ReadingNote`（`notes/<slug>.md`）
```yaml
---
object_type: ReadingNote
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
one_liner: "一句话高密度摘要"
status: active
ingested_at: "2026-12-03"
---
```

### 3.2 `JudgePattern`（`judge-kb/core/<dimension>/<slug>.md`）
```yaml
---
object_type: JudgePattern
id: jkb-<slug>
title: "评判或校准模式名称"
dimension: question | rubric | solvability | rule-based-quality | calibration
priority: P0 | P1 | P2
weight: 0.90            # [0.0, 1.0]
confidence: high | medium | exploratory
status: active          # active | frozen | experimental | deprecated
applicable_domains:
  - general
trigger_conditions:
  - "适用触发条件"
sources:
  - src-evalopt
related_builder_patterns:
  - bkb-single-source-of-truth-world-scene-task
last_updated: "2026-12-03"
---
```

### 3.3 `BuilderPattern`（`builder-kb/core/<stage>/<slug>.md`）
```yaml
---
object_type: BuilderPattern
id: bkb-<slug>
title: "造题或环境合成模式名称"
stage: task-framing | env-runtime | ground-truth | difficulty-scaling | probe-filtering
priority: P0 | P1 | P2
weight: 0.90            # [0.0, 1.0]
confidence: high | medium | exploratory
status: active
applicable_domains:
  - general
trigger_conditions:
  - "适用触发条件"
sources:
  - src-envopt
related_judge_patterns:
  - jkb-whitebox-contract-and-mutation-audit
last_updated: "2026-12-03"
---
```

### 3.4 `ExperienceSummary`（`{judge-kb,builder-kb}/experiences/<name>_YYYY-MM-DD.md`）
- **命名规则**：必须以日期作为文件名后缀，匹配 `^[a-z0-9-]+_\d{4}-\d{2}-\d{2}(_\d{4})?\.md$`（由 `scripts/lint_kb.py` 强制校验）。
```yaml
---
object_type: ExperienceSummary
id: exp-<judge|builder>-<slug>-YYYY-MM-DD
kb_type: judge | builder
title: "经验总结标题"
benchmark_or_topic: "<benchmark-slug>"
date: "YYYY-MM-DD"
domains:
  - general
related_patterns:
  - jkb-...   # 或 bkb-...
sources:
  - src-...
status: active
---
```

### 3.5 `ResearchSynthesis`（`research/<topic>_YYYY-MM-DD.md`）
- **命名规则**：同样以日期作为文件名后缀（`<topic>_YYYY-MM-DD.md`）。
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

## 4. 校验与索引同步

所有新增或修改提交前，运行：
```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```
`lint_kb.py` 会自动检查 YAML 合法性、枚举值、ID 唯一性、跨文档引用存在性、`experiences/` 与 `research/` 的时间后缀命名规范、全库相对链接可达性、孤立文件以及 `Material-Collection/` 的覆盖率。
