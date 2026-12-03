# AutoBench Knowledge Base 总目录

> 按三级结构组织，先通过本页或 [`index.json`](./index.json) 定位所需模块，再按需进入具体子索引与单篇文档。

---

## 一、三级存储全景

| 层级 | 目录入口 | 对象类型 | 当前规模 | 核心内容 |
| :---: | :--- | :---: | :---: | :--- |
| **L1 原始材料** | [`Material-Collection/README.md`](./Material-Collection/README.md) | 调研清单 | 22 个方向（36 项独立工作 / 41 行） | Benchmark、论文、开源仓库、博客、Twitter/X 与小红书原始链接 |
| **L2 阅读笔记** | [`notes/_index.md`](./notes/_index.md) | `ReadingNote` | **36 篇**（33 篇一手核验，3 篇受限标注） | 每篇工作的结构化深度精读与 Judge / Builder 定向拆解 |
| **L3A Judge KB** | [`judge-kb/_index.md`](./judge-kb/_index.md) | `JudgePattern` + `ExperienceSummary` | **12 篇核心判准 + 1 篇时间后缀总结** | 四维判准、反作弊与校准方法 + 持续追加的评测经验总结 |
| **L3B Builder KB** | [`builder-kb/_index.md`](./builder-kb/_index.md) | `BuilderPattern` + `ExperienceSummary` | **12 篇核心配方 + 1 篇时间后缀总结** | 五阶段造题与环境合成方法 + 每次造完 Benchmark 追加的构造总结 |
| **L3C 综合研究** | [`research/_index.md`](./research/_index.md) | `ResearchSynthesis` | **4 篇（均带时间后缀）** | 闭环引擎综述、双库切分矩阵、首版「Benchmark 大众点评」与假设 `H1–H6` |
| **机器索引** | [`index.json`](./index.json) | JSON Catalog | 全库同步 | 自动提取全部 YAML 元数据与跨文档反向引用（`backlinks`） |

---

## 二、常见检索入口

- **先看本次冷启动建库经验总结（带时间后缀的首批沉淀）**：
  - Judge 视角：[`judge-kb/experiences/kb-bootstrap-judge-summary_2026-12-03.md`](./judge-kb/experiences/kb-bootstrap-judge-summary_2026-12-03.md)
  - Builder 视角：[`builder-kb/experiences/kb-bootstrap-builder-summary_2026-12-03.md`](./builder-kb/experiences/kb-bootstrap-builder-summary_2026-12-03.md)
- **查某垂域标杆基准与避坑建议**：[`research/benchmark-dianping-audit_2026-12-03.md`](./research/benchmark-dianping-audit_2026-12-03.md)
- **查 36 篇文献的 Judge / Builder 归属与模式配对**：[`research/judge-vs-builder-taxonomy_2026-12-03.md`](./research/judge-vs-builder-taxonomy_2026-12-03.md)
- **提交新的 Benchmark 构造/评测经验总结**：参照 [`judge-kb/experiences/TEMPLATE.md`](./judge-kb/experiences/TEMPLATE.md) 与 [`builder-kb/experiences/TEMPLATE.md`](./builder-kb/experiences/TEMPLATE.md)，按 `<benchmark>_YYYY-MM-DD.md` 命名提交。
