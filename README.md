# AutoBench Knowledge Base

`AutoBench-Knowledge-Base` 是 **AutoBench（A System for Synthesizing High-Quality Benchmarks）** 的结构化知识库仓库，用于沉淀垂域评测基准调研、论文结构化摘要、可复用的评判与造题方法论以及跨文献综合研究结论。

## 核心内容与功能

| 模块 | 路径 | 说明 |
| :--- | :--- | :--- |
| **Judge KB（评判知识库）** | [`kb/judge-kb/`](./kb/judge-kb/_index.md) | 覆盖题目真实性、Rubric 设计、可解性核验、规则质量与反 Reward-Hacking、以及人类偏序校准的 **12 条原子判准**，带先验权重与可执行检查清单。 |
| **Builder KB（造题知识库）** | [`kb/builder-kb/`](./kb/builder-kb/_index.md) | 覆盖任务与规格建模、环境与容器合成、参考答案与交叉核验、难度爬坡与抗饱和、以及行为探针筛选的 **12 条合成配方**。 |
| **文献精读索引（Sources）** | [`kb/sources/`](./kb/sources/_index.md) | 对仓库内全部 **36 项**基准、论文与工具的结构化精读卡片，提供一行摘要、相关性评分与 Judge/Builder 定向拆解。 |
| **综合研究报告（Research）** | [`kb/research/`](./kb/research/_index.md) | 包含 Auto-Research 闭环架构综述、Judge/Builder 边界与配对矩阵、22 套垂域基准「大众点评」横评，以及 6 条待验证研究假设（`H1–H6`）。 |
| **机器索引与校验工具** | [`kb/index.json`](./kb/index.json) · [`scripts/`](./scripts/) | 从 YAML Frontmatter 自动生成带反向引用的 JSON 索引，并提供 Schema、链接完整性与覆盖率的确定性校验。 |
| **原始调研收集表** | [`Benchmark-Collection/`](./Benchmark-Collection/README.md) | 22 个方向的原始调研清单与链接汇总表，持续接收各方向新基准与论文补充。 |

## 目录结构

```text
AutoBench-Knowledge-Base/
├── README.md                  # 仓库功能与使用说明
├── AGENTS.md                  # 自动化检索与按需加载路由规则
├── SCHEMA.md                  # 知识对象 YAML 规范与维护流程
├── kb/
│   ├── INDEX.md               # 全库总目录
│   ├── index.json             # 机器可查索引（自动生成）
│   ├── log.md                 # 知识库更新日志
│   ├── sources/               # 36 篇文献与基准结构化卡片 + _index.md
│   ├── judge-kb/              # 5 个评判维度 × 12 条判准卡片 + _index.md
│   ├── builder-kb/            # 5 个合成阶段 × 12 条造题卡片 + _index.md
│   └── research/              # 4 篇跨文献综合报告 + _index.md
├── Benchmark-Collection/      # 22 个方向的原始调研提交表
└── scripts/
    ├── build_index.py         # 编译 kb/index.json 与 kb/sources/_index.md
    └── lint_kb.py             # 校验 Frontmatter、引用完整性与相对链接
```

## 快速使用

- **按目录浏览**：从 [`kb/INDEX.md`](./kb/INDEX.md) 进入全库总览，或直接打开 [`kb/judge-kb/_index.md`](./kb/judge-kb/_index.md)、[`kb/builder-kb/_index.md`](./kb/builder-kb/_index.md)、[`kb/research/_index.md`](./kb/research/_index.md)。
- **程序化查询**：直接读取 [`kb/index.json`](./kb/index.json)，可按 `object_type`、`kb_target`、`dimension`、`stage`、`domains`、`weight` 及 `backlinks` 过滤定位对应文档路径。
- **构建索引与校验**：

```bash
# 重新编译 kb/index.json 与 kb/sources/_index.md
python3 scripts/build_index.py --write-sources-index

# 校验全库 YAML Schema、引用完整性、相对链接与覆盖率
python3 scripts/lint_kb.py
```

## 参与贡献

1. **补充新基准或论文**：在 [`Benchmark-Collection/`](./Benchmark-Collection/README.md) 对应序号的 Markdown 表格中新增条目并提交 Pull Request（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
2. **新增或修订知识卡片**：参照 [`SCHEMA.md`](./SCHEMA.md) 编写或更新 `kb/` 下对应卡片，提交前运行 `build_index.py` 与 `lint_kb.py` 确保零报错，并在 [`kb/log.md`](./kb/log.md) 追加一条更新记录。
