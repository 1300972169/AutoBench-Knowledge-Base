---
object_type: SourceCard
id: src-deepsearchqa
title: "DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents"
short_name: "DeepSearchQA"
year: 2026
authors_or_org: "Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)"
source_type: benchmark
domains:
  - retrieval
  - long-horizon
  - general
raw_categories:
  - "12-知识检索-Benchmark"
kb_target:
  - judge
  - builder
judge_dimensions:
  - question
  - rubric
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - ground-truth
  - difficulty-scaling
relevance_scores:
  judge: 5
  builder: 4
  autoresearch: 3
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2601.20975"
  code: "https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md"
  blog: "https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/"
  dataset: "https://huggingface.co/datasets/google/deepsearchqa"
  social: ""
one_liner: "Google DeepMind 提出的 900 题因果链式多步查全基准（65% 为集合型答案），用集合 F1 与四类互斥状态（含“含多余项对冲”诊断）刻画深度研究 Agent 的召回-精度与停止准则瓶颈。"
status: active
ingested_at: "2026-12-03"
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

> **Agent 速览**：现有深度搜索基准（SimpleQA、HLE、BrowseComp）普遍采用“单答案（needle-in-a-haystack）”形式以换取低成本客观判分，造成严重的**完备性盲区（Comprehensiveness Gap）**。DeepSearchQA 由 Google DeepMind 构建，包含 **900 道覆盖 17 个领域的专家手写多步因果链检索题**，其中 **65% 要求输出完整答案集合（Set Answer）**（且推理时严禁向模型泄露题型），强制检验系统性跨源汇集、实体消歧去重与开放空间停止准则（Stopping Criteria）三大高阶能力。采用 **Gemini 2.5 Flash 结构化 JSON 语义匹配 + 确定性集合 F1 与四分类诊断**（尤其独立拆分 `Correct with Extraneous Answers` 捕捉“撒大网对冲”作弊行为）；即便最强的 Gemini Deep Research Agent 集合 F1 达 81.90%，严格全对率（Fully Correct）仍仅 **66.09%**，暴露出约 13–15 个百分点的“最后一英里”鸿沟。

## 1. 核心问题与方法设计

传统事实性与深搜基准存在明显范式失衡：单点短答案基准（SimpleQA、GAIA、HLE、BrowseComp）虽易于自动判分，却只激励“精度优先、找到即停”的搜寻路径；而长报告评估（FActScore、LongFact、VERISCORE、DeepResearch Bench）则面临高昂人工核验或主观 LLM Judge 成本。

DeepSearchQA 在两者之间开辟了**“客观可验证的完备集合答案（Exhaustive Answer Set）”**中间范式，专攻三大被现有基准忽略的核心能力：
1. **系统性跨源汇集（Systematic Collation）**：需访问大量异构网页并组装主清单，没有任何单一页面包含完整答案。
2. **实体消歧与去重（Entity Resolution / De-duplication）**：识别不同表面形式指向同一实体的候选答案，避免重复计数拖垮 Precision。
3. **认知不确定性下的停止准则推理（Stopping Criteria）**：在开放检索空间无显式终止信号时，区分“尚未搜到（absence of evidence）”与“确实不存在（evidence of absence）”。

所有题目被构造为**因果依赖链（Causal Chain）**：下一步搜索依赖上一步筛选得到的实体集合（例如先按 2023 房价筛城市 → 再按绿地率取 Top 5 → 再按就业率取 Top 3 → 再剔除清洁空气区），同时通过**严格结果导向（Outcome-based）**评估，不限定 Agent 内部架构与搜索轨迹。

## 2. 评测机制与验证设计（Judge 视角）

DeepSearchQA 将评判拆解为**“LLM 语义原子对齐 + 确定性集合代数聚合”**两步，并配合极严苛的 Harness 工程规范（参见论文 §3 与 Google `gbench/docs/evals/deepsearch_qa.md`）：

1. **结构化 JSON 语义对齐（LLM-as-a-Judge）**：
   - 官方强制规定使用 **`gemini-2.5-flash`** 零样本评测（无额外 `generation_config`，采用默认采样；数据集卡明确警告更换评判模型或 Prompt 会导致统计显著偏差）。
   - Judge Prompt（Appendix A）接收 `User Prompt`、`Prompt Type`（`Single Answer` 或 `Set Answer`）、`Correct Answer` 与 `AI Response`，强制输出嵌套 JSON `Answer Correctness`：
     - `Explanation`：引用回答与真值片段说明理由；
     - `Correctness Details`：字典，键为每个标准答案元素，值为布尔量（语义等价即可，不要求逐字匹配）；
     - `Excessive Answers`：字符串列表，列出回答中包含但不在标准答案集合中的多余/幻觉项。
2. **双层聚合指标：连续 F1 + 四类互斥集合诊断**：
   - 设模型提交去重答案集为 $S_i$，真值集为 $G_i$：
     - 连续指标：$P_i = \frac{|S_i \cap G_i|}{|S_i|} = \frac{\text{found}}{\text{found}+\text{excessive}}$，$R_i = \frac{|S_i \cap G_i|}{|G_i|} = \frac{\text{found}}{\text{expected}}$，$F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$（论文将全集平均 $F_1$ 作为核心排序指标，Kaggle 榜单主指标为 `Fully Correct` 率及 95% CI）。对单答案题，F1 退化为 0/1 精确匹配。
     - **四类互斥诊断状态（防刷分关键设计）**：
       1. **Fully Correct（$S_i = G_i$）**：$R_i=1.0$ 且 $P_i=1.0$，零遗漏且零幻觉；
       2. **Fully Incorrect（$S_i \cap G_i = \emptyset$）**：未命中任何一项，反映搜索链路彻底跑偏；
       3. **Partially Correct（$\emptyset \neq (S_i \cap G_i) \subset G_i$）**：仅存在集合题，反映长尾实体漏召回（under-retrieval）；
       4. **Correct with Extraneous Answers（$G_i \subset S_i$）**：全召回（$R_i=1.0$）但掺入多余错误项（$P_i < 1.0$），精准捕获两类 **Hedging（对冲）失败模式**：单答案题中的“冲突回避/热门偏置”（如问澳洲首都答“Canberra or Sydney”直接判错），以及集合题中的“分类漂移/邻近联想”（如列太阳系行星顺手带入冥王星）。
3. **防信息泄漏与边界工程防护（`gbench` 规范）**：
   - **推理期隐藏 `answer_type`**：官方明确禁止在推理 Prompt 中告知模型本题是单答案还是集合答案，防止模型据此投机切换停止策略。
   - **空集合与 `None` 解析陷阱**：数据集中有 4 道集合题的字面标准答案是 `"None"`（无任何满足条件的对象），`gbench` 特别强调必须用 Python 原生 `csv` 模块读取，避免 `pandas` 将 `"None"` 静默解析为 `NaN` 导致判分崩溃。
   - **评测基建异常与模型失败严格分离**：`gbench` 明确区分“模型返回空文本”（直接记 Fully Incorrect、F1=0）与“Judge 输出非法 JSON / Judge 宕机 / 搜索后端故障 / 工具循环中途接口报错”（标为 `HARNESS_ERROR` 或 `unparsed` 并从指标分母剔除，标记 `leaderboard_comparable: false` 并逐项写明不可比原因，例如使用 Gemini grounded search 替代原生 Google Search 会混入辅助模型自身的研究能力）。

## 3. 任务/环境与数据构造机制（Builder 视角）

1. **数据集规模、时间锚定与领域覆盖**：
   - 共 **900 题**（`DSQA-full.csv`，Apache-2.0），横跨 **17 个领域**（Politics & Government、Finance & Economics、Science、Health、History、Geography、Media 等，分布均衡防领域过拟合），其中 **65% 为 Set Answer**（含枚举 Enumeration 与多子问复合 Composite），35% 为 Single Answer（高冷门度或网页证据冲突）。
   - **抗漂移时间锚定设计**：所有 Prompt 显式锚定历史年份或权威静态数据源（如 CDC 2019–2020、2020 Census、World Bank 2023、Eurostat 2022、官方财报截至 2010 年 3 月 31 日、Statistics Canada 2016），最大程度降低实网数据随时间变动造成的真值失效。
2. **三轴认知复杂度分类法（Task Complexity Taxonomy, Table 2）**：
   - **Structured Retrieval（"The Search"）**：从线性事实检索升级为**依赖图检索（Dependency Graph Retrieval）**，需按因果链多步跳转。
   - **Context Management（"The Assembly"）**：从短文抽取升级为跨多文档/海量上下文的全局状态维护与拼装。
   - **Logical Reasoning（"The Thinker"）**：从简单聚合升级为多源交叉交集（$A \cap B \cap C$）、数值比例计算与排他性约束求解。
3. **三阶段独立交叉核验流水线（Quality Verification Protocol）**：
   - **Phase 1 — Independent Research**：3 名独立评审员在**不看原始答案**的前提下各自独立检索解题；
   - **Phase 2 — Verification & Comparison**：将独立检索结果与出题人提交的真值交叉比对；
   - **Phase 3 — Conflict Resolution**：任何分歧均进入仲裁阶段，判定是原答案需修正、评审员出错，还是题干本身存在歧义——**所有存在歧义的题目在此阶段被直接剔除**。
4. **测试环境协议**：
   - 开放实时互联网（原版评估采用 Gemini `google_search` 原生搜索工具，无轮次上限、无强制截断 `max_output_tokens`，仅受模型上下文窗口约束；由 Kaggle 独立托管官方评测与排行榜）。

## 4. 关键实验结论与局限 / 边界

### 核心实验结论（Table 4，Kaggle 独立评测）
1. **迭代型深研 Agent 显著领先单体推理模型，但“最后一英里”鸿沟普遍存在**：
   - **Gemini Deep Research Agent**：Fully Correct **66.09% ± 3.16**，Fully Incorrect **9.95% ± 2.00**，Extraneous 10.30%，集合 **F1 = 81.90%**；
   - **GPT-5 Pro High Reasoning**：Fully Correct **65.18% ± 3.11**，Fully Incorrect 14.13%，Extraneous 8.12%，**F1 = 78.98%**；
   - **GPT-5 High Reasoning**：Fully Correct 59.41%，F1 = 73.24%；**Gemini 3 Pro Preview**：Fully Correct 56.56%，F1 = 76.86%；
   - 中坚梯队明显滑坡：**o3 Deep Research**（44.24% / F1 66.45%）、**o4 Mini Deep Research**（40.36% / F1 61.76%）；
   - Claude 4.5 系列与轻量模型断崖下跌：**Gemini 2.5 Flash**（25.92% / Fully Incorrect 45.27% / F1 42.99%）、**Claude 4.5 Opus**（24.01% / F1 40.20%）、**Claude 4.5 Sonnet**（16.04% / F1 27.85%）、**Claude 4.5 Haiku**（12.78% / F1 22.24%）。
   - **13–15 分“最后一英里”差距**：顶尖系统 F1 与严格全对率之间存在 13–15 个百分点落差，根因正是长尾漏检（under-retrieval）与停止失灵导致的过度输出（over-retrieval / hedging，如 Gemini Deep Research 与 o3 Deep Research 的 Extraneous 率高达 10.30% 与 11.74%）。
2. **硬推理阈值（Step-Function Drop）与测试时扩展收益**：
   - 降级到更小/更便宜模型并非线性折损，而是**阶跃式崩溃**（轨迹发散导致 Fully Incorrect 飙升近 5 倍至 45%+）。
   - 相反，对 Gemini Deep Research 增大测试时采样次数 $n$，Fully Correct 率可从 $n=1$ 的 **67.18%** 单调提升至 $n=2$ 的 **74.51%**、$n=4$ 的 **81.72%**、$n=8$ 的 **85.71%**。
3. **典型顶尖模型失效模式（Table 5）**：
   - **定量估算幻觉**：筛出正确国家集合却查不到精确吨位，靠“保守估计”瞎排序；
   - **工具能力受限早停**：发现关键数据仅以 Excel 下载形式提供，GPT-5 Pro 因无法打开 Excel 直接停搜，而 Gemini 尝试寻找替代来源；
   - **约束过滤与停止准则失效**：找齐基础列表后未能按否定约束（“never held the position...”）逐条过滤。

### 局限与边界
- **纯结果黑盒评估**：不记录也不评估中间搜索轨迹，难以区分“严谨推理”与“侥幸蒙对/低效瞎搜”；也无法细粒度归因检索失败 vs 推理失败 vs 汇总失败。
- **实时网页静态假设脆弱性**：虽采用时间锚定，但源网站下线、改版或搬迁仍会导致真值腐化，需持续人工维护；同时也无法评估“突发实时新闻”类动态列表任务。
- **等权集合假设**：当前对集合中所有元素等权计分，未区分“核心项”与“边缘项”分级相关性。
- **跨 Harness 不可比风险**：`gbench` 明确披露，搜索工具后端（原生 Google Search vs Gemini Grounded Search）、Judge 模型版本与采样温度差异都会显著改变分数，缺乏像 BrowseComp-Plus 那样的固定离线语料隔离。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **四分类集合诊断专治“撒大网对冲（Hedging）”作弊（`rubric` / `rule-based-quality`）**：对集合型或列表型交付任务，绝不能只测 Recall 或笼统 LLM 打分；必须拆解为 `Correctness Details`（逐项布尔核验）+ `Excessive Answers`（多余项列表），联合报告连续 F1 与 `Correct with Extraneous Answers` 率，同时把“单答案给多候选”直接判为未消歧失败。
- **隐藏题型元信息防策略投机（`rule-based-quality`）**：评测协议中严禁向被测 Agent 泄露 `answer_type`（单选/多选/是否空集），否则模型可直接依据元信息作弊调整停止阈值。
- **边界值与基础设施故障隔离清单（`rule-based-quality`）**：(1) 警惕 `"None"` / 空集作为合法标准答案被 `pandas` 误转 `NaN` 的静默评分 Bug；(2) 严格分离“模型空输出（计 0 分）”与“搜索后端/裁判 API 故障（移出分母并标 `HARNESS_ERROR`）”；(3) 固定 Judge 模型版本并记录 `leaderboard_comparable_reason` 审计差异。

### 对 Builder KB 的可迁移资产
- **因果依赖链 + 多约束交集造题范式（`task-framing` / `difficulty-scaling`）**：通过把任务设计为多阶段筛选管道（Filter A → Rank Top-k B → Filter C → Exclude D，或跨权威站点求 $A \cap B \cap C$ 交集），天然拉高多步上下文状态维护与长尾查全难度，打破单点事实题的饱和天花板。
- **时间锚定 + 权威信源指定（`ground-truth`）**：在不得不基于实时开放网页设题时，强制在题干中锁定历史统计周期（如 2020 人口普查、2023 世界银行数据）并显式指定唯一权威信源，大幅降低多源口径冲突与时间漂移。
- **盲测三审 + 分歧剔除协议（`ground-truth` / `probe-filtering`）**：由 3 名评审员在盲视参考答案下独立解题并与原始真值比对，凡因题干歧义引发分歧者直接淘汰；确保每道保留题具备唯一、客观、可复现的集合真值。

### 对 Auto-Research 闭环的启示
- **测试时采样与多源验证闭环的量化杠杆**：DeepSearchQA 的 $n=1 \to 8$ 扩展曲线（67.18% → 85.71%）与“最后一英里”精度-召回张力表明，在 Auto-Research 的自动检索/调研子系统中，单次线性搜索难以逼近完备边界；引入多路径采样聚合 + 显式“停止准则/否定约束复核器”是突破 ~66% 全对率瓶颈的高回报研究假设。

## 6. 原始资料与溯源
- 原始调研汇总条目：[12-知识检索-Benchmark.md](../../Benchmark-Collection/12-知识检索-Benchmark.md)（序号 2，DeepSearchQA）
- 论文（arXiv 2026）：<https://arxiv.org/abs/2601.20975>
- Google 官方发布博客：<https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- 官方数据集与 Kaggle 榜单：<https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google `gbench` 评分与协议工程文档：<https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
