# AutoBench Knowledge Base Evolution Log

> 追加式时间线日志（遵循 Karpathy `LLM Wiki` 的 `log.md` 约定）。每条记录统一使用 `## [YYYY-MM-DD] <op> | <title>` 前缀，便于 Agent 通过 `grep "^## \[" kb/log.md` 快速回溯近期演化与失败回滚诊断。

---

## [2026-12-03] architecture | 初始化分层动态双知识库骨架（v1.0）
- **Branch**: `feat/layered-dual-kb-architecture`
- **Design Basis**: 综合 Karpathy `LLM Wiki`（不可变原始层 + 编译知识层 + Schema/Index/Log + Lint）、Karpathy `autoresearch`（Git 演化记忆 + 棘轮机制）、Capacities 对象化图谱（四类强类型 Object Frontmatter + 显式引用）与渐进式披露（L0 → L1 → L2 → L3）。
- **Artifacts Created**:
  - L0 契约：`AGENTS.md`、`SCHEMA.md`、`README.md`
  - L1 导航：`kb/INDEX.md`、`kb/log.md`、`kb/index.json`（自动编译）
  - 确定性工具：`scripts/build_index.py`、`scripts/lint_kb.py`
  - 保留 `Benchmark-Collection/` 原样作为 L3 不可变人类 PR 收集层，确保团队后续 PR 零破坏兼容。

## [2026-12-03] ingest | 全量精读并编译第一阶段全部 36 项独立工作（SourceCard × 36）
- **Execution**: 派出 6 个并行 `paper-researcher` sub-agent，逐篇精读 `Benchmark-Collection/` 中去重后的全部 36 项工作（41 行跨类记录）。
- **Coverage & Evidence**:
  - `verified-primary`: **33 篇**（基于 arXiv/ACL/NeurIPS 全文、官方 GitHub 仓库源码与技术文档一手核验）
  - `partial-access`: **3 篇**（`src-terminal-bench-trajectory-guide`、`src-data-taste-datumwell`、`src-recipe-runtime-env-synthesis`，原社媒链接受登录墙或 404 限制，已严守零杜撰原则标注边界）
- **Notable Source Correction**: 核实 `metabench` 在原始表中所列仓库链接失效（404/401），已在 `kb/sources/metabench.md` 中勘误并指向官方有效仓库 `adkipnis/metabench` 与数据集 `HCAI/metabench`。

## [2026-12-03] synthesize | 提炼双知识库初始原子模式与初步 Auto-Research 综合报告
- **Execution**: 派出 3 个并行 `kb-synthesizer` sub-agent，基于全部 36 份 `SourceCard` 同步完成：
  - **`kb/judge-kb/`**：按 AutoBench 四维判准（`question` / `rubric` / `solvability` / `rule-based-quality`）+ `calibration` 提炼 **12 条带初始先验权重的 `JudgePattern`** 及 `_index.md`。
  - **`kb/builder-kb/`**：按五阶段合成生命周期（`task-framing` / `env-runtime` / `ground-truth` / `difficulty-scaling` / `probe-filtering`）提炼 **12 条带初始先验权重的 `BuilderPattern`** 及 `_index.md`。
  - **`kb/research/`**：沉淀 **4 篇跨文献初步 Auto-Research 报告**（`01-auto-research-landscape.md`、`02-judge-vs-builder-taxonomy.md`、`03-benchmark-dianping-audit.md` 首版「Benchmark 大众点评」、`04-open-tensions-and-hypotheses.md` 5 大矛盾与 6 条假设 `H1–H6`）及 `_index.md`。

## [2026-12-03] lint | 首轮全库确定性体检通过（0 Errors, 0 Warnings）
- **Command**: `python3 scripts/build_index.py --write-sources-index && python3 scripts/lint_kb.py`
- **Result**:
  - `SourceCards`: **36 / 36**（100% 覆盖 `Benchmark-Collection/` 去重唯一条目）
  - `JudgePatterns`: **12 / 12**（覆盖 5 维，零孤立文件，反向溯源 34/36 篇一手实证文献）
  - `BuilderPatterns`: **12 / 12**（覆盖 5 阶段，零孤立文件，全量覆盖 36 篇文献并透明标注 3 篇 `partial-access`）
  - `ResearchSyntheses`: **4 / 4**（全量覆盖 36 篇文献与 22 套垂域基准）
  - **Errors: 0 | Warnings: 0**；全部相对 Markdown 链接、YAML 枚举、跨库 Pattern 引用与 `kb/index.json` 同步性 100% 通过。
  - `Benchmark-Collection/` 原始层零改动，向后兼容团队既有 PR 工作流。
