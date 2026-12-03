---
object_type: BuilderPattern
id: bkb-multi-source-asymmetry-and-cross-verification
title: "多源信息差设题与交叉池化核验（Multi-Source Asymmetry & Cross-Verification）"
stage: ground-truth
priority: P0
weight: 0.93
confidence: high
status: active
applicable_domains:
  - retrieval
  - cowork
  - multimodal
  - finance
  - code
  - general
trigger_conditions:
  - "需要构建跨文档、跨服务、跨模态或多跳检索的高难度真实任务，且没有任何单一页面/工具包含完整答案"
  - "在大规模语料或开放检索空间构造真值证据集时，面临单检索器抽样空洞（Sampling Holes）或单人标注漏查率过高（如整表仅 20%）"
  - "需要严格验证封闭语料内所有推理链与原子要点均 100% 有据可查、零外部隐性依赖"
sources:
  - src-browsecomp-plus
  - src-freshstack
  - src-vidore-v3
  - src-widesearch
  - src-deepsearchqa
  - src-coworkenv
  - src-frontiercowork
  - src-agenticrl-bench
related_judge_patterns:
  - jkb-oracle-solvability-and-nugget-support-gate
  - jkb-equivalence-and-bidirectional-verifier-audit
  - jkb-hybrid-code-and-agent-judge-routing
  - jkb-atomic-checklist-and-weighted-rubric
last_updated: "2026-12-03"
---

# 多源信息差设题与交叉池化核验（Multi-Source Asymmetry & Cross-Verification）

> **一句话原则**：在设题端人为构造**跨系统/跨模态/跨角色的信息差**（迫使 Agent 必须多跳整合而非单点检索）；在定标端**合法利用已知答案做多异构模型 Oracle 反向池化 + 高召回预筛 + 多人盲测/Span 强制交叉核验 + 全要点可支撑硬门禁**，杜绝“孤证不可解”与“单人漏标真值失准”。

## 核心合成原理

开放检索、多服务协同与多模态企业 RAG 造题面临一对根本张力：**对 Solver 要极力制造跨源信息分散与干扰（高难度），但对 Ground Truth 又必须保证证据链 100% 闭环完备且无单源偏置（高可信）**。直接靠单名标注员手搜或靠单一神经检索器建库都会彻底崩盘——[WideSearch](../../../notes/widesearch.md) 实测单名不限时且可用 AI 工具的人类在宽搜索上整表成功率也仅 **20.0%**；[FreshStack](../../../notes/freshstack.md) 实测在 Oracle 检索下纯词法 **BM25 在全部 5 个技术域的 `α-nDCG@10` 上均反超所有大型稠密神经检索器**，省略词法检索会留下严重的“评测池空洞（Sampling Holes）”。

本模式以四重结构化机制破解该张力：
1. **显式构造三类信息差**：① **跨服务实体分散**（如 [CoworkEnv](../../../notes/coworkenv.md) 用共享客户 ID 将 CRM/Helpdesk/KB 拆散并混入干扰项；[FrontierCowork](../../../notes/frontiercowork.md) 97% 任务具跨独立文件依赖）；② **跨模态信息互补**（如 [FrontierCowork](../../../notes/frontiercowork.md) `CB4-MM-012` 流向图分支方向仅存于图像几何、文本层完全缺失）；③ **Builder–Solver 信息不对称**（如 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 中 Builder 持 7 模型流量与根因造题，Solver 仅获症状与 2 模型流量）。
2. **答案已知反向证据挖掘 × 异构 Oracle 融合池化**：造题定标阶段合法利用已知标准答案与原子事实点（Nuggets），驱动“词法 BM25 + 多家族稠密向量模型”联合反捞支撑文档，同时用去代词子查询挖掘高迷惑性困难负例（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)、[FreshStack](../../../notes/freshstack.md)）。
3. **召回优先预筛 + 强制 Span 定位与多人交叉仲裁**：大规模文档库预筛优先选 **Recall 最高**而非 Precision 最高的筛子模型，把终审裁决权留给人类；人工核验必须**标出精确原文 Text Span 或自由边界框**，复杂题强制多标注员盲测交叉比对，任何因题干歧义引发的分歧直接淘汰（[ViDoRe V3](../../../notes/vidore-v3.md)、[DeepSearchQA](../../../notes/deepsearchqa.md)）。
4. **全 Nugget 支撑门禁 + Oracle 上界可解性验真 + 逐题 95% 裁判对齐闭环**：在入库前用双保险证明题目闭环可解且无判分歧义。

## 操作配方（Builder Agent Recipe）

### 步骤 1：设计跨源信息差与因果依赖结构
根据任务类型注入结构化信息分散：
- **多跳深搜 / 查全任务**：采用 [DeepSearchQA](../../../notes/deepsearchqa.md) 因果依赖链（Filter A → Rank Top-k B → Filter C → Exclude D）或跨权威信源集合交集 $A \cap B \cap C$，确保无任何单页面含完整答案；或采用 [WideSearch](../../../notes/widesearch.md) 预定义唯一主键 `unique_columns` 的多属性实体宽表。
- **多服务 / 多模态协同任务**：将决策所需的事实、规则与更新权限刻意拆分至 3–5 个独立服务或跨 PDF/Excel/图表/邮件模态，并植入高相似度干扰记录（如 [CoworkEnv](../../../notes/coworkenv.md) 紧急但未超时的工单）；验证是否满足“去掉跨源依赖后任务显著变简单”。

### 步骤 2：Oracle 反向池化 + 子查询困难负例挖掘
针对封闭语料检索/RAG 基准，按 [FreshStack](../../../notes/freshstack.md) 与 [BrowseComp-Plus](../../../notes/browsecomp-plus.md) 双管齐下：
1. **原子事实点（Nuggets）拆解**：用 Grading-Notes 风格 Prompt 将参考答案拆解为简短、客观、无歧义的原子事实点（均值 3.0–3.5 条/题，注意重点审查末尾位置 Nugget 的冗余退化——实证占 Precision 错误近 50%）。
2. **异构四路融合池化（防 Sampling Holes）**：至少组合 **1 个词法检索器（BM25，捕捉精确 API 符号与报错字面）+ 3 个异构稠密编码器**（如 BGE / E5 / Voyage / Qwen3-Embedding），归一化求和融合 Top-100，在 5 路查询形态下各取 Top-20 合并进候选池：
   - *Inference 路*：① 原始长问题；② LLM 拆解子问（Sub-Questions）；③ 闭卷伪答案（HyDE）；
   - *Oracle 路*：④ 完整标准答案；⑤ 拼接后的原子 Nuggets（或由带联网强推理模型持“问题+答案”输出 `clue × url × evidence` 三列表格）。
3. **双层真值标注**：明确区分 `evidence_docs`（推理链支撑文档）与 `gold_docs`（语义上直接包含最终答案的文档，拒绝机械子串匹配，涵盖计数/改写/日期变换）。
4. **困难负例合成**：将原复杂题拆解为平均 ~7 条**独立自包含、去代词的子查询**，抓取外部 Top 结果解析去重形成每题 ~76 篇高迷惑性困难负例。

### 步骤 3：召回优先预筛 × 强制 Span/盲测交叉核验
1. **以 Recall 优先选预筛模型（[ViDoRe V3](../../../notes/vidore-v3.md)）**：若候选页过多需模型初筛，务必在 Pilot 标注集上按 **Recall 而非 Precision/F1** 选型（如 ViDoRe V3 舍弃 81% Precision / 78% Recall 的 Gemini-2.5-Flash，选用 **98% Recall** / 32% Precision 的 Qwen2.5-VL-32B），同时运行**筛选前后题型/格式/模态分布漂移审计**确保未暗中滤除困难视觉页；命中 >30 页的过泛查询直接弃用。
2. **分级多人交叉核验与答案融合**：
   - **强制 Span 锚定（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)）**：审核员不得只勾选“有效”，必须在文档正文中**标出每条线索对应的精确 Text Span**，并确认无外部依赖即可推导出答案（不足时补搜 ≥20 分钟再弃权）；实证据此剔除了原版 BrowseComp **17.4%** 废题（事实/同名混淆、42 题强依赖实时地图、13 题多解格式歧义）。
   - **独立盲解三审（[DeepSearchQA](../../../notes/deepsearchqa.md)）**：由 3 名评审员在**不看原始答案**前提下独立检索解题并与出题人真值比对，凡因题干歧义引发的分歧直接淘汰；宽表真值须双人/多人独立搜索差分比对（[WideSearch](../../../notes/widesearch.md)）。
   - **分级人数 + VLM 锚定融合（[ViDoRe V3](../../../notes/vidore-v3.md)）**：简单抽取题配“≥1 标 + 1 审”，复杂非抽取题配“≥2 标 + 1 审”；多位标注员答案由 VLM 锚定相关页图像择优融合，并用独立强裁判（如 GPT-5.2）核验忠实率（86.3% 完全等价，剩余人工抽审）。

### 步骤 4：全要点支撑门禁 + Oracle 上界验证 + 95% 逐题对齐闭环
所有候选任务入库前必须通过三道自动化硬门禁：
1. **全 Nugget 支撑门禁（[FreshStack](../../../notes/freshstack.md)）**：对每条 Nugget 与候选文档做批量 $n+k$ CoT 二元支撑判定；剔除全题无支撑（~11.8%）及**哪怕仅 1 条 Nugget 零文档支撑的题目（~34.2%）**，宁缺毋滥确保 100% 闭环可解。
2. **Oracle 上界可解性验证（[BrowseComp-Plus](../../../notes/browsecomp-plus.md)）**：将全部正例文档直接喂给非推理基线模型（如 GPT-4.1）检验答题率（目标 >90%，如实测 93.49%），对剩余全部未通过题做 100% 人工复核确认属模型推理错而非证据缺环。
3. **逐题 ≥95% 裁判-人类对齐回炉（[WideSearch](../../../notes/widesearch.md) Stage 5）**：在入库前先跑商业/基线 Agent 试解，对比自动评判流水线与专家人工打分；凡单题一致率 **< 95%** 立即打回修改题干、真值表或列评分规则，并在 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 模式下精读试跑 Agent 自我总结笔记（如“主动承认跳过某项却满分通过”），反向补齐隐藏测试集。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：单检索器池化导致“采样空洞”与模型家族偏置**
  - *实证风险*：仅用神经稠密模型池化会系统性遗漏含精确 API/报错词面的技术文档（[FreshStack](../../../notes/freshstack.md) 证伪纯稠密池化）；仅用单一强搜索模型（如 o3）挖初始 URL 也存在采集模型偏向（[BrowseComp-Plus](../../../notes/browsecomp-plus.md) 坦承需靠人工补搜修正）。
- **Anti-Pattern 2：对预筛后的倾斜正例池误用单一 Krippendorff's $\alpha$ 误判标注质量**
  - *实证风险*：[ViDoRe V3](../../../notes/vidore-v3.md) 实测 VLM 高召回预筛造成标注池正例高度偏斜，使 Krippendorff's $\alpha$ 悖论性偏低（0.469），而对偏斜稳健的 **Gwet's AC2 实达 0.760**；统计质控必须双报防误杀。
- **Anti-Pattern 3：激进过滤误伤“当前检索器捞不到的最难长尾题”**
  - *边界警示*：[FreshStack](../../../notes/freshstack.md) 坦言剔除含未支撑 Nugget 的 34.2% 候选虽保障了高信噪比，但也可能丢掉当前池化检索器搜不出的极难长尾题；需随检索器能力升级周期性回补。
- **Anti-Pattern 4：LLM 自动支撑判定仍存残余误判（16.6%）**
  - *实证风险*：[FreshStack](../../../notes/freshstack.md) 60 题专家抽检发现 GPT-4o Nugget-Document 支撑判定精确率为 71.7% 相关 + 11.7% 部分相关、**16.6% 非相关误判**（主要因字面匹配但无答题语义）；高风险核心基准不可省去抽样人工校准。

## 实证支撑与来源对比

| 来源 | 多源信息差与交叉核验机制 | 关键量化实证 |
| :--- | :--- | :--- |
| [BrowseComp-Plus](../../../notes/browsecomp-plus.md) | o3 持答案反挖 Clue×URL → 14 名 IR 学者 >400h 强制 Text Span 核验 → 7 子查询 SerpAPI 困难负例 → GPT-4.1 Oracle 验证 | 从 1,005 题精准清出 **17.4%** 废题留存 830 题 / 100,195 篇语料；Oracle 达 **93.49%**（余 6.51% 全人工复核证实证据完备） |
| [FreshStack](../../../notes/freshstack.md) | Grading-Notes 拆 Nugget → BM25+3 稠密 4 模型融合 × Inference/Oracle 池化 → 全 Nugget 支撑硬过滤 | BM25 在 Oracle `α-nDCG@10` 5/5 域全胜稠密模型；全 Nugget 门禁滤除 11.8%+34.2% 无支撑题；Nugget 精度 **90.1%** / 召回 **96.6%** / 忠实度 **96.4%** |
| [ViDoRe V3](../../../notes/vidore-v3.md) | 98% Recall Qwen2.5-VL-32B 预筛（+分布漂移审计）→ 76 专家分级标注 → VLM 锚定页答案融合 | 12,000 人工小时产出 26,000 页 / 3,099 题 × 6 语种；VLM 融合与单人答案完全等价率 **86.3%**，Gwet's AC2 **0.760** |
| [WideSearch](../../../notes/widesearch.md) | 宽表多人交叉标注 + 闭卷/工时过滤 + Stage 5 逐题 ≥95% 裁判-人类对齐回炉 | 单人人类整表 SR 仅 **20.0%** 印证多人交叉刚需；4 款不同裁判模型与专家一致率达 **97.8%–98.3%** |
| [DeepSearchQA](../../../notes/deepsearchqa.md) | 因果链多步查全（65% 集合）+ 3 评审员盲视真值独立解题仲裁淘汰歧义题 | 900 题 17 域，顶尖 Gemini Deep Research F1 81.90% 但严格全对仅 **66.09%** |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | Builder（7 模型流量+根因）vs Solver（2 模型流量+症状）信息差 + 精读试跑 Agent 坦白笔记补漏隐测 | 2 名独立 Judge 核验 110 条高频失败隐测零不可推导项；事后三盲审计修正 **11/265** 裁决 |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 在 `jkb-oracle-solvability-and-nugget-support-gate` 或 `jkb-equivalence-and-bidirectional-verifier-audit` 持续发现“证据缺环 / 歧义多解 / 裁判-人类分歧超 5%”时，在本卡强化对应强制门禁（如将全 Nugget 支撑检查、末尾 Nugget 冗余审计或异构检索器池化最小模型数升格为 P0 强阻断步骤）并上调 `weight`。
  - 随新一代检索器/VLM 升级，定期刷新步骤 2–3 的异构池化模型组合与高召回预筛模型选型表。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 本批任务特定的权威信源清单、具体子查询拆解 few-shot 示例、以及当前某道宽表题因 <95% 对齐被打回时的单题列评分细则微调，仅作用于当前 `Builder Agent` 会话上下文，不回写进长期通用 KB。
