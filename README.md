# AutoBench Knowledge Base

`AutoBench-Knowledge-Base` 是 **AutoBench（A System for Synthesizing High-Quality Benchmarks）** 的三级结构化知识库，涵盖原始调研材料、逐篇阅读笔记、可复用的 `Judge KB` / `Builder KB` 方法论，以及每次构建 Benchmark 后按时间沉淀的实战经验总结。

## 三级存储结构

| 层级 | 目录 | 内容与功能 |
| :---: | :--- | :--- |
| **第 1 层 · 原始材料** | [`Material-Collection/`](./Material-Collection/README.md) | 22 个方向的原始资料索引表，收录 Benchmark、方法论文、开源仓库、技术博客、Twitter/X 与小红书经验链接。 |
| **第 2 层 · 阅读笔记** | [`notes/`](./notes/_index.md) | 全部 **36 项**工作的逐篇结构化阅读笔记与分层索引，给出核心方法、评测/造题机制及对 Judge 与 Builder 的定向拆解。 |
| **第 3 层 · 经验与方法库** | [`judge-kb/`](./judge-kb/_index.md) | **评判知识库（可编辑）**：含 5 个评判维度的 **12 篇核心判准**（`core/`）与按时间后缀持续追加的**评测/校准经验总结**（`experiences/`）。 |
| | [`builder-kb/`](./builder-kb/_index.md) | **造题知识库（可编辑）**：含 5 个合成阶段的 **12 篇造题配方**（`core/`）与每次造完 Benchmark 后按时间后缀追加的**构造经验总结**（`experiences/`）。 |
| | [`research/`](./research/_index.md) | **跨库综合研究**：含 Auto-Research 闭环综述、Judge/Builder 边界矩阵、22 套垂域基准「大众点评」横评与待验证假设（`H1–H6`）。 |

## 目录树

```text
AutoBench-Knowledge-Base/
├── README.md                  # 仓库功能说明
├── INDEX.md                   # 全库总目录
├── index.json                 # 自动编译的机器可查索引（含反向引用）
├── AGENTS.md                  # 按需读取与经验总结提交流程
├── SCHEMA.md                  # 知识对象 YAML 规范与命名约定
├── Material-Collection/       # [L1] 22 个方向的原始材料收集表
├── notes/                     # [L2] 36 篇逐篇阅读笔记 + _index.md
├── judge-kb/                  # [L3] 评判知识库（core/ 核心判准 + experiences/ 时间后缀总结）
├── builder-kb/                # [L3] 造题知识库（core/ 核心配方 + experiences/ 时间后缀总结）
├── research/                  # [L3] 跨文献综合研究报告（时间后缀命名）
└── scripts/
    ├── build_index.py         # 自动编译 index.json 及各级 _index.md
    └── lint_kb.py             # 校验 YAML Schema、时间后缀命名、引用与链接完整性
```

## 快速使用

- **按目录检索**：从 [`INDEX.md`](./INDEX.md) 浏览全库，或按需直接进入 [`judge-kb/_index.md`](./judge-kb/_index.md)、[`builder-kb/_index.md`](./builder-kb/_index.md)、[`notes/_index.md`](./notes/_index.md)、[`research/_index.md`](./research/_index.md)。
- **程序化查询**：读取 [`index.json`](./index.json)，可按 `object_type`、`kb_target`、`dimension`、`stage`、`domains`、`date` 与 `backlinks` 快速过滤目标文档。
- **提交新的实战经验总结**：每次完成一个 Benchmark 的构造或评测后，参照 [`judge-kb/experiences/TEMPLATE.md`](./judge-kb/experiences/TEMPLATE.md) 或 [`builder-kb/experiences/TEMPLATE.md`](./builder-kb/experiences/TEMPLATE.md)，以**时间作为后缀**新增文件（如 `infra-bench_2026-12-10.md`）并运行索引构建与校验。

## 索引构建与校验

```bash
# 重新编译 index.json、notes/_index.md 与 experiences/_index.md
python3 scripts/build_index.py --write-indexes

# 校验全库 Schema、时间后缀命名、引用完整性、相对链接与覆盖率
python3 scripts/lint_kb.py
```

## 参与贡献

1. **补充新材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格中添加论文、仓库或经验帖链接并提交 PR（分工见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
2. **补充阅读笔记或经验总结**：参照 [`SCHEMA.md`](./SCHEMA.md) 在 `notes/`、`judge-kb/experiences/` 或 `builder-kb/experiences/` 下新增文档，提交前运行 `build_index.py` 与 `lint_kb.py` 确保零报错。
