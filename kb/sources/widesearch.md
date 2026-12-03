---
object_type: SourceCard
id: src-widesearch
title: "WideSearch: Benchmarking Agentic Broad Info-Seeking"
short_name: "WideSearch"
year: 2025
authors_or_org: "Ryan Wong, Jiawei Wang, Yang Wang, Ke Wang et al. (ByteDance Seed)"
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
  - calibration
builder_stages:
  - task-framing
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 3
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2508.07999"
  code: "https://github.com/ByteDance-Seed/WideSearch"
  blog: "https://widesearch-seed.github.io/"
  dataset: "https://huggingface.co/datasets/ByteDance-Seed/WideSearch"
  social: ""
one_liner: "字节跳动 Seed 提出的 200 题中英双语大规模结构化查全基准，要求输出严格 Markdown 表格并采用“主键语义对齐 + 列级规则/LLM 混合判分”（与专家一致率 ≥97.8%），揭示当前顶尖搜索 Agent 整表成功率仅 ≤5.1%。"
status: active
ingested_at: "2026-12-03"
---

# WideSearch: Benchmarking Agentic Broad Info-Seeking

> **Agent 速览**：与聚焦“找隐蔽单事实”的 DeepSearch（BrowseComp）和聚焦“写深度长报告”的 DeepResearch（DeepResearch Bench）正交，WideSearch 定义了第三类高频真实痛点——**“宽搜索（WideSearch / Broad Info-Seeking）”**，即规模庞大、重复繁琐、要求零遗漏零错漏的结构化信息汇集任务。基准包含 **200 道源自真实用户需求的中英文任务**（中英各 100 题，覆盖 18 个主题；平均单题人工耗时 2.33 小时、需查阅 44.10 个独立网页、中文均值 2,001.2 个 / 英文均值 938.6 个原子单元格）。评测采用**“语法强校验 → LLM 列名与主键语义映射对齐 Join → 列级混合核验（精确/数值/日期/URL 规则 + 按列批处理 LLM Judge）”**流水线，在 5 阶段质控中强制将自动评判与人类专家一致率校准至 **> 95%**（最终实测 97.8%–98.3%）。即便最强的 Multi-Agent 框架，整表成功率（Avg@4 SR）也仅 **5.1%**（单人人类基线 20.0%），且测试时采样扩至 128 次时 Item F1 逼近 80% 但整表 Pass@128 仍不足 20%，揭示“大规模原子查全与零失误约束”是当前 Agent 的深层结构性短板。

## 1. 核心问题与方法设计

作者在二维坐标（**Scope：Narrow vs Broad** × **Nature of Answer：Objective Facts vs Subjective Insights**）上将搜索 Agent 评测清晰划分为三象限：
- **DeepSearch（如 BrowseComp）**：窄范围、客观事实，解决 *“我找不到（I can't find it）”* 的深层推理寻宝问题；
- **DeepResearch（如 DeepResearch Bench）**：广范围、主观洞见，解决 *“我写不好（I can't write it well）”* 的长报告综合分析问题；
- **WideSearch（本文）**：广范围、客观事实，解决 *“我能做但量太大太繁琐（I could do it, but the sheer volume is overwhelming）”* 的大规模原子事实采集与结构化编排问题。

**形式化任务定义**：每道题由二元组 $(Q, S)$ 构成，其中 $Q$ 为自然语言宽搜索查询，$S = \{C_1, \dots, C_m\}$ 为预定义 Markdown 表格列头 Schema（含严格输出格式与缺失值约定，如 `"NA"`）。Agent 需在实时 Web 环境下完成两大子挑战：(1) **实体集完备发现（Entity Set Identification）**，找齐满足条件的所有实体 $E = \{e_1, \dots, e_n\}$；(2) **属性逐格填充（Attribute Filling）**，填满 $n \times m$ 表格 $T_{\text{agent}}$。

## 2. 评测机制与验证设计（Judge 视角）

WideSearch 的混合表格自动评测体系（论文 §3.5、Appendix D 及 `src/evaluation/evaluation.py`）是结构化交付物评判的标杆设计：

1. **三阶段自动评判流水线**：
   - **Stage 1 — 语法与列结构强校验**：严格校验输出能否解析为合法 Markdown 表格，以及列名集合与 `required_columns` 是否数量与语义一致；若无法解析或缺失列，**直接判 0 分**。对于语义等价但表面字符略有差异的列名（如大小写、Markdown 修饰），先经标准化再调用 `Mapping Prompt` 做语义列名重命名对齐。
   - **Stage 2 — 标准化与主键语义 Join 对齐（Normalization & Alignment）**：每张真值表预先标注了唯一主键列 `unique_columns`（单列或复合列，且在任务 Prompt 中通过 one-shot 示例约束）。先做去空白/符号标准化，再用 LLM `Mapping Prompt` 将预测表主键实体值语义映射到真值主键词表（非位置对齐，仅映射语义等价实体，防误配），随后执行标准表 Join 操作，从而精确切分出匹配行、False Positives（多出实体）与 False Negatives（遗漏实体）。
   - **Stage 3 — 按列配置的混合单元格核验（Hybrid Item-level Scoring）**：对每对 Join 对齐的行，按该列预先标注的验证器类型分别评分：
     - **规则型验证器**：`exact_match`（精确字符串）、`number_near`（数值容差近似）、Date Matching（等价日期格式标准化）、URL Matching（链接规范化校验）；
     - **列级批处理 LLM-as-a-Judge**：仅用于翻译别名、场所名称等高词面变体列；每个需语义评判的列带有**列专属评分细则（column-specific criterion）**，为提速降本采用**按列批量逐项推理输出 0/1 JSON**，默认 Judge 为 `GPT-4.1-2025-04-14`。
2. **三粒度指标 × 三种多次采样聚合**：
   - **Success Rate（SR）**：整表完全匹配（内容与结构零遗漏、零多余、零错误），极其严苛；
   - **Row-level F1（Precision / Recall / F1）**：以“整行实体记录”为原子单元，衡量完整记录召回与精准度；
   - **Item-level F1（Precision / Recall / F1）**：以“单个单元格（multiset）”为原子单元，捕捉部分完成度；
   - 每题独立运行 $N=4$ 次（测试时扩展实验至 $N=128$），同时报告 **Avg@N**（稳定均值）、**Pass@N**（SR 峰值）与 **Max@N**（Row/Item F1 峰值）。
3. **跨裁判模型与人类专家一致性校准（Section 4.3, Table 3）**：
   - 随机抽取 200 份商业系统回答（每题 1 份），由人类专家做单元格级精标，评测四种不同裁判模型驱动下的流水线与人工一致率：**OpenAI o4-mini 98.3%**、**Gemini 2.5 Pro 98.1%**、**GPT-4.1 98.0%**、**Doubao-Seed-1.6 (Non-Thinking) 97.8%**，证实评分体系高度稳定且不依赖特定推理裁判。

## 3. 任务/环境与数据构造机制（Builder 视角）

WideSearch 的核心壁垒在于其**六大设题原则**与**五阶段漏斗式质控构造流水线**（Figure 3）：

1. **六大设题原则**：高搜索量与广度、时间与语境不变性（静态历史事实）、客观可验证、公开可检索、强依赖外部搜索工具、跨行业场景多样性。
2. **五阶段数据构造与校验漏斗**：
   - **Stage 1 — 真实需求采集与结构化重构**：从真实用户查询池中筛选具备宽搜索潜力的需求，由标注员消除歧义、补全约束并定义明确表格 Schema 与格式化要求（如泰勒·斯威夫特 2010–2025 全部 533 场演唱会清单）。
   - **Stage 2 — 专家穷举标注与过程指标采集**：人类标注员联网穷举编制金标准答案表，并同步记录 4 项复杂度代理指标：总耗时、搜索查询数、关键词序列、查阅的独立网页数（最终真值表需多名标注员多轮交叉校验）。
   - **Stage 3 — 闭卷参数记忆过滤（Parametric Knowledge Filtering）**：将候选题目直接发给一组无搜索工具的强 LLM，**只要任意一款闭卷模型能完整答对，立即淘汰该题**，强制确保工具依赖。
   - **Stage 4 — 量化难度剪枝（Difficulty-Based Pruning）**：基于 Stage 2 采集的人工实测指标设硬门槛——**凡人工耗时 < 10 分钟或查阅独立网页 < 10 个的简单题一律剪除**。
   - **Stage 5 — 裁判-人类双向闭环迭代校准（Iterative Refinement & Validation）**：对暂定题库先抓商业 Agent 回答，并行运行自动评判流水线与人类专家打分；**若某题自动评分与人工评分相似度低于 95%，立即打回修订题干、真值表或列评分规则**，直至全库每道题都通过 ≥ 95% 的判分对齐门槛！
3. **最终数据规模与实测复杂度（30 人双盲人工研究，100 题抽样）**：
   - **200 题**（中英各 100 题），均衡覆盖 **18 个领域**（艺术文化、商业金融、教育、政务、社会学、科技、体育、医疗、法律、交通等）。
   - **人工完成耗时**：均值 **2.33 小时/题**（英文 2.29h，中文 2.37h）；
   - **查阅独立网页数**：均值 **44.10 页/题**（中文 48.74 页，英文 39.46 页）；
   - **答案数据规模（行 × 列单元格数）**：中文均值 **2,001.2** 项，英文均值 **938.6** 项（部分题目超 5,000 个事实单元格）。

## 4. 关键实验结论与局限 / 边界

### 核心实验结论（Tables 2 & 5, Figure 7）
1. **整表零失误极难：顶尖 Agent 仅 ≤ 5.1%，单人人类仅 20.0%**：
   - **Single Agent（配 Bing Search + 网页阅读工具，Avg@4）**：OpenAI o3 领跑，SR **4.5%**（Pass@4 9.0%）、Row F1 **34.0%**、Item F1 52.6%；Claude Sonnet 4 (Thinking) SR 2.3%、Item F1 **57.9%**；Doubao-Seed-1.6 (Thinking) SR 2.6%；Gemini 2.5 Pro SR 1.5%；Kimi K2 SR 1.1%；DeepSeek-R1 SR 0.4%。
   - **Multi-Agent 框架（主 Agent 拆解聚合 + 并行 Sub-Agent 搜索）全线超越单 Agent**：OpenAI o3 升至 SR **5.1%**（Pass@4 9.5%）、Row F1 **37.8%**、Item F1 57.3%；Claude Sonnet 4 (Thinking) SR 3.6%、Row F1 **38.5%**（Max@4 52.2%）、Item F1 **62.2%**（Max@4 **73.1%**）；Kimi K2 SR 1.1% → 3.0%、Item F1 54.4% → 61.2%。同时工具调用显著增多（搜索调用从 8–22 次增至 21–52 次）。
   - **商业端到端网页浏览模式**：Gemini 2.5 Pro SR 4.3% / Item F1 59.1%；OpenAI o3 SR 3.0%；Claude Sonnet 4 SR 2.5%。论文同时发现专用 DeepResearch 商业产品普遍**不服从单表指令**，倾向输出带多张表的长篇报告，无法直接程序化验收。
   - **单人人类基线（20 题随机抽样，不限时且可用任何 AI/搜索工具）**：整表 SR 仅 **20.0%**，Row F1 **69.2%**，Item F1 **82.4%**；唯有**多人交叉验证**才能逼近 100% 整表正确率。
2. **Recall 远低于 Precision，测试时扩展揭示核心瓶颈（Section 5.1 & 6）**：
   - Table 5 显示所有模型在中英子集上均为“Precision 显著高于 Recall”（如单 Agent Claude Sonnet 4 英文 Item Precision 69.83% vs Item Recall 59.67%），**查全不足（Inadequate Recall）是首要短板**。
   - Kimi K2 单 Agent 测试时扩展（$N = 1 \to 128$，Figure 7）：Item F1 (Max@128) 飙升至 **~80%**，说明“找到任意单个事实并不难”；但整表 SR (Pass@128) 仍 **< 20%**——因为 5,000 格里只要错/漏/多 1 格即整表失败，单纯靠单 Agent 暴力重试无法解决系统性完备性。
3. **两类八种系统性失败模式（Section 5 & Appendix E）**：
   - **高阶 Agent 能力缺陷**：(1) **查询拆解不完整**（只搜出大学榜单却忘了追查申请截止日期和费用）；(2) **缺乏反思与迭代改写**（宽泛查询只返回非洲大区聚合 GDP，不改为按国遍历就直接放弃）；(3) **证据误归因**（把休斯顿大学 `cive.uh.edu` 的 GPA 3.0 误填到哈佛大学行）；(4) **搜索失败后参数幻觉**（查不到 2025 年 6 月公园票价，不写 `"NA"` 而编造 `$15`）。
   - **基础执行失败**：工具参数格式错误、Markdown 表格格式违约、上下文超长截断、因任务量大直接拒答或反问缩小范围。

### 局限与边界
- **依赖实时外部搜索引擎（Bing API）**：未固定离线语料快照，不同时期网页变动与搜索 API 差异仍会影响跨时间复现。
- **SR 指标过于极端且受单格噪声放大**：在数千单元格规模下，任何 1 个事实微小瑕疵即令 SR 归零，实际跟踪模型进步必须配合 Row F1 与 Item F1 联看。
- **表结构假设较强**：依赖预定义唯一主键（`unique_columns`）和严格单表 Markdown 输出，不涵盖非结构化多实体关系或动态多表交付场景。
- **LLM 语义映射与裁判依赖**：尽管验证与人工一致率达 97.8%–98.3%，主键实体对齐与非规则列评判仍依赖外部 Judge API（GPT-4.1）。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **“逐题 Judge-Human ≥95% 对齐闭环”作为造题出厂门禁（`calibration` / `rubric`）**：WideSearch Stage 5 提供了一个极强可复用的校准协议——不要等全库造完再事后算整体相关系数，而是在每道题定稿前就用真实 Agent 跑出样本，对比自动评分器与人工评分，凡单题一致率 < 95% 即**反向修改题干表述、真值或评分细则**，将评判歧义消灭在入库之前。
- **混合判分路由：主键语义 Join + 列级分治验证器（`rubric` / `rule-based-quality`）**：对表格/清单类结构化交付物，最佳实践不是把整张表扔给 LLM 整体打分，而是：语法强校验（不合语法即 0 分）→ LLM 仅做列名与主键词表映射 → 确定性 Join 对齐 → 能用规则（Exact / Numeric Tolerance / Date / URL）的列绝不用 LLM，仅对高词面变体列按列批处理调用带专属 Criterion 的二元 LLM Judge。
- **三粒度解耦指标防饱和与防盲区（`rubric`）**：同步输出“严格整表 SR（防高分饱和）+ 实体行 F1 + 原子项 F1（提供平滑梯度信号）”以及 `Avg@N / Pass@N / Max@N`，兼顾科研诊断灵敏度与工程可靠性底线。

### 对 Builder KB 的可迁移资产
- **四重硬过滤漏斗（`probe-filtering` / `difficulty-scaling`）**：(1) 真实用户需求去歧义重构 → (2) 闭卷强模型零工具测试（任一闭卷模型答对即淘汰，杜绝参数记忆题）→ (3) 基于人类实测过程指标的量化剪枝（耗时 < 10 分钟或查阅网页 < 10 个直接剔除）→ (4) 裁判一致性回炉修订。
- **“广度×客观原子性”抗饱和造题策略（`difficulty-scaling` / `task-framing`）**：当“深度推理单题”容易被强推理模型刷高分时，转向大规模并行实体枚举 + 多属性结构化填充，可将单题有效信息量拉升至 1,000–2,000 原子单元格，使 SOTA 模型整表成功率压至 ~5% 的极大 headroom，且每个单元格仍保持客观可验。
- **高难度真值构造必须“多人交叉核验”而非单人标注（`ground-truth`）**：实验证明单名人类标注员在宽搜索任务上的整表成功率也只有 20%，因此 Builder 在构造大规模查全真值时，必须采用双人/多人独立搜索 + 差分比对 + 多轮交叉验证，或引入程序化辅助核验。

### 对 Auto-Research 闭环的启示
- **Multi-Agent 分治 + 交叉验证架构的实证优先级**：测试时单 Agent 刷到 $N=128$ 次仍跨不过 20% 整表门槛，而最朴素的“主 Planner + 并行 Sub-Agent”架构已在所有模型上稳定涨点；在 Auto-Research 框架设计中，面向大规模文献/数据采集任务应优先探索“并行采集 + 独立核查员交叉验证 + 来源归属校验（防休斯顿大学误归哈佛）”的多智能体协同闭环。

## 6. 原始资料与溯源
- 原始调研汇总条目：[12-知识检索-Benchmark.md](../../Benchmark-Collection/12-知识检索-Benchmark.md)（序号 3，WideSearch）
- 论文（arXiv 2025）：<https://arxiv.org/abs/2508.07999>
- 项目主页与数据：<https://widesearch-seed.github.io/> · <https://huggingface.co/datasets/ByteDance-Seed/WideSearch>
- 官方评测代码仓库：<https://github.com/ByteDance-Seed/WideSearch>（含 `src/evaluation/evaluation.py`）
