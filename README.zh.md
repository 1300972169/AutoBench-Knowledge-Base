# AutoBench Knowledge Base

[English](./README.md) | **中文**

AutoBench 的造题与评测知识库，由两个独立的知识库（**Builder KB**、**Judge KB**）和共享的原始调研目录（**Material Collection**）组成。

## 目录结构

```text
AutoBench-Knowledge-Base/
├── builder-kb/                    # 造题知识库
│   ├── README.md / README.zh.md   # 造题知识库索引页（英 / 中）
│   ├── RANKING.md / RANKING.zh.md # 文献引用排行（按实战引用次数统计）
│   ├── experiences/               # 历次造题的实战经验
│   └── notes/                     # 文献阅读笔记（偏造题方法）
├── judge-kb/                      # 评测知识库
│   ├── README.md / README.zh.md   # 评测知识库索引页（英 / 中）
│   ├── RANKING.md / RANKING.zh.md # 文献引用排行（按实战引用次数统计）
│   ├── experiences/               # 历次评测的实战经验
│   └── notes/                     # 文献阅读笔记（偏评测方法）
├── Material-Collection/           # 原始资料链接汇总（论文、仓库、博客等，单套共享表）
├── scripts/
│   ├── build_index.py             # 自动生成英/中双语索引与引用排行
│   └── lint_kb.py                 # 检查链接、元数据与隔离规范
├── CONTRIBUTING.md / .zh.md       # 贡献指南与 PR 提交流程
└── AGENTS.md / .zh.md             # 供 Agent 使用的查阅与维护说明
```

快速入口：[`builder-kb/`](./builder-kb/README.zh.md) · [`judge-kb/`](./judge-kb/README.zh.md) · [`Material-Collection/`](./Material-Collection/README.zh.md)

## 索引结构

`builder-kb/` 和 `judge-kb/` 下的英/中双语 `README` 与 `RANKING` 均由 [`scripts/build_index.py`](./scripts/build_index.py) 自动生成（根目录与 `Material-Collection/README*.md` 手动维护），点开目录即可逐级找到对应的经验和笔记：

```text
README.zh.md（仓库中文总入口）
  │
  ├──► builder-kb/README.zh.md（造题知识库入口）
  │      ├──► RANKING.zh.md（文献实战引用排行）
  │      ├──► experiences/README.zh.md  ──►  <benchmark>_YYYY-MM-DD_<uid4>.zh.md
  │      ├──► 按标签分组的文献列表       ──►  notes/<paper_name>.zh.md + 论文 / 代码 / 博客外链
  │      └──► notes/README.zh.md（按调研方向浏览）──► Material-Collection/
  │
  └──► judge-kb/README.zh.md（评测知识库入口）
         ├──► RANKING.zh.md（文献实战引用排行）
         ├──► experiences/README.zh.md  ──►  <benchmark>_YYYY-MM-DD_<uid4>.zh.md
         ├──► 按标签分组的文献列表       ──►  notes/<paper_name>.zh.md + 论文 / 代码 / 博客外链
         └──► notes/README.zh.md（按调研方向浏览）──► Material-Collection/
```

## 双语约定

- **英文（`.md`）为仓库主版本**，中文以同名 **`.zh.md`** 副本形式并排提供。
- 提交新 PR 时，**英文 `.md` 为必填，中文 `.zh.md` 为可选**；若某篇笔记暂未提供中文副本，中文索引页会自动回退链接到英文版并标注 `[EN]`。
- `Material-Collection/` 只维护**一套英文命名的方向表**作为唯一数据源，避免双语表格不同步。

## 更新与贡献

仓库所有更新（包括补充原始材料、阅读笔记与实验经验）均通过 **Pull Request** 合并到 `main`，完整的 Fork 与提交流程见 [`CONTRIBUTING.zh.md`](./CONTRIBUTING.zh.md)。

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.zh.md) 对应方向的清单中添加链接。
- **补充阅读笔记**：按内容用途在 `builder-kb/notes/` 和/或 `judge-kb/notes/` 新增英文主版笔记（及可选 `.zh.md` 中文副本）。
- **补充实验经验**：每次完成 Benchmark 构建或评测流程后，参考对应目录的 `experiences/TEMPLATE.md`（中文参考 `TEMPLATE.zh.md`），按日期和 4 位 UID 命名新增一篇经验（如 `infra-bench_2026-12-10_a3f9.md`）。

提交 PR 前，在仓库根目录运行以下命令更新英/中双语索引并检查格式与链接：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```
