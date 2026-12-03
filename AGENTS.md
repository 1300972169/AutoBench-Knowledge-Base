# AGENTS.md — 知识库检索与维护操作指南

> 本文件供自动化流程按需检索与持续沉淀经验使用。读取时遵循**由浅入深（`INDEX.md` / `index.json` → 各层 `_index.md` → 具体文档）**，避免一次性全量加载 `notes/` 下的全部文件。

---

## 1. 三级存储定位与读写边界

| 层级 | 目录 | 读写约定 |
| :--- | :--- | :--- |
| **L1 原始材料层** | `Material-Collection/` | 原始链接收集表；新增文献链接可通过 PR 追加行，不覆写已有条目。 |
| **L2 阅读笔记层** | `notes/` | 每项原始材料对应 1 篇结构化阅读笔记（`<slug>.md`），溯源 `Material-Collection/` 与原始外链。 |
| **L3 可编辑知识与经验层** | `judge-kb/`、`builder-kb/`、`research/` | **核心可编辑区**：`core/` 存放跨任务复用的方法与判准；`experiences/` 存放每次构建/评测 Benchmark 后追加的带时间后缀经验总结。 |

---

## 2. 按任务快速路由

- **做评测 / 设计判分器 / 排查作弊与校准**：先读 [`judge-kb/_index.md`](judge-kb/_index.md) → 按需打开 `judge-kb/core/` 对应维度卡片与 `judge-kb/experiences/` 近期实战总结。
- **做造题 / 环境合成 / 行为探针与筛选**：先读 [`builder-kb/_index.md`](builder-kb/_index.md) → 按需打开 `builder-kb/core/` 对应阶段卡片与 `builder-kb/experiences/` 近期实战总结。
- **查找某领域标杆基准或跨文献结论**：先读 [`research/_index.md`](research/_index.md) 或按领域过滤 [`index.json`](index.json) 后再读对应 `notes/<slug>.md`。

---

## 3. 每次造完 Benchmark 后的经验回写流程

每次完成一个新 Benchmark 的构造、评测或校准后，按以下 4 步将经验沉淀回仓库：

1. **撰写带时间后缀的经验总结**（必填）：
   - 造题与环境合成经验 → 参照 [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md) 新建 `builder-kb/experiences/<benchmark-slug>_YYYY-MM-DD.md`（同日多次提交可用 `_YYYY-MM-DD_HHMM.md`）。
   - 判分、防作弊与校准经验 → 参照 [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md) 新建 `judge-kb/experiences/<benchmark-slug>_YYYY-MM-DD.md`。
   - 必须如实记录**有效做法（What Worked）**与**失败踩坑/回滚原因（What Failed）**，避免后续重复试错。
2. **按需更新 `core/`**（仅限跨任务通用结论）：若某条经验在多个 Benchmark 反复成立，可修订 `judge-kb/core/` 或 `builder-kb/core/` 对应卡片的正文与权重；仅属单次业务特例的内容留在 `experiences/` 中即可，不要污染 `core/`。
3. **禁止盲目编造**：任何引用的外部论文/帖子如存在访问受限情况，如实标注 `evidence_level: partial-access`，严禁杜撰数据。
4. **重编索引并校验**：提交前必须执行并通过：
   ```bash
   python3 scripts/build_index.py --write-indexes
   python3 scripts/lint_kb.py
   ```
