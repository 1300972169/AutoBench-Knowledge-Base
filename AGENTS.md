# AGENTS.md — 知识库分级检索与经验回写规范

## 1. 自包含双库检索路径

`judge-kb/` 与 `builder-kb/` 彼此完全独立、互不跨库引用，各自内部遵循**主题索引 → 实战总结 / 阅读笔记 → 原始外链**的分级阅读方式：

- **评测 / 核验 / 反作弊 / Judge 校准**：只读取 [`judge-kb/_index.md`](judge-kb/_index.md) → 浏览 `judge-kb/auto-research/` 最新总结 → 按主主题挑选 2–5 篇 `judge-kb/notes/<slug>.md` 精读。
- **造题 / 环境合成 / 难度设计 / 行为探针**：只读取 [`builder-kb/_index.md`](builder-kb/_index.md) → 浏览 `builder-kb/auto-research/` 最新总结 → 按主阶段挑选 2–5 篇 `builder-kb/notes/<slug>.md` 精读。
- 需要跨库程序化筛选时，直接读取 [`index.json`](index.json)。

---

## 2. 每次造完或评测完一个 Benchmark 后的经验回写

1. **按时间后缀新增 Auto-Research / 实战经验总结**：
   - Judge 侧 → 参照 [`judge-kb/auto-research/TEMPLATE.md`](judge-kb/auto-research/TEMPLATE.md) 新建 `judge-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`（同日多次可用 `_YYYY-MM-DD_HHMM.md`）。
   - Builder 侧 → 参照 [`builder-kb/auto-research/TEMPLATE.md`](builder-kb/auto-research/TEMPLATE.md) 新建 `builder-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`。
   - 如实记录本次有效做法与踩坑/失败原因，严禁杜撰未经实验验证的结论。
2. **补充新论文笔记（如有新材料）**：
   - 先在 `Material-Collection/` 追加原始链接，再按需要分别在 `judge-kb/notes/<slug>.md` 与/或 `builder-kb/notes/<slug>.md` 新增视角化阅读笔记（包含完整论文总览 + 对应 KB 借鉴经验），受限帖如实标 `evidence_level: partial-access`。
3. **重编索引并校验**：
   ```bash
   python3 scripts/build_index.py --write-indexes
   python3 scripts/lint_kb.py
   ```
   `lint_kb.py` 会自动验证双库自包含（零跨库引用）、时间后缀命名规范、覆盖率与全部相对链接。
