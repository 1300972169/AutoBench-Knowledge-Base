# AutoBench Knowledge Base

AutoBench 的评测与造题知识库，分为独立的 **Judge KB** 和 **Builder KB**，底层汇总各领域的原始论文与开源资料。

## 目录概览

| 目录 | 说明 |
| :--- | :--- |
| [`judge-kb/`](./judge-kb/_index.md) | 评测、核验、反作弊与 Judge 校准知识库，包含主题索引、35 篇 Judge 视角阅读笔记与历次实战总结。 |
| [`builder-kb/`](./builder-kb/_index.md) | 任务设计、环境合成、真值构造与筛选知识库，包含主题索引、35 篇 Builder 视角阅读笔记与历次造题总结。 |
| [`Material-Collection/`](./Material-Collection/README.md) | 22 个方向的原始调研清单，收录 Benchmark、论文、代码仓库、博客及社媒帖子链接。 |
| [`INDEX.md`](./INDEX.md) · [`index.json`](./index.json) | 全库导航入口与程序化检索索引。 |

## 目录结构

```text
AutoBench-Knowledge-Base/
├── judge-kb/
│   ├── _index.md              # 主题索引与实战总结入口
│   ├── auto-research/         # 按日期后缀记录的评测与校准总结 (*_YYYY-MM-DD.md)
│   └── notes/                 # Judge 视角逐篇阅读笔记
├── builder-kb/
│   ├── _index.md              # 主题索引与造题总结入口
│   ├── auto-research/         # 按日期后缀记录的造题与环境总结 (*_YYYY-MM-DD.md)
│   └── notes/                 # Builder 视角逐篇阅读笔记
├── Material-Collection/       # 原始调研链接汇总表
├── scripts/
│   ├── build_index.py         # 更新 index.json 与各目录 _index.md
│   └── lint_kb.py             # 检查链接、命名与字段完整性
├── INDEX.md
├── index.json
└── AGENTS.md
```

## 常用操作

### 更新索引与校验

新增笔记或经验总结后，运行以下命令同步索引并检查断链：

```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```

### 参与贡献

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格添加链接并提 PR（分工见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
- **新增阅读笔记**：在 `judge-kb/notes/` 或 `builder-kb/notes/` 添加文档，按现有 YAML 格式填写元数据并运行 `build_index.py`。
- **提交实战总结**：每次造完或评完一个 Benchmark 后，参考 [`judge-kb/auto-research/TEMPLATE.md`](./judge-kb/auto-research/TEMPLATE.md) 或 [`builder-kb/auto-research/TEMPLATE.md`](./builder-kb/auto-research/TEMPLATE.md)，以日期作为后缀新建文件（如 `infra-bench_2026-12-10.md`）。
