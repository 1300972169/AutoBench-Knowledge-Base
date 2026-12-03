---
object_type: BuilderPattern
id: bkb-structured-executor-and-contrastive-refinement
title: "规划-执行分层状态机与错题对比精炼（Structured Executor & Contrastive Refinement）"
stage: task-framing
priority: P0
weight: 0.93
confidence: high
status: active
applicable_domains:
  - general
  - multimodal
  - cowork
  - long-horizon
  - auto-research
trigger_conditions:
  - "使用单 Agent 自由调用工具批量造题时，终审通过率低（<50%）或频繁出现格式/参数/逻辑漂移"
  - "多轮造题闭环出现反馈断链，或需要基于试跑结果将候选任务定向精炼为更高区分度版本"
  - "存在 Planner 与 Builder/Executor 角色协作，需要确定失败时回退修规格还是修实现"
sources:
  - src-benchharness
  - src-envopt
  - src-coworkenv
  - src-bankertoolbench
  - src-evalopt
  - src-autoautoresearch
related_judge_patterns:
  - jkb-whitebox-contract-and-mutation-audit
  - jkb-disagreement-mining-and-check-confirm-evolution
  - jkb-equivalence-and-bidirectional-verifier-audit
last_updated: "2026-12-03"
---

# 规划-执行分层状态机与错题对比精炼（Structured Executor & Contrastive Refinement）

> **一句话原则**：造题良率的决定因素是**结构化 Harness 状态机**而非单一骨干模型；将造题拆解为“**高层规划-锚定-配额（带回退）** + **受控六步执行器（提案/细案/工具合成/初审/定点修/独立终审）** + **核验标答无误后的错题-正例对比精炼**”，并强制实施**双向纠偏路由**与**有界结构化经验记忆**。

## 核心合成原理

[BenchHarness](../../../notes/benchharness.md) 的系统消融揭示了一条极具冲击力的工程事实：在相同顶级骨干（GPT-6.1-Sol）下，**把结构化 Executor 换成轻量单 Agent 自由调用工具，Final Review 通过率直接从 76.7% 暴跌至 18.8%（跌去四分之三）**；去掉子任务拆解（`w/o Design`）跌至 41.0%；去掉样本抽检与蓝图规划（`w/o Grounding`）跌至 53.2%；而在 4 种不同开源/闭源骨干上，接入结构化 Harness 后 Task Alignment 均值从 78.2 跃升至 92.1（+13.9）。

同样，[EnvOpt](../../../notes/envopt.md) 与 [EvalOpt](../../../notes/evalopt.md) 证实，跨轮精炼若缺乏**区分“实现失真 vs 规格错误”的诊断机制**以及**对照式错误归因**，迭代很快会陷入停滞或把破损废题误当难题放大：
1. **大脑 Planner × 小脑 Executor 分层解耦**：Planner 负责全局任务拆解、数据源可行性抽检与配额求解（不满足时强制上游回退）；Executor 严禁自由发挥，必须按固定微状态机单样本推进，并由共享契约与参数修复模块（`generation_contracts`、`rule_ledger`、`argument_repair`）保障确定性。
2. **双向纠偏路由与反过度审查（Two-Way Repair Routing + Meta-Verification）**：当独立评审发现阻断问题，必须明确二分路由——规格合理但实现/判分有误路由至持久 `env_builder`，规格矛盾或无信号则路由回 `planner`；同时引入二次缺陷复核防止 Reviewer 过度吹毛求疵引发死循环（[EnvOpt](../../../notes/envopt.md)）。
3. **先验标答无误的对比式精炼（Contrastive Refinement）**：基于反馈模型试跑结果提炼下一轮构造指南（Guidance）前，**必须先验证模型答错题的参考答案与证据本身无误**，再将“已核实真错题”与“结构相近答对控制组”对照提炼真实致错机理；若证据不足宁缺毋滥返回空指导（[BenchHarness](../../../notes/benchharness.md)）。

## 操作配方（Builder Agent Recipe）

### 步骤 1：大脑 Planner 三段闭环（Design → Grounding → Allocation）
参照 [BenchHarness](../../../notes/benchharness.md) 实现带硬回退约束的规划器：
1. **`Design Agent`**：针对需求 $Q$ 展开 `Proposer → Revise / Discard`，产出正交、原子可测的子任务集 $\mathcal{S} = \{s_i\}$。
2. **`Grounding Agent`**：
   - `Preference` 刻画理想素材的模态、标注与领域结构 → `Search` 双通道（BM25 + TF-IDF 余弦）检索本地 Dataset Card 库；
   - **`Assess` 实样抽检**：必须真实拉取代表性原始样本回答可行性疑问（严禁仅凭元数据盲配）；
   - **`Plan` 起草数据集级蓝图 $b_{i,j}$**：绑定可用工具说明与构造契约；
   - **回退硬门控**：要求 $\forall s_i \in \mathcal{S}$ 至少存在一个验收通过的 $(d_{i,j}, b_{i,j})$，否则立即打回 `Design Agent` 修订规格。
3. **`Allocation Agent`**：执行 `Allocation → Diagnose → Adjustment` 求解配额 $q_{i,j}$，遇容量瓶颈时回退重锚定。

### 步骤 2：小脑 Executor 六步受控状态机 + 自动补货
针对每条配额样本执行固定状态机（并落盘阶段缓存支持断点续跑）：
1. **`Proposal`**：为单条原始素材构思 **2–3 种**不同改造方案，必要时调用定向 Web Search 补充实证知识；
2. **`Design`**：落盘样本级细案——输入素材、题干、答案依据、能力依赖路径，以及选择题的**正误/强干扰项区分逻辑**；
3. **`Generation`**：调用**非 LLM 确定性参数化工具库**合成目标输入并留存佐证材料（如音频混音/噪声/TTS、1–5 级图像退化、确定性代码/文件变换器）；
4. **`Initial Review`**：校验任务对齐、答案有效性与契约格式；
5. **`Repair`（受限预算）**：对初审失败项执行有限次定点修复（[BenchHarness](../../../notes/benchharness.md) 为单次修复；[CoworkEnv](../../../notes/coworkenv.md) 对 6 项程序校验失败回传诊断最多重试 2 次）；
6. **`Independent Final Review` + 补货**：由独立终审裁决收录；若净通过率不足目标配额 $q_{i,j}$，自动从未用样本池循环补抽直至满额。

### 步骤 3：双向路由（`env_builder` vs `planner`）与目标条件化上下文精炼（TCR）
在多轮环境/任务迭代场景下，融合 [EnvOpt](../../../notes/envopt.md) 与 [AutoAutoResearch](../../../notes/autoautoresearch.md) 的协作治理协议：
- **双向路由**：独立 Reviewer 发现阻断缺陷时严格输出 `route=env_builder`（返回同一持久化 Builder 修复并整包重审）或 `route=planner`（修改 6 契约字段 `objective / state / tools / interaction / verification / variations` 或替换任务族）；**Builder 与 Planner 均无权自行豁免未过审任务**。
- **二次缺陷复核（`confirmed` vs `dismissed`）**：专门拦截 Reviewer 的误报（如强加未声明风格、把允许的无副作用试探报错判为违规）。
- **版本化 TCR 证据链**：严格区分 `planned` / `accepted` / `actually_evaluated` 三套清单，每轮做“预期能力目标 vs 实测探针/Judge 反馈”对照，将跨轮经验重写压缩在 **~800 词有界条件化文档**（淘汰过时经验，禁止写成无限膨胀日记），且借鉴 [AutoAutoResearch](../../../notes/autoautoresearch.md) 的 `Trackinizer` 原则——保留负结果，但明确区分“否决具体实现”与“否决高层方向”。

### 步骤 4：错题-正例对比精炼（Contrastive Guidance Refinement）
1. 在初始基准 $\mathcal{E}^{(0)}$ 上试跑目标反馈模型（或在 [BankerToolBench](../../../notes/bankertoolbench.md) 模式下先跑 Baseline AI 对照专家标答暴露 AI 特有踩坑点）；
2. **真错题前置验真**：`Guidance Agent` 先核验模型答错样本的参考答案与证据完全无误，剔除伪错题（烂题）；
3. **对照归因**：将确认无误的错题与结构相近的答对控制组（Controls）并排对比，提炼导致失误的真实线索/交互机理，形成子任务级指南 $g_i^{(t)}$（若证据不足必须显式输出 `insufficient_evidence` 与空指导）；
4. 携 $g_i^{(t)}$ 回到步骤 2 从原始池重造并走完整质检，迭代 1–2 轮产出强化版 $\mathcal{E}^{(t)}$。

## 适用边界与失败风险（Anti-Patterns）

- **Anti-Pattern 1：单 Agent 一锅端自由调用工具造题**
  - *实证风险*：[BenchHarness](../../../notes/benchharness.md) 消融显示产率从 **76.7% 塌缩至 18.8%**，大量消耗在参数拼错、格式违约与缺乏干扰项逻辑设计上。
- **Anti-Pattern 2：未验真错题就直接按模型答错样本“加难精炼”**
  - *实证风险*：把本身标答有误、证据缺失或歧义的脏题当成高难度范本放大，只会批量复制不可解废题；必须在对比分析前硬插入“错题标答验真”与 `insufficient_evidence` 弃权阀。
- **Anti-Pattern 3：一遇失败就盲目切换造题方向，或回滚后丢失诊断**
  - *实证风险*：[EvalOpt](../../../notes/evalopt.md) 消融证明“首次未确认即切方向”掉 **-5.0 pp**、“不保留失败历史”掉 **-4.5 pp**、“去掉案例级 Trace”掉 **-4.1 pp**；必须先排查是实现失真（`env_builder`）还是构念无效（`planner`）。
- **Anti-Pattern 4：音频/视觉多模态精炼中的模态退化盲区**
  - *边界警示*：[BenchHarness](../../../notes/benchharness.md) 坦承其 `Guidance Agent` 与审查器在音频题上仅读“转写文本 + 合成参数”而非原生波形，可能漏检过度掩蔽导致的不可听问题；且单反馈模型精炼轮次过多存在针对性过拟合风险，须配合 [IRT 稀疏筛选与环外 Held-Out](../05-behavior-probe-and-filtering/irt-sparse-selection-and-heldout-anti-overfit.md) 审计。

## 实证支撑与来源对比

| 来源 | 分层执行 / 精炼架构 | 关键量化实证 |
| :--- | :--- | :--- |
| [BenchHarness](../../../notes/benchharness.md) | Brain Planner（Design/Grounding/Allocation 回退）+ Cerebellum Executor（6 步状态机 + 补货）+ Contrastive Guidance Agent | 16 基准 3,200 题人工正确率 **98.2%**、任务对齐 **99.6%**、证据对应 **99.1%**；速度 **0.2–0.3 min/题（~20× 提速）**；完整版终审通过率 **76.7%** vs `w/o Refinement` 67.7% / `w/o Grounding` 53.2% / `w/o Design` 41.0% / **`w/o Executor` 18.8%** |
| [EnvOpt](../../../notes/envopt.md) | IEC（6 字段契约 Planner + 持久 Env Builder + 独立 Reviewer 双向路由 + 二次缺陷复核）+ TCR 有界经验重写 | 完整三模块较最强单模块再高 **+1.98 ~ +6.00 pp**；跨 3 基准均值提升 **+6.36 ~ +16.22 pp**，并零反馈迁移至 ACEBench / API-Bank |
| [CoworkEnv](../../../notes/coworkenv.md) | 7 字段 Coverage Plan + 6 项程序校验诊断回传重试（限 2 次） | 过滤结构/权重/泄漏/判分缺陷任务，支撑 8B 模型 Claw-Eval **46.6 → 64.1（+17.5）**、Multi-turn **+31.9** |
| [BankerToolBench](../../../notes/bankertoolbench.md) | 专家做好标答后先跑 Baseline AI，对照 AI 错法孵化针对性 Rubric + LLM 前置审查 | 精准捕获 Claude Opus 4.5/4.6 系统性硬编码 Excel 静态数值等隐蔽缺陷 |
| [EvalOpt](../../../notes/evalopt.md) | 实现检查 vs 效果检查双分离 + 回滚保诊断 Lessons | 跨 19 领域提升 **+8.0 pp**；消融证实保留失败诊断价值 **+4.5 pp**、案例 Trace 价值 **+4.1 pp** |
| [AutoAutoResearch](../../../notes/autoautoresearch.md) | Lead Scientist / Integrator / Evidence Worker / Coordinator 分工 + Trackinizer 负结果保留 | 窄投影 Trigram 首败仅否决实现而非方向，90 分钟后全宽版 3/3 seed 突破（0.9634 → 0.9599） |

## 演化与优化笔记（供后续实战修订）

- **长期写入 `Builder KB`（跨任务通用，改变配方或 `weight`）**：
  - 当生产日志显示某类子阶段（如 `Proposal` 缺乏外部取证、`Repair` 重试次数不足或 `Guidance Agent` 频繁把伪错题当真错题）持续拖累终审通过率或诱发 Judge 扣分时，将**通用的状态机转换规则、补货阈值、双向路由判准或反过度审查规则**更新至本卡并动态调整 `weight`。
  - 若多任务验证某类新的确定性参数化变换工具普遍有效，将其抽象类别纳入步骤 2 工具库清单。
- **短期作用于 `Builder Agent System`（仅限当前任务 Prompt / 上下文微调，不写回 KB）**：
  - 每次 `Guidance Agent` 生成的特定子任务指南 $g_i^{(t)}$、当前 TCR ~800 词 `experience.md` 中绑定本批数据集的阶段性教训、以及本轮特定样本的 `Repair` 报错堆栈，均属于**任务级短期上下文**，只注入当前运行期 `Builder Agent System`，严禁作为永久规则写进 `builder-kb/`。
