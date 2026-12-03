# AGENTS.md — 知识库分级检索与经验回写规范

## 1. 分级检索方式（避免全量读文件）

1. **先看索引**：从 [`INDEX.md`](INDEX.md) 或 [`index.json`](index.json) 起步，按当前任务进入 [`judge-kb/_index.md`](judge-kb/_index.md)（评判/核验/校准）或 [`builder-kb/_index.md`](builder-kb/_index.md)（造题/环境/探针）。
2. **按需读笔记与原文**：根据主题索引挑选最相关的 2–5 篇 `notes/<slug>.md` 阅读，需要细节时再直接追溯对应的原始论文/代码外链或 `Material-Collection/`。
3. **参考已有实战经验**：优先浏览 `judge-kb/experiences/` 与 `builder-kb/experiences/` 中最新日期的经验总结，重点关注其中的 `What Failed` 避坑记录。

---

## 2. 每次造完或评测完一个 Benchmark 后的经验回写

1. **按时间后缀新增经验总结**：
   - 造题与环境合成经验 → 按 [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md) 新增 `builder-kb/experiences/<benchmark-slug>_YYYY-MM-DD.md`（同日多次可用 `_YYYY-MM-DD_HHMM.md`）。
   - 评判、反作弊与校准经验 → 按 [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md) 新增 `judge-kb/experiences/<benchmark-slug>_YYYY-MM-DD.md`。
   - 如实记录本次有效做法与踩坑/失败原因，不虚构未验证的通用结论。
2. **补充新论文笔记（如有新材料）**：
   - 先在 `Material-Collection/` 追加原始链接，再在 `notes/<slug>.md` 新增阅读笔记，按既有 YAML Frontmatter 填好 `judge_dimensions`、`builder_stages`、`relevance_scores` 与 `primary_urls`（无法完整访问的帖子如实标 `evidence_level: partial-access`）。
3. **刷新索引并校验**：
   ```bash
   python3 scripts/build_index.py --write-indexes
   python3 scripts/lint_kb.py
   ```
   `build_index.py` 会自动同步 `index.json`、`notes/_index.md`、`judge-kb/_index.md`、`builder-kb/_index.md`、`experiences/_index.md` 与 `auto-research/_index.md`。
