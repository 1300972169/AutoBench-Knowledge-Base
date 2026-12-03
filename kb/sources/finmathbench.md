---
object_type: SourceCard
id: src-finmathbench
title: "FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance"
short_name: "FinMathBench"
year: 2026
authors_or_org: "Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu"
source_type: data-env-synthesis
domains:
  - finance
raw_categories:
  - "01-财务-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - solvability
  - rule-based-quality
builder_stages:
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 3
  builder: 5
  autoresearch: 2
verification_paradigm: deterministic-code
evidence_level: verified-primary
primary_urls:
  paper: "https://doi.org/10.1609/aaai.v40i37.40358"
  code: "https://github.com/ant-research/FinMathBench"
  blog: ""
  dataset: ""
  social: ""
one_liner: "蚂蚁研究发布的公式驱动金融数学题库生成引擎（AAAI-26），基于 Groovy 表达式执行器实现 Mask-for-Solve 单公式逆向设题、层级 DAG 多公式 N1–N4 组合及可计算性/约束自动化校验。"
status: active
ingested_at: "2026-12-03"
---

# FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance

> **Agent 速览**：Ant Group (`ant-research`) 开源的公式驱动金融数学题合成系统（对应 AAAI-26 论文 `doi:10.1609/aaai.v40i37.40358`）。核心机制分为两阶段：（1）基于 148 条人工金融种子公式构建可执行 Groovy 公式库（L1 139 条 + L2 9 条），通过参数随机采样 + Groovy 约束/值域校验 + **Mask-for-Solve** 遮蔽任意可解变量生成单公式题（N1）与精确程序真值；（2）基于变量量纲/整型/值域匹配构建**层级树状 DAG**，将 N1 题递归合成为 2/3/4 公式链式组合题（N2–N4）并自动重算真值。**注**：本卡片对 GitHub Java 生成器、Prompt 与 Excel 资源完成全量源码级一手核实，AAAI-26 论文评测数字（946 题、40 模型评测等）来源于检索摘要的二级核验。

## 1. 核心问题与方法设计

传统金融数学推理基准（如 FinQA、FinanceMath）依赖人工收集与标注，存在**构建成本高、易受预训练数据污染、难度难以系统可控扩展**三大缺陷。FinMathBench 将“数学公式真值引擎”与“LLM 自然语言场景包装”解耦：

1. **公式库标准化（`FormulaBaseBuilderTask`）**：
   - 从手工整理的种子表 `formula_seed.xlsx`（148 条数据行，覆盖保险、宏观经济、基金、期货、税务、通用财务分析、银行、证券 8 大金融科目）解析出 **L1 基础公式**（`formula_base_l1.xlsx`，139 条）与 **L2 复杂嵌套公式**（`formula_base_l2.xlsx`，9 条，支持 `T_CS_` 累加 / `T_CP_` 累乘 / `T_MAX_` / `T_MIN_` 等 `JoinOperator` 拓扑排序子公式分解）。
   - 每条公式显式定义参数列表 `parameterList`、结果字段 `result`、可解标记 `solvable`（标记哪些变量可被反解）、约束表达式 `constraintList` 以及可执行 `expressionGroovy`。
2. **阶段一：单公式 Mask-for-Solve 设题（`buildN1`）**：
   - 先按约束随机实例化一组完整参数，并用 `ExpRunner`（Groovy `ScriptEngine`）前向算出精确结果，保证所有参数和结果均满足业务上下界、非零与显式约束；
   - 再依次将公式中**任意标记为 `solvable` 的变量**（不仅是等号左侧结果，也包括等号右侧输入变量）设为 `mask=true` 作为待求目标，实现“先有完整精确数值解，再遮蔽任一变量反问”的 **Mask-for-Solve** 范式，从源头杜绝无解或算错真值。
3. **阶段二：层级 DAG 多公式组合（`buildN2` / `buildN3` / `buildN4`）**：
   - 将多道 N1 题目按变量槽位进行递归嵌套替换，生成 N2（双公式）、N3（三公式）与 N4（四公式两层树状 DAG：先将 `q1, q2` 合成子问题 `subQ`，再将 `q3, q4, subQ` 合成最终四公式题），实现多步金融数学推理难度的精确可控扩展。

## 2. 评测机制与验证设计（Judge 视角）

- **开源代码边界澄清**：GitHub 仓库 `ant-research/FinMathBench` 仅开源 **Java 数据生成器（`Data-Generator/`）**、公式库 Excel 与 `paper_samples/` 样例题（N1 30 条、N2 30 条、N3 20 条、N4 10 条），**未包含** 946 题全量测试集与独立模型评测/打分 Harness，不可将其等同于开箱即用的完整评测框架。
- **生成期确定性可解性验证（内建 6 道硬核门禁）**：源码中内置了高度工程化的题目合法性校验链，直接对应 AutoBench 的 `solvability` 与 `rule-based-quality`：
  1. **公式符号完备性检查（`Formula.check()`）**：校验所有参数符号与结果符号均出现在表达式中。
  2. **可执行性验证（`Formula.checkExp()`）**：调用 `ExpRunner.evaluate` 在 Groovy 引擎实跑表达式，过滤 `ScriptException` 或 `null` 结果（标记 `expPass=true` 才允许进入造题）。
  3. **值域与跨变量约束验证**：随机采样循环（最多 500 次重试）强制剔除零值、超界值及不满足 `constraintList`（Groovy 布尔表达式）的参数组合，且计算结果必须落入 `result.withinRange`。
  4. **LLM 文本回检（`getSampleV2` 后置校验）**：LLM 将公式与数值改写为场景题干后，代码强制校验：① `judgeDisplayInQuestion` 防止 LLM 私自把比例小数改成 `%`；② 校验所有 `元` 单位数值（或其千分位格式）原封不动出现在题干中；③ **硬拦截包含“保留”字样的题干**，禁止 LLM 私自添加保留小数位数要求导致与真值精度冲突（全局精度 `Config.ROUND_SIZE = 8`，`BigDecimal` `HALF_DOWN` 去尾零）。
  5. **防歧义精确替换校验（`synthesis`）**：多公式合成时，用 `actualValue.getInQuestion()` 检验被替换数值在主问题文本中**恰好出现一次**，若未出现或出现多次则直接跳过，避免文本替换误伤无关数字。
  6. **合成后重算与约束复验**：用子题真值代入主公式 `context` 重新执行 `ExpRunner.evaluate`，并再次校验主公式 `result` 值域与全部 `constraintList`，全部通过才输出新 `groundTruth`。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **可控抗干扰与多格式包装（`prompt/system.txt` + `mix_items.txt`）**：
  - 先调用 LLM（源码默认配置 `Mistral_MEDIUM_2508`）根据公式生成最多 10 个无关金融干扰名词（`mix_items`），要求在题干中自然植入冗长但**不影响求解路径**的背景干扰信息，且禁止出现公式原文、参数列表或干扰提示；
  - 以 **50% 概率随机注入 Markdown 表格**（如利率表、结算单、多指标财报汇总表），提升表格信息抽取与抗噪难度；
  - 以 **50% 概率随机做“元 → 万元”尺度变换**（`scaleDownBy10000`），测试模型单位换算稳健性。
- **多公式 DAG 槽位匹配与防偏置采样（`QuestionBuilderTask`）**：
  - 合成条件严格校验：主问题 `question0` 的最终目标必须是前向结果字段，子问题求解值 `subValue` 必须与主问题待替换槽位满足同为整型/浮点、同为 `solvable`、非 `%` 单位且 `subValue ∈ [minValue, maxValue]`；
  - 文本衔接采用显式中间变量锚点：将子问题末尾标注 `(将该值记为x0)`，主问题对应槽位替换为 `x0（x0需要通过其他步骤求解得到）`，多段题干以 `\n......\n......\n` 拼接；
  - 通过 `counter` 限制每道 N1 基题在 N2/N3/N4 中的最大复用次数（上限分别为 `3 / 4 / 10`），保证题库分布均衡。

## 4. 关键实验结论与局限 / 边界

- **AAAI-26 论文核心评测结论**（经 `search_web` 二级检索 AAAI-26 公开记录确认，未直接下载 PDF 全文）：
  - 全量基准包含 **946 道题**、跨越 **4 个复杂度等级**（N1–N4），共评测 **40 个 LLM**；
  - 随着关联公式数量增加，模型准确率断崖式暴跌：例如 **GPT-4o** 在 CoT 设置下，准确率从 1 公式题的 **72.9%** 骤降至 4 公式题的 **14.0%**；
  - 揭示大模型金融数学推理三大系统性缺陷：（1）直接数值计算能力薄弱；（2）对标准公式中**常见待求变量存在统计偏置**（反向求输入参数时显著退化）；（3）倾向于错误地“修正”题干中合法但处于极端边界的金融数值。
- **局限与边界（源码审计发现）**：
  1. **拼接文本略显模板化**：多公式合成使用固定占位符 `x0（x0需要通过其他步骤求解得到）` 与省略号硬拼接，并非完全自然的端到端业务叙事，且 `buildN3` 源码第 552 行存在一处笔误 `if (i == j || i == k || i == j)`（漏判 `j == k`）。
  2. **纯中文语境与无工具/单轮局限**：Prompt 与种子公式均为中文，侧重纯数学公式计算与抗干扰信息抽取，未涉及真实工具调用、开放式财报理解或多文件交付。
  3. **资源开放不完整**：开源仓库仅含生成器与 90 条样例题（`paper_samples/`），不含论文全部 946 题与评测打分脚本。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **`solvability`（$s^{(3)}$ 生成期可计算性门禁清单）**：可直接提炼为数值/计算类题目的自动化核验规则——① 题干数值逐项存在性与单位一致性检查（严防 LLM 擅自把小数改 `%` 或改量纲）；② 禁含与标准答案精度冲突的舍入指令；③ 跨变量物理/业务约束断言复跑。
- **反捷径诊断维度**：其“反向遮蔽非常规变量（Mask-for-Solve）”与“合法极端值保留”设计，可转化为 Judge KB 审查数学题是否易被训练先验背答案的检查项。

### 对 Builder KB 的可迁移资产
- **`ground-truth`（公式先验反向设题 + 程序化精确真值）**：先用确定性代码引擎（Groovy/Python/SymPy）实例化参数并算出 8 位高精度真值，再由 LLM 仅承担“外衣叙事包装 + 表格化 + 干扰项注入”，并辅以后置正则硬校验，是构建零算术错误、抗污染可计算基准的黄金配方。
- **`difficulty-scaling`（DAG 复合难度爬坡 + 单位/模态扰动）**：通过树状 DAG 组合原子题（N1→N4）同时控制基题复用上限，外加 50% 概率 Markdown 表格注入、50% 单位尺度变换（元→万元）与无关金融名词干扰，可低成本按需拉高题目区分度，打破单步计算题饱和。

### 对 Auto-Research 闭环的启示
- **动态无污染题目再生器**：公式库 + 参数随机化 + DAG 组合本质上是“参数化基准生成器（Parametric Benchmark Generator）”，支持在 Auto-Research 迭代中针对模型暴露的薄弱子公式或变量方向（如反向求解、多步链式传递）按需再生无污染新题。

## 6. 原始资料与溯源

- 原始收集表：[01-财务-Benchmark.md](../../Benchmark-Collection/01-财务-Benchmark.md)（序号 2）
- 代码与公式资源（一手源码审计）：https://github.com/ant-research/FinMathBench
- 论文（AAAI-26，DOI 元数据及公开摘要核验）：https://doi.org/10.1609/aaai.v40i37.40358
