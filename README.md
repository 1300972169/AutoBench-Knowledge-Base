# AutoBench Knowledge Base

AutoBench 的评测与造题知识库。仓库由两个彼此独立的知识库（**Judge KB**、**Builder KB**）和底层原始材料目录（**Material Collection**）组成。

## 知识库内容

### [`judge-kb/`](./judge-kb/) — 评测与校准知识库

聚焦如何评判、核验一个 Benchmark 以及如何防作弊、对齐人类偏好，内部包含三个部分：

- [`judge-kb/README.md`](./judge-kb/README.md)：主索引页，顶部列历次评测与校准总结，下方按评判主题列出全部相关文献的阅读笔记和原始外链。
- [`judge-kb/auto-research/`](./judge-kb/auto-research/)：存放阶段性总结和每次实战评测后的复盘笔记，文件以日期作为后缀（如 `kb-bootstrap_2026-12-03.md`）。
- [`judge-kb/notes/`](./judge-kb/notes/)：35 篇 Judge 视角阅读笔记，每篇先给出论文总览，再提炼对评价数据集有用的机制与经验。

### [`builder-kb/`](./builder-kb/) — 造题与环境合成知识库

聚焦如何从真实场景与原始数据构造高质量题目、沙箱环境、参考答案和筛选流程，内部结构与 Judge KB 对称：

- [`builder-kb/README.md`](./builder-kb/README.md)：主索引页，顶部列历次造题总结，下方按造题主题列出全部相关文献的阅读笔记和原始外链。
- [`builder-kb/auto-research/`](./builder-kb/auto-research/)：存放阶段性总结和每次造完 Benchmark 后提交的复盘笔记，文件以日期作为后缀（如 `kb-bootstrap_2026-12-03.md`）。
- [`builder-kb/notes/`](./builder-kb/notes/)：35 篇 Builder 视角阅读笔记，每篇先给出论文总览，再提炼对建造数据集有用的方法与经验。

### [`Material-Collection/`](./Material-Collection/) — 原始调研材料

22 个方向的原始资料汇总表，收录 Benchmark、论文、代码仓库、技术博客及社媒帖子链接（目前去重共 36 项工作），作为两个知识库共同的原始素材来源。

---

## 索引是怎么组织的

仓库提供 **Markdown 分级目录** 和 **JSON 机器索引** 两套同步视图，全部由 [`scripts/build_index.py`](./scripts/build_index.py) 读取各笔记头部的 YAML 元数据自动生成：

1. **按主题逐级跳转**：进入 [`judge-kb/`](./judge-kb/) 或 [`builder-kb/`](./builder-kb/) 即可看到该库 `README.md` 渲染出的主题列表；每条记录直接给出阅读笔记链接、原始论文/代码外链和一句简短说明。
2. **按领域平铺查找**：点进 [`judge-kb/notes/`](./judge-kb/notes/) 或 [`builder-kb/notes/`](./builder-kb/notes/)，可按 `Material-Collection/` 的原始领域方向浏览全部笔记。
3. **程序化检索**：根目录 [`index.json`](./index.json) 汇总了两个知识库的全部笔记元数据、主题倒排映射（`index_by_primary_topic` / `index_by_all_topics`）和 `auto-research/` 时间线，方便脚本或 Agent 直接过滤路径。

---

## 目录结构

```text
AutoBench-Knowledge-Base/
├── judge-kb/
│   ├── README.md              # 主索引（实战总结 + 按主题文献列表）
│   ├── auto-research/         # 历次评测与校准总结 (*_YYYY-MM-DD.md) + TEMPLATE.md
│   └── notes/                 # 35 篇 Judge 视角阅读笔记 + README.md（按领域目录）
├── builder-kb/
│   ├── README.md              # 主索引（实战总结 + 按主题文献列表）
│   ├── auto-research/         # 历次造题与环境总结 (*_YYYY-MM-DD.md) + TEMPLATE.md
│   └── notes/                 # 35 篇 Builder 视角阅读笔记 + README.md（按领域目录）
├── Material-Collection/       # 22 个方向的原始调研汇总表
├── scripts/
│   ├── build_index.py         # 编译 index.json 与各级 README.md 索引
│   └── lint_kb.py             # 检查断链、命名、跨库隔离与材料覆盖率
├── index.json                 # 机器检索索引
└── AGENTS.md                  # 检索与维护流程说明
```

---

## 更新与贡献

### 常用脚本

新增或修改笔记、总结后，执行以下命令刷新索引并做完整性检查：

```bash
python3 scripts/build_index.py --write-indexes
python3 scripts/lint_kb.py
```

### 贡献方式

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.md) 对应方向表格新增链接并提 PR（任务认领见 [在线认领表](https://docs.qq.com/sheet/DTVhCZ1RjVUJreGN5?tab=BB08J2)）。
- **补充阅读笔记**：新材料若对评价有用，在 `judge-kb/notes/` 写 Judge 视角笔记；若对造题有用，在 `builder-kb/notes/` 写 Builder 视角笔记；两者都有用则分别补充，然后运行 `build_index.py` 更新索引。
- **补充实战总结**：每完成一个 Benchmark 的造题或评测，参考对应目录 `auto-research/TEMPLATE.md`，以日期为后缀新增总结（如 `infra-bench_2026-12-10.md`）。
