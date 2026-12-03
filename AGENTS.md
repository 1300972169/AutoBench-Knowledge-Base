# AGENTS.md — 知识库分级检索与经验回写说明

## 1. 自包含双库检索路径

`judge-kb/` 与 `builder-kb/` 彼此独立、互不跨库引用，各自内部遵循**主题索引 → 实战总结 / 阅读笔记 → 原始外链**的分级阅读方式：

- **评测 / 核验 / 反作弊 / Judge 校准**：读取 [`judge-kb/_index.md`](judge-kb/_index.md) → 浏览 `judge-kb/auto-research/` 最新总结 → 按需挑选相关 `judge-kb/notes/<slug>.md` 精读。
- **造题 / 环境合成 / 难度设计 / 行为探针**：读取 [`builder-kb/_index.md`](builder-kb/_index.md) → 浏览 `builder-kb/auto-research/` 最新总结 → 按需挑选相关 `builder-kb/notes/<slug>.md` 精读。
- 需要程序化检索时，直接读取 [`index.json`](index.json)。

---

## 2. 每次造完或评测完一个 Benchmark 后的经验回写

1. **按时间后缀新增 Auto-Research / 实战经验总结**：
   - Judge 侧 → 参照 [`judge-kb/auto-research/TEMPLATE.md`](judge-kb/auto-research/TEMPLATE.md) 新建 `judge-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`（同日多次可用 `_YYYY-MM-DD_HHMM.md`）。
   - Builder 侧 → 参照 [`builder-kb/auto-research/TEMPLATE.md`](builder-kb/auto-research/TEMPLATE.md) 新建 `builder-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`。
   - 如实记录本次有效做法与踩坑/失败原因。
2. **补充新论文笔记（主题完全开放，可自由新增）**：
   - 在 `Material-Collection/` 追加原始链接，并按需在 `judge-kb/notes/<slug>.md` 与/或 `builder-kb/notes/<slug>.md` 新增视角化阅读笔记（完整论文总览 + 对应 KB 借鉴经验）。
   - 笔记中的主题字段（`primary_dimension` / `primary_stage` 及标签列表）不做封闭枚举限制，可根据新方向自由命名。
3. **重编索引并校验**：
   ```bash
   python3 scripts/build_index.py --write-indexes
   python3 scripts/lint_kb.py
   ```
