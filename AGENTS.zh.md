# AGENTS.md（中文版）

[English](./AGENTS.md) | **中文**

## 检索方式

- 造题与环境合成任务：从 [`builder-kb/README.zh.md`](builder-kb/README.zh.md)（英文见 [`builder-kb/README.md`](builder-kb/README.md)）进入，先看 `builder-kb/experiences/` 近期经验和 [`builder-kb/RANKING.zh.md`](builder-kb/RANKING.zh.md) 高频引用文献，再按标签挑选相关 `builder-kb/notes/` 精读。
- 评测、核验与校准任务：从 [`judge-kb/README.zh.md`](judge-kb/README.zh.md)（英文见 [`judge-kb/README.md`](judge-kb/README.md)）进入，先看 `judge-kb/experiences/` 近期经验和 [`judge-kb/RANKING.zh.md`](judge-kb/RANKING.zh.md) 高频引用文献，再按标签挑选相关 `judge-kb/notes/` 精读。

## 维护流程

### 1. `Material-Collection/` 新增材料后的入库

当 `Material-Collection/` 新增论文、Benchmark、仓库或经验帖后（同一篇跨领域工作可按需要列在多个方向表中，对应笔记的 `category` 选最主要的一个方向即可）：

1. **判断归属视角**：评估该材料对造题（Builder）、评价（Judge）是否有参考价值；若两侧都有价值，则在两个 KB 下分别建笔记，若只对一侧有用，则只放对应一侧。
2. **撰写视角化阅读笔记**：
   - **双语约定**：**英文 `<paper_name>.md` 为必填主版本**，同目录下的中文 `<paper_name>.zh.md` 为可选副本（未提供 `.zh.md` 时，中文索引会自动回退链接英文版并标注 `[EN]`；内部由 Agent 维护时推荐同时产出英中两版）。
   - 文件名统一用小写字母、数字与短横线（如 `frontiercode-2.md`），同一篇工作在两库中保持同名：
     - Builder 侧放 `builder-kb/notes/<paper_name>.md`（及可选 `.zh.md`）：推荐 4 节结构（英文：`1. Overview`、`2. Task, Environment & Data Construction`、`3. Takeaways for Benchmark Construction (Builder)`、`4. Primary Sources & Provenance`；中文：`1. 论文 / 工作总览`、`2. 任务、环境与数据构造机制`、`3. 对建造数据集（Builder）的可借鉴经验`、`4. 原始资料与溯源`，回链 `../../Material-Collection/<category>.md`）。
     - Judge 侧放 `judge-kb/notes/<paper_name>.md`（及可选 `.zh.md`）：推荐 4 节结构（英文：`1. Overview`、`2. Evaluation & Verification Mechanisms`、`3. Takeaways for Benchmark Evaluation (Judge)`、`4. Primary Sources & Provenance`；中文：`1. 论文 / 工作总览`、`2. 评测与验证机制`、`3. 对评价数据集（Judge）的可借鉴经验`、`4. 原始资料与溯源`，回链 `../../Material-Collection/<category>.md`）。
   - 同时提供英中两版时，在 `# 标题` 下方附一行语言切换条（英文版写 `**English** | [中文](./<paper_name>.zh.md)`，中文版写 `[English](./<paper_name>.md) | **中文**`）。
   - 笔记头部 YAML 格式如下（严格 8 个字段）：
     ```yaml
     ---
     title: "论文或项目完整标题"
     short_name: 简称
     year: 2026
     authors: 作者或机构
     tags:
       - 沙箱与 Runtime
       - 行为探针与筛选
     category: 21-data-synthesis
     one_liner: 一句话简介（中文约 30–55 字，英文约 12–24 词）。
     links:
       paper: https://...
       code: https://...
       blog: https://...
       site: https://...
       dataset: https://...
       social: https://...
     ---
     ```
   - 字段说明：
     - `tags`：每篇填 1–3 个最核心的场景标签。先看对应 KB 索引顶部的标签导航，匹配就复用已有标签，没有合适的可自由新建本语种短词（英文 `.md` 用英文标签，中文 `.zh.md` 用中文标签）。
     - `category`：填对应的单个主方向文件名（不含 `.md`，需存在于 `Material-Collection/`，且 `.md` 与 `.zh.md` 必须一致）。
     - `links`：只写存在的链接，支持的键名为 `paper`、`code`、`blog`、`site`、`dataset`、`social`。
   - 正文和表格中的货币符号 `$` 请转义为 `\$`（行内反引号内无需转义），避免 GitHub MathJax 误解析。
3. **两库独立维护**：`builder-kb/` 与 `judge-kb/` 之间不互相做相对路径引用。
4. **更新索引并检查**：运行下方脚本更新双语索引与排行。

### 2. 完成一次 Benchmark 构建或评测后记录实验经验

- 每次完成一次 Benchmark 构建流程后，在 `builder-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md)，中文模板见 [`TEMPLATE.zh.md`](builder-kb/experiences/TEMPLATE.zh.md)）。
- 每次完成一次 Benchmark 评测或 Judge 校准流程后，在 `judge-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md)，中文模板见 [`TEMPLATE.zh.md`](judge-kb/experiences/TEMPLATE.zh.md)）。
- `<uid4>` 为 4 位随机小写字母或数字（如 `a3f9`），避免同日或并行提交发生文件名冲突；头部只需填 `title` 和 `date`，正文如实记录有效做法与失败踩坑。
- 在英文主版末尾保留 `## 5. Cited Notes`（或 `## Cited Notes` / `## References`），逐行以相对链接列出本次实际参考或采纳的笔记（如 `- [EnvOpt](../notes/envopt.md)`），运行 `build_index.py` 后会自动统计并同步更新 `RANKING.md` 与 `RANKING.zh.md`。

### 3. 索引同步与检查

所有改动提交前执行：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```
