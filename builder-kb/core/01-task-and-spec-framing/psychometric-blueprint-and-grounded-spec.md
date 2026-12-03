---
object_type: BuilderPattern
id: bkb-psychometric-blueprint-and-grounded-spec
title: "心理测量学蓝图规划与高保真 Grounding 规格化（Psychometric Blueprint & Grounded Spec）"
stage: task-framing
priority: P0
weight: 0.95
confidence: high
status: active
applicable_domains:
  - general
  - finance
  - cowork
  - office
  - code
  - retrieval
  - multimodal
  - auto-research
trigger_conditions:
  - "收到高层自然语言需求 Q，需要从零规划整套 Benchmark 的任务分布、能力维度配额与难度覆盖"
  - "自主造题 Agent 产出趋于简单饱和（如前沿模型得分 >80），缺乏真实复杂业务 Grounding 支撑"
  - "需要消除标注员/造题 Agent 照着原始页面或已知 Issue 写“表面抽取题 / 局部补全题”的结构性捷径"
sources:
  - src-autobenchmark-meta-ram
  - src-bankertoolbench
  - src-frontiercowork
  - src-specengineeringbench
  - src-vidore-v3
  - src-omegause-officeval
  - src-tritonbench
  - src-multikernelbench
  - src-scientific-taste
  - src-data-taste-datumwell
related_judge_patterns:
  - jkb-real-workflow-and-counterfactual-necessity
  - jkb-anti-leakage-and-prompt-neutrality
  - jkb-atomic-checklist-and-weighted-rubric
  - jkb-oracle-solvability-and-nugget-support-gate
last_updated: "2026-12-03"
---

# 心理测量学蓝图规划与高保真 Grounding 规格化（Psychometric Blueprint & Grounded Spec）

> **一句话原则**：纯自主造题几乎必然塌缩到高分饱和的玩具题；在写任何一道题之前，先以**心理测量学蓝图（Blueprint）**与**时空/功能正交挑战矩阵**锁定“测什么与配额占比”，再用**精选只读哈希 Grounding 一手语料 + 盲上下文/中性 PRD 规格化**彻底切断表面抽取与线索捷径。

## 核心合成原理

[AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) 的四档控制实验给出了一条决定性的造题定律：**完全自主造题接近彻底饱和（Claude Opus-5 达 98.0），仅给一句话粗粒度意图也几乎无效（83.1–84.4）；唯独提供“细粒度 Task Spec + 精选只读哈希 Grounding 一手语料”才能将全部 6 组 benchmark–solver 得分压低 28–46.5 分并稳定泛化至环外模型**。

背后有四重相互支撑的构造原理：
1. **构念代表性优先（Blueprint-Before-Authoring）**：借鉴心理测量学工作任务分析（JTA，[BankerToolBench](../../../notes/bankertoolbench.md)）、官方底层算子库缺口审计（[MultiKernelBench](../../../notes/multikernelbench.md)）与“真实挖掘 + 分布补盲”双通道（[TritonBench](../../../notes/tritonbench.md)），先定能力配额与经济价值权重，防止造题集中于易构造的玩具子类。
2. **反事实必要性驱动的挑战编织**：沿用 [FrontierCowork](../../../notes/frontiercowork.md) 的时空六维挑战框架——每一项声称存在的复杂度（如工作接续、动态适应、跨资源依赖、多模态接地）都必须通过“移除该特征后任务是否明显变简单”的反事实测试。
3. **盲上下文与中性规格去捷径（Blind Contextual & Neutral PRD）**：直接对着单页 PDF 提问会产生严重的抽取式偏置（[ViDoRe V3](../../../notes/vidore-v3.md) 实测 `Human+Img` 检索分虚高至 0.726 vs 盲摘要 0.565），直接给 GitHub Issue 堆栈会退化为局部定位补全（[SpecEngineeringBench](../../../notes/specengineeringbench.md)）。必须屏蔽原始答案表面线索，改用**跨章节聚合摘要**或**只陈述预期行为的中性 PRD**来构造规格。
4. **成对品味筛选替代绝对打分**：面对多份开放式任务构想提案，参照 [Scientific Taste (RLCF)](../../../notes/scientific-taste.md)，用组内成对锦标赛偏序比较筛选“高通用复用、低接入摩擦、直击核心瓶颈”的选题，避免 LLM 绝对打分（1–10 分）方差大且趋同。

## 操作配方（Builder Agent Recipe）

### 步骤 1：构建领域 Blueprint 与配额矩阵
在实例化任何单题前，产出结构化 `blueprint.yaml` 冻结三项配额：
1. **需求价值与频率加权**：
   - 若面向垂直职业/办公场景，仿照 [BankerToolBench](../../../notes/bankertoolbench.md)（JTA 5 维：频率、耗时、出错严重度、专业深度、速度重要性，Min-Max 归一化）或 [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)（四级漏斗 1,715 → 595 → 282 → 100，绑定人工工时 $H_t$ 与市场估价 $P_t$），确定各工作流配额。
   - 若面向代码/Infra 场景，采用 [MultiKernelBench](../../../notes/multikernelbench.md) 的“存量重分类 → 对照官方原生库（如 ATen）查漏补缺 → 剪枝低价值类”或 [TritonBench](../../../notes/tritonbench.md) 的“真实高星仓库挖掘（G 通道）+ 语料频率分层合法组合（T 通道）”双通道配额。
2. **正交能力挑战标尺**：参照 [FrontierCowork](../../../notes/frontiercowork.md)，为每题显式编排 $\ge 3$ 项经反事实检验的复合挑战（时间轴：继承半成品接续 / 长程状态维持 / 中途需求变更；空间轴：冲突材料中发现生效规则 / 多独立文件跨资源一致 / 视觉专属多模态接地）。

### 步骤 2：策划与挂载只读哈希 Grounding 语料池
1. **精选高信号一手真实材料**：严禁让 Builder 凭空编造数据或使用简写节选替身（[AutoBenchmark](../../../notes/autobenchmark-meta-ram.md) 证明把节选替身换回**完整源仓库/源文件**并拉长执行预算可直接再压低得分 23.9–35.0 分）。优先收集真实阴性/反转记录（如 Graveyard Bench 的临床反转与阴性试验）、真实静默缺陷 commit 历史（SilentTrain Bench）、透明同行评审记录（Rebuttal Bench）、真实企业 PDF 年报/技术手册（[ViDoRe V3](../../../notes/vidore-v3.md)）或开源 3D/CAD/财报/邮件归档（[FrontierCowork](../../../notes/frontiercowork.md)）。
2. **只读哈希锁存**：任务运行前由 Harness 对 Grounding 原始语料计算内容哈希并只读挂载，同时保留来源溯源元数据（`provenance.json`），杜绝 Builder 虚假引用空壳文献（Meta RAM Fig 4 捕获的“伪 Grounding”漏洞）。

### 步骤 3：应用“去表面线索”规格化改写
按任务形态选用对应去捷径规格配方：
- **文档检索 / 多模态 RAG（盲上下文摘要法，[ViDoRe V3](../../../notes/vidore-v3.md)）**：先解析文档生成章节摘要，用 Embedding + UMAP + HDBSCAN 聚类相似章节并随机拼接 2–3 章节生成**跨章节摘要**，在**完全屏蔽原文页面**的条件下，按 `7 题型（open-ended / extractive / numerical / multi-hop / compare-contrast / boolean / enumerative）× 3 句式（question / keyword / instruction）` 正交采样出题，并对 50% 保留题改写降低词面重合。
- **代码仓库 / 缺陷定位（中性 PRD + 多缺陷共存，[SpecEngineeringBench](../../../notes/specengineeringbench.md)）**：在同一仓库聚合 4–15 个真实 PR 修复构造预发布缺陷快照，将正确行为反向抽象为标准英文 PRD（`Purpose / User Interface / Public entry point / Expected outcome / User-visible errors / Externally visible state change / NFR`），**彻底删除 Issue 故障描述、堆栈及内部源码文件/行号**。
- **富附件办公任务（短自然指令 + 多模态隐含约束，[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)）**：保留真实职场自然口语化委托，把关键细节与约束自然嵌入图片、图表几何方向或音视频附件（而非全写进文字 Prompt），同时要求不限定执行路径（Trajectory-Agnostic）。

### 步骤 4：开放提案的成对锦标赛精选
当 Builder 针对同一 Blueprint 槽位提出 $G$ 个（如 $G=4\text{--}8$）候选任务构想时，不采用单点绝对打分，而是参照 [Scientific Taste (RLCF)](../../../notes/scientific-taste.md) 在组内运行成对循环赛（配合位置互换去偏），按胜率 $r_i = \frac{1}{G-1}\sum_{j\ne i} s(o_i, o_j)$ 优选最高构念效度与业务含金量的提案进入下游环境合成。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：用一句话粗粒度意图驱动自动造题**
  - *实证风险*：[AutoBenchmark](../../../notes/autobenchmark-meta-ram.md) 在 Rebuttal Bench 上验证，一句话粗粒度指导几乎打平完全无反馈（Glimmer 83.7 vs 84.0，Nemotron 81.0 vs 80.0，Opus-5 83.1），无法触发深层构念设计。
- **Anti-Pattern 2：粗粒度按“单步/多步”或单维难度笼统分桶**
  - *实证风险*：[MultiKernelBench](../../../notes/multikernelbench.md) 揭露在 `KernelBench` 同属 Level 1 的任务中，CUDA Top-3 模型在 Activation 上达 **88.9%**、在 Convolution 上仅 **13.7%**（6× 差异被掩盖）；Blueprint 必须按功能语义正交切片。
- **Anti-Pattern 3：只看单页/单文件出题或保留节选替身**
  - *实证风险*：[ViDoRe V3](../../../notes/vidore-v3.md) 证实对着原页出题使检索器得分暴涨 +0.16~0.20；[AutoBenchmark](../../../notes/autobenchmark-meta-ram.md) 证实 SilentTrain Bench 前 5 轮因用节选替身与弱检查器停滞在 >92 分。
- **Anti-Pattern 4：隐含未声明的潜规则（违反 Completeness Gate）**
  - *边界警示*：保留职场适度自然度不等于把未声明的额外义务塞进隐藏判分器；必须遵守 [FrontierCowork](../../../notes/frontiercowork.md) 的 Completeness Gate——每条隐藏验收条件必须能从委托书、契约或可见附件推导。
- **证据透明度边界**：[数据 Taste (DatumWell)](../../../notes/data-taste-datumwell.md) 为 `partial-access`（原 X Article 不可直读），本卡仅引用其官网公开验证的“细粒度事件时间线切分与结果态延时稳定性（释放后 2 秒）意识”作为辅助参考，不作为高权重定量依据。

## 实证支撑与来源对比

| 来源 | 蓝图 / Grounding 核心做法 | 关键量化实证 |
| :--- | :--- | :--- |
| [AutoBenchmark (Meta RAM)](../../../notes/autobenchmark-meta-ram.md) | 4 级人类反馈消融 + 只读哈希一手 Grounding 语料 + 第 6 轮纯实例化指导 | 细粒度 Spec + Grounding 在 6 组 benchmark–solver 上压低得分 **28–46.5 分**并迁移至环外 Opus-5（98.0 → 65.9）；实例化指导再降 **23.9–35.0 分** |
| [BankerToolBench](../../../notes/bankertoolbench.md) | 322 人 JTA/价值调研导出 Blueprint + 502 名投行从业者 100 题多文件工作流 | GPT-5.4 仅得 **58.1 分**，Critical 全过率 **2%**，客户直接可用率 **0%** |
| [FrontierCowork](../../../notes/frontiercowork.md) | 时空六维 Cowork 挑战（反事实必要检验，均 3.9 项/题）+ 六道放行门禁 | 十款前沿系统最高 GPT-6.2 Astra 仅 **58.2/100**，6 域中 4 域 <60，全榜无单域超 74 |
| [SpecEngineeringBench](../../../notes/specengineeringbench.md) | 中性 PRD（去 Issue/文件名/行号）+ 单快照 4–15 共存真实缺陷（78 仓库 100 题） | 7 模型测试通过率 91.5%/覆盖率 80.5%，但真实缺陷检出 F2P 仅 **26.4%**，跨文件定位仅 **2.0%–7.8%** |
| [ViDoRe V3](../../../notes/vidore-v3.md) | 跨章节聚类摘要盲上下文出题 + 7 题型 × 3 句式正交采样 | `Human+Img`（0.726）显著过易；`SDG+Summary`（0.521）与 `Human+Summary`（0.565）高度贴近 |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) | 1,715 → 100 四级专家共识漏斗 + 工时 $H_t$（均 2.32h）/市价 $P_t$（均 $6.86）双锚点 | 最强 GLM-5.2 仅 **17.91**（初级人类 27.79），价值加权榜首翻转为 Qwen3.7-Plus |
| [TritonBench](../../../notes/tritonbench.md) & [MultiKernelBench](../../../notes/multikernelbench.md) | 真实仓库 + The Stack v2 频率分层双通道；ATen 原生库缺口审计扩至 14 类 | 避免热点算子垄断，揭露同层级 Activation **88.9%** vs Convolution **13.7%** 巨大盲区 |
| [Scientific Taste (RLCF)](../../../notes/scientific-taste.md) | 组内全循环赛成对偏好排序替代绝对打分 | 4B 偏序裁判驱动 30B 生成器对前沿模型胜率从 30.3% 升至 **54.2%（+23.9 pp）** |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当冻结 Judge 在 `jkb-real-workflow-and-counterfactual-necessity`（构念效度、伪 Grounding、反事实必要性）反复给低分，或环外模型得分出现普遍天花板（>80 分）时，应在本卡沉淀新的**领域 Grounding 一手语料类型清单**与**去线索规格模板**，提高“完整源文件 + 盲上下文/中性 PRD”检查的权重。
  - 若某垂类多次产出出现结构性配额偏斜（某易题子类占比过高），在 Blueprint 阶段补充强制分桶最小配额与最大占比硬约束。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 针对当前需求 $Q$ 的具体只读 Grounding 文件路径清单、本批任务的行业术语词表、以及停滞轮次（如类似 SilentTrain Iter 6）针对当前题库的单次实例化破局指令（如“把当前任务拉长到多阶段并补行为测试”），直接注入 `Builder Agent` 当前会话上下文，不硬编码进长期通用 `BuilderPattern`。
