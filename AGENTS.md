# AGENTS.md

## 检索方式

- 造题与环境合成任务：从 [`builder-kb/README.md`](builder-kb/README.md) 进入，先看 `builder-kb/experiences/` 近期经验和 [`builder-kb/RANKING.md`](builder-kb/RANKING.md) 高频引用文献，再按主题挑选相关 `builder-kb/notes/` 精读。
- 评测、核验与校准任务：从 [`judge-kb/README.md`](judge-kb/README.md) 进入，先看 `judge-kb/experiences/` 近期经验和 [`judge-kb/RANKING.md`](judge-kb/RANKING.md) 高频引用文献，再按主题挑选相关 `judge-kb/notes/` 精读。

## 维护流程

### 1. `Material-Collection/` 新增材料后的入库

当 `Material-Collection/` 新增论文、Benchmark、仓库或经验帖后：

1. **判断归属视角**：评估该材料对造题（Builder）、评价（Judge）是否有参考价值；若两侧都有价值，则在两个 KB 下分别建笔记，若只对一侧有用，则只放对应一侧。
2. **撰写视角化阅读笔记**：
   - Builder 侧放 `builder-kb/notes/<paper_name>.md`：包含完整的论文/工作总览 + 任务/环境与数据构造机制 + 对建造数据集的借鉴经验 + 原始资料链接（回链 `../../Material-Collection/<方向>.md`）。
   - Judge 侧放 `judge-kb/notes/<paper_name>.md`：包含完整的论文/工作总览 + 评测与验证机制 + 对评价数据集的借鉴经验 + 原始资料链接（回链 `../../Material-Collection/<方向>.md`）。
   - 笔记头部 YAML 格式如下（`topic` 使用对应主题短码或按需新建主题名，`links` 只写存在的链接）：
     ```yaml
     ---
     title: "论文或项目完整标题"
     short_name: 简称
     year: 2026
     authors: 作者或机构
     topic: env-runtime
     category: 21-数据合成相关工作
     one_liner: 一句话简介（约 30–45 字）。
     links:
       paper: https://...
       code: https://...
     ---
     ```
3. **两库独立维护**：`builder-kb/` 与 `judge-kb/` 之间不互相做相对路径引用。
4. **更新索引并检查**：运行下方脚本更新各级 `README.md`。

### 2. 完成一次 Benchmark 构建或评测后记录实验经验

- 每次完成一次 Benchmark 构建流程后，在 `builder-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md)）。
- 每次完成一次 Benchmark 评测或 Judge 校准流程后，在 `judge-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md)）。
- `<uid4>` 为 4 位随机小写字母或数字（如 `a3f9`），避免同日或并行提交发生文件名冲突；头部只需填 `title` 和 `date`，正文如实记录有效做法与失败踩坑。
- 在经验文档末尾保留 `## 引用文献`（或 `## 5. 引用文献`）小节，逐行以相对链接列出本次实际参考或采纳的笔记（如 `- [EnvOpt](../notes/envopt.md)`），运行 `build_index.py` 后会自动统计并更新 `RANKING.md`。

### 3. 索引同步与检查

所有改动提交前执行：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```
