# AutoBench Knowledge Base

AutoBench 的造题与评测知识库。仓库由两个彼此独立的知识库（**Builder KB**、**Judge KB**）和底层原始材料目录（**Material Collection**）组成。

## 目录结构

```text
AutoBench-Knowledge-Base/
├── builder-kb/                    # 造题与环境合成知识库
│   ├── README.md                  # 主索引：顶部是历次造题总结，下方按主题列出笔记与原文链接
│   ├── auto-research/             # 每次造完 Benchmark 的复盘总结（日期后缀，如 *_2026-12-03.md）
│   └── notes/                     # 35 篇 Builder 视角阅读笔记（论文总览 + 造题经验，含按领域目录）
├── judge-kb/                      # 评测与校准知识库
│   ├── README.md                  # 主索引：顶部是历次评测总结，下方按主题列出笔记与原文链接
│   ├── auto-research/             # 每次评测或校准后的复盘总结（日期后缀，如 *_2026-12-03.md）
│   └── notes/                     # 35 篇 Judge 视角阅读笔记（论文总览 + 评测与防作弊经验，含按领域目录）
├── Material-Collection/           # 原始调研清单：22 个方向的论文、Benchmark、仓库、博客与社媒链接
├── scripts/
│   ├── build_index.py             # 扫描笔记 YAML，自动更新 index.json 与各级 README.md
│   └── lint_kb.py                 # 检查断链、日期后缀命名、双库隔离与材料覆盖率
├── index.json                     # 全库机器检索索引（自动生成）
└── AGENTS.md                      # 检索与维护流程说明
```

快速入口：[`builder-kb/`](./builder-kb/) · [`judge-kb/`](./judge-kb/) · [`Material-Collection/`](./Material-Collection/) · [`index.json`](./index.json)

## 索引机制

仓库同时维护 **Markdown 目录** 与 **JSON 索引**，全部由 [`scripts/build_index.py`](./scripts/build_index.py) 读取笔记头部 YAML 自动生成：

- **按主题浏览**：点进 [`builder-kb/`](./builder-kb/) 或 [`judge-kb/`](./judge-kb/)，即可看到按主题分组的文献列表，每条直达阅读笔记与原始链接。
- **按领域浏览**：点进 [`builder-kb/notes/`](./builder-kb/notes/) 或 [`judge-kb/notes/`](./judge-kb/notes/)，可按 `Material-Collection/` 的原始领域方向查看全部笔记。
- **程序化检索**：读取根目录 [`index.json`](./index.json)，可按 `index_by_primary_topic`、`index_by_all_topics`、`notes` 与 `auto_research` 直接筛选路径。

## 更新与贡献

新增或修改笔记、总结后，运行以下命令同步索引并校验：

```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格添加链接并提 PR（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
- **补充阅读笔记**：按材料用途在 `builder-kb/notes/` 和/或 `judge-kb/notes/` 新增对应视角笔记，随后运行 `build_index.py` 更新索引。
- **补充实战总结**：参考对应目录 `auto-research/TEMPLATE.md`，以日期作为后缀新增文件（如 `infra-bench_2026-12-10.md`）。
