# AGENTS.md

## 检索方式

- 评测、核验与校准任务：从 [`judge-kb/README.md`](judge-kb/README.md) 进入，先看 `judge-kb/auto-research/` 近期总结，再按主题挑选相关 `judge-kb/notes/` 精读。
- 造题与环境合成任务：从 [`builder-kb/README.md`](builder-kb/README.md) 进入，先看 `builder-kb/auto-research/` 近期总结，再按主题挑选相关 `builder-kb/notes/` 精读。
- 程序化过滤：直接读取 [`index.json`](index.json)。

## 维护流程

### 1. `Material-Collection/` 新增材料后的入库

当 `Material-Collection/` 新增论文、Benchmark、仓库或经验帖后：

1. **判断归属视角**：评估该材料对评价数据集（Judge）、建造数据集（Builder）是否有参考价值；若两侧都有价值，则在两个 KB 下分别建笔记，若只对一侧有用，则只放对应一侧。
2. **撰写视角化阅读笔记**：
   - Judge 侧放 `judge-kb/notes/<slug>.md`：包含完整的论文/工作总览 + 评测与验证机制 + 对评价数据集的借鉴经验 + 原始资料链接（回链 `../../Material-Collection/<方向>.md`）。
   - Builder 侧放 `builder-kb/notes/<slug>.md`：包含完整的论文/工作总览 + 任务/环境与数据构造机制 + 对建造数据集的借鉴经验 + 原始资料链接（回链 `../../Material-Collection/<方向>.md`）。
   - YAML Frontmatter 中填好 `id`、`source_id`、`title`、`short_name`、`one_liner`（简短一句，30–45 字）、`primary_topic`（或 `primary_dimension` / `primary_stage`，可按需要新建主题名）与 `primary_urls`。
3. **保持双库独立**：`judge-kb/` 与 `builder-kb/` 之间不互相做相对路径引用。
4. **刷新索引并校验**：运行下方脚本更新全部 `README.md` 与 `index.json`。

### 2. 完成一次 Benchmark 构造或评测后的经验沉淀

每次构建完一个新 Benchmark 或完成评测校准后，按日期后缀追加总结文档：

- Judge 侧：`judge-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`（模板见 [`judge-kb/auto-research/TEMPLATE.md`](judge-kb/auto-research/TEMPLATE.md)）
- Builder 侧：`builder-kb/auto-research/<benchmark-slug>_YYYY-MM-DD.md`（模板见 [`builder-kb/auto-research/TEMPLATE.md`](builder-kb/auto-research/TEMPLATE.md)）
- 同日多次提交可加时分后缀 `_YYYY-MM-DD_HHMM.md`，如实记录有效做法与失败踩坑。

### 3. 索引同步与检查

所有改动提交前执行：

```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```
