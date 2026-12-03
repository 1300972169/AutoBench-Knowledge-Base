# AutoBench Knowledge Base

AutoBench 的造题与评测知识库，由两个独立的知识库（**Builder KB**、**Judge KB**）和原始调研目录（**Material Collection**）组成。

## 目录结构

```text
AutoBench-Knowledge-Base/
├── builder-kb/                    # 造题与环境合成知识库
│   ├── README.md                  # Builder KB 入口，展示实验经验列表与按主题分组的文献索引
│   ├── experiences/               # 每次造完 Benchmark 后记录的实验经验（含更新说明与模板）
│   └── notes/                     # 35 篇 Builder 视角阅读笔记（论文总览 + 造题经验）
├── judge-kb/                      # 评测与校准知识库
│   ├── README.md                  # Judge KB 入口，展示实验经验列表与按主题分组的文献索引
│   ├── experiences/               # 每次评测或校准后记录的实验经验（含更新说明与模板）
│   └── notes/                     # 35 篇 Judge 视角阅读笔记（论文总览 + 评测经验）
├── Material-Collection/           # 原始调研清单：22 个方向的论文、Benchmark、仓库、博客与社媒链接
├── scripts/
│   ├── build_index.py             # 根据笔记头部元数据，自动生成并更新各级 README.md 索引
│   └── lint_kb.py                 # 检查断链、命名格式、两库独立性与材料覆盖率
└── AGENTS.md                      # 检索与维护流程说明
```

快速入口：[`builder-kb/`](./builder-kb/) · [`judge-kb/`](./judge-kb/) · [`Material-Collection/`](./Material-Collection/)

## 索引结构

仓库的索引通过各级目录的 `README.md` 组织，由 [`scripts/build_index.py`](./scripts/build_index.py) 根据笔记头部的元数据自动生成，进入目录即可顺着层级找到对应经验和文献：

```text
README.md（仓库总入口）
  │
  ├──► builder-kb/README.md（造题知识库入口）
  │      ├──► experiences/README.md  ──►  <benchmark>_YYYY-MM-DD.md（历次造题经验）
  │      ├──► 按主题分组的文献列表   ──►  notes/<slug>.md + 论文 / 代码 / 博客外链
  │      └──► notes/README.md（按调研方向浏览）──► Material-Collection/
  │
  └──► judge-kb/README.md（评测知识库入口）
         ├──► experiences/README.md  ──►  <benchmark>_YYYY-MM-DD.md（历次评测经验）
         ├──► 按主题分组的文献列表   ──►  notes/<slug>.md + 论文 / 代码 / 博客外链
         └──► notes/README.md（按调研方向浏览）──► Material-Collection/
```

## 更新与贡献

新增或修改笔记、经验总结后，运行以下命令更新各级 `README.md` 并检查格式与链接：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格添加链接并提 PR（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
- **补充阅读笔记**：按内容用途在 `builder-kb/notes/` 和/或 `judge-kb/notes/` 新增对应视角的笔记，随后运行 `build_index.py` 更新索引。
- **补充实验经验**：每次完成 Benchmark 构建或评测流程后，参考对应目录的 `experiences/TEMPLATE.md`，以日期作为后缀新增一篇经验（如 `infra-bench_2026-12-10.md`）。
