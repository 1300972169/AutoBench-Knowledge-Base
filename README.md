# AutoBench Knowledge Base

`AutoBench-Knowledge-Base` 是 **AutoBench（A System for Synthesizing High-Quality Benchmarks）** 的双知识库仓库，拆分为完全自包含的 **`judge-kb/`** 与 **`builder-kb/`**，底层统一溯源至 **`Material-Collection/`** 原始材料清单。

## 目录功能

| 层级 | 目录 | 功能说明 |
| :---: | :--- | :--- |
| **第 3 层 · 双知识库（各自包含索引、Auto-Research 与笔记）** | [`judge-kb/`](./judge-kb/_index.md) | **Judge 知识库**：按评判主题动态生成分级索引（`_index.md`，主题可自由扩展），内置 Judge 视角阅读笔记（`notes/`，35 篇）与按时间后缀追加的评测/校准 Auto-Research 总结（`auto-research/`）。 |
| | [`builder-kb/`](./builder-kb/_index.md) | **Builder 知识库**：按造题主题动态生成分级索引（`_index.md`，主题可自由扩展），内置 Builder 视角阅读笔记（`notes/`，35 篇）与每次造完 Benchmark 按时间后缀追加的 Auto-Research 总结（`auto-research/`）。 |
| **第 2 层 · 视角化阅读笔记（内嵌于双库）** | [`judge-kb/notes/`](./judge-kb/notes/_index.md)<br>[`builder-kb/notes/`](./builder-kb/notes/_index.md) | 每篇笔记包含完整的论文总览，以及针对评价（Judge）或建造（Builder）各自提炼的机制与可借鉴经验，两个知识库互不耦合、可独立使用。 |
| **第 1 层 · 原始材料** | [`Material-Collection/`](./Material-Collection/README.md) | 22 个方向的原始调研汇总表，收录 Benchmark、论文、开源仓库、技术博客、Twitter/X 与小红书原始链接（去重共 36 项工作）。 |

## 目录结构

```text
AutoBench-Knowledge-Base/
├── README.md                  # 仓库功能与使用说明
├── INDEX.md                   # 全库总目录
├── index.json                 # 自动生成的机器可查索引
├── AGENTS.md                  # 分级检索与追加时间后缀总结说明
├── judge-kb/                  # [完全自包含 · Judge KB]
│   ├── _index.md              # 按主题动态生成的分级索引（主题 → ./notes/ → 原始外链）
│   ├── auto-research/         # 首期总结 + 后续时间后缀总结 (*_YYYY-MM-DD.md) + TEMPLATE.md
│   └── notes/                 # 35 篇 Judge 视角阅读笔记 + _index.md
├── builder-kb/                # [完全自包含 · Builder KB]
│   ├── _index.md              # 按主题动态生成的分级索引（主题 → ./notes/ → 原始外链）
│   ├── auto-research/         # 首期总结 + 后续时间后缀总结 (*_YYYY-MM-DD.md) + TEMPLATE.md
│   └── notes/                 # 35 篇 Builder 视角阅读笔记 + _index.md
├── Material-Collection/       # [L1] 22 个方向的原始材料收集表
└── scripts/
    ├── build_index.py         # 动态扫描主题并编译 index.json 与双库全部 _index.md
    └── lint_kb.py             # 校验双库自包含性、时间后缀命名、覆盖率与相对链接
```

## 快速使用

- **独立使用单个 KB**：做评测与校准直接进入 [`judge-kb/_index.md`](./judge-kb/_index.md)，做造题与环境合成直接进入 [`builder-kb/_index.md`](./builder-kb/_index.md)；全库总览见 [`INDEX.md`](./INDEX.md)。
- **程序化查询**：读取 [`index.json`](./index.json)，可分别检索 `judge_kb` 与 `builder_kb` 下的主题索引、阅读笔记与历次 `auto_research` 记录。
- **追加新的 Auto-Research / 实战总结**：每次完成一个 Benchmark 的构造或评测后，参照 [`judge-kb/auto-research/TEMPLATE.md`](./judge-kb/auto-research/TEMPLATE.md) 或 [`builder-kb/auto-research/TEMPLATE.md`](./builder-kb/auto-research/TEMPLATE.md)，以日期为后缀新增文件（如 `infra-bench_2026-12-10.md`），然后运行：

```bash
# 动态编译 index.json 与双库全部 _index.md
python3 scripts/build_index.py --write-indexes

# 校验双库自包含性、时间后缀命名、相对链接与覆盖率
python3 scripts/lint_kb.py
```

## 参与贡献

1. **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格中添加论文、仓库或经验帖链接并提交 PR（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
2. **补充笔记或总结**：在 `judge-kb/` 或 `builder-kb/` 的 `notes/`、`auto-research/` 下新增文档（主题标签可自由新增，不受固定分类限制），提交前运行 `build_index.py` 与 `lint_kb.py` 确保零报错。
