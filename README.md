# AutoBench Knowledge Base

`AutoBench-Knowledge-Base` 是 **AutoBench（A System for Synthesizing High-Quality Benchmarks）** 的分级知识库，按**分主题索引与实战经验总结（L3）→ 逐篇阅读笔记（L2）→ 原始材料链接（L1）**三层结构组织，并区分 `Judge KB` 与 `Builder KB`。

## 目录功能

| 层级 | 目录 | 功能说明 |
| :---: | :--- | :--- |
| **第 3 层 · 分级索引与经验库** | [`judge-kb/`](./judge-kb/_index.md) | **Judge 知识库**：按 5 个评判主题直接索引到对应阅读笔记与原始链接，并在 `experiences/` 下按时间后缀持续追加评测/校准实战总结。 |
| | [`builder-kb/`](./builder-kb/_index.md) | **Builder 知识库**：按 5 个造题阶段直接索引到对应阅读笔记与原始链接，并在 `experiences/` 下按时间后缀持续追加 Benchmark 构造总结。 |
| | [`auto-research/`](./auto-research/_index.md) | **Auto-Research 笔记**：存放阶段性跨文献综合笔记（带时间后缀）与 Auto-Research 高相关文献索引。 |
| **第 2 层 · 阅读笔记** | [`notes/`](./notes/_index.md) | 全部 **36 项**工作的逐篇结构化阅读笔记，直接索引回原始材料与外链，并拆解对 Judge 与 Builder 的参考价值。 |
| **第 1 层 · 原始材料** | [`Material-Collection/`](./Material-Collection/README.md) | 22 个方向的原始调研汇总表，收录 Benchmark、论文、开源仓库、技术博客、Twitter/X 与小红书原始链接。 |

## 目录结构

```text
AutoBench-Knowledge-Base/
├── README.md                  # 仓库功能与使用说明
├── INDEX.md                   # 全库总目录
├── index.json                 # 自动生成的机器可查索引
├── AGENTS.md                  # 分级检索与追加经验总结规范
├── judge-kb/                  # [L3] Judge 分主题索引 (_index.md) + 时间后缀实战经验 (experiences/)
├── builder-kb/                # [L3] Builder 分主题索引 (_index.md) + 时间后缀实战经验 (experiences/)
├── auto-research/             # [L3] 阶段性 Auto-Research 笔记 + 高相关文献索引
├── notes/                     # [L2] 36 篇逐篇阅读笔记 + _index.md
├── Material-Collection/       # [L1] 22 个方向的原始材料收集表
└── scripts/
    ├── build_index.py         # 自动编译 index.json 与全部各级 _index.md
    └── lint_kb.py             # 校验 YAML 字段、时间后缀命名、覆盖率与相对链接
```

## 快速使用

- **分级检索**：从 [`INDEX.md`](./INDEX.md) 进入，按需查阅 [`judge-kb/_index.md`](./judge-kb/_index.md) 或 [`builder-kb/_index.md`](./builder-kb/_index.md)，再顺着主题索引钻取具体 `notes/<slug>.md` 与原始论文/仓库链接。
- **程序化查询**：读取 [`index.json`](./index.json)，可按 `judge_index`、`builder_index`、`domains`、`relevance_scores`、`date` 直接定位笔记和经验文档。
- **提交新的实战经验总结**：每次完成一个 Benchmark 的构造或评测后，参照 [`judge-kb/experiences/TEMPLATE.md`](./judge-kb/experiences/TEMPLATE.md) 或 [`builder-kb/experiences/TEMPLATE.md`](./builder-kb/experiences/TEMPLATE.md)，以日期为后缀新增文件（如 `infra-bench_2026-12-10.md`），然后运行：

```bash
# 重新编译 index.json 与全部各级 _index.md
python3 scripts/build_index.py --write-indexes

# 校验全库字段、时间后缀命名、相对链接与覆盖率
python3 scripts/lint_kb.py
```

## 参与贡献

1. **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格中添加论文、仓库或经验帖链接并提交 PR（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
2. **补充笔记或实战经验**：在 `notes/`、`judge-kb/experiences/` 或 `builder-kb/experiences/` 新增文档，提交前运行 `build_index.py` 与 `lint_kb.py` 确保零报错。
