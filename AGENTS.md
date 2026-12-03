# AGENTS.md

## 检索方式

- 评测与校准任务：从 [`judge-kb/_index.md`](judge-kb/_index.md) 进入，先看 `judge-kb/auto-research/` 近期总结，再按主题挑几篇 `judge-kb/notes/` 精读。
- 造题与环境合成任务：从 [`builder-kb/_index.md`](builder-kb/_index.md) 进入，先看 `builder-kb/auto-research/` 近期总结，再按主题挑几篇 `builder-kb/notes/` 精读。
- 程序化过滤：直接读取 [`index.json`](index.json)。

## 写入规范

1. **追加实战总结**：每次造完或评完一个 Benchmark，在 `judge-kb/auto-research/` 或 `builder-kb/auto-research/` 新建 `<name>_YYYY-MM-DD.md`（同日多次用 `_YYYY-MM-DD_HHMM.md`），模板见目录内 `TEMPLATE.md`。
2. **新增阅读笔记**：在 `Material-Collection/` 补上原始链接，再在对应 KB 的 `notes/` 下写笔记；YAML 中的主题名可按需自由新建。
3. **保持独立**：`judge-kb/` 与 `builder-kb/` 之间不互相做相对路径引用。
4. **同步与检查**：提交前运行：

```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```
