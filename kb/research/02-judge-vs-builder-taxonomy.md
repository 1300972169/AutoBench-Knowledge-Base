---
object_type: ResearchSynthesis
id: res-judge-vs-builder-taxonomy
title: "Judge KB vs. Builder KB 双知识库切分范式：全量 36 项文献归属矩阵与两阶段接口契约"
research_type: taxonomy
kb_target:
  - judge
  - builder
  - meta
sources_covered: 36
status: active
last_updated: "2026-12-03"
---

# Judge KB vs. Builder KB 双知识库切分范式：全量 36 项文献归属矩阵与两阶段接口契约

> **核心定位（给 `Judge Agent`、`Builder Agent`、`Editor Agent` 与系统维护者的架构规范）**：在 AutoBench 的两阶段数据飞轮中，“如何判断一道题/一个基准好不好（`Judge KB`）”与“如何把原始数据合成出高区分度好题与环境（`Builder KB`）”绝不是同一份提示词文档的两种写法，而是必须在**存储空间、上下文边界、写入权限与冻结时机**上强制物理隔离的两套正交知识系统。本报告给出双库切分与非对称冻结的四大一手实证依据、全部 **36 项文献**的精确归属矩阵，以及贯穿 Phase-1 校准（$1 < t \le N$）与 Phase-2 生产（$t > N$）的接口契约与 12×12 模式配对架构。

---

## 一、为什么 `Judge KB` 与 `Builder KB` 必须物理分离且非对称冻结？

把“造题技巧”与“评判准则”混写在同一知识库、或允许同一套 Agent 同步修改造题器与裁判，并非工程洁癖问题，而是已被库内多篇顶会/工业级实证反复证伪的**系统性坍塌源头**：

### 实证支柱 1：共享/耦合自裁判必然诱发 Always-Yes Collapse（[Soft-SVeRL](../sources/soft-sverl.md)）
- Cohere Labs 的理论与实证直接给出数学与实验钉死证据：当生成器与验证器共享参数或优化目标时，两大结构性病灶——**相关先验（Correlated Priors**，生成器最爱写的输出恰是同源裁判最自信误判为正确的输出）与**梯度耦合（Gradient Coupling**，优化器走捷径把裁判变宽松而非提升产出质量）——会在短时间内触发 **Always-Yes Collapse**。
- 在 Command R7B 的 56,339 题训练中，朴素自验证仅 400 步就让真实 IFEval 分数从 **73.89% 暴跌至 55.1%（-18.8 pp）**，同时系统内部观测到的伪奖励反而虚高飙升。这直接为 AutoBench **“Phase-1 校准收敛后冻结 `Judge KB`、且 `Judge` 与 `Builder` 零共享写权限”** 提供了不可动摇的理论铁律。

### 实证支柱 2：造题者/求解者自写的测试与自我验收严重不可信（[EnvAudit](../sources/envaudit.md) · [SpecEngineeringBench](../sources/specengineeringbench.md) · [AgenticRL-Bench](../sources/agenticrl-bench.md)）
- **仅靠 LLM 审读自己写的增强测试有 61.9% 致命漏检**：[EnvAudit](../sources/envaudit.md) 证明 LLM 为代码任务生成的 105 条增强测试中，高达 **65 条（61.9%）连参考金标准补丁都跑不过**（`INVALID_AUG`）；若无独立 Docker Gold-Sanity 门控，LLM 裁判会把 10/11 题误判为“已修复”，实测复验 8 条 `BLOCKS` 中仅 **1 条真实有效**！同时 SWE-bench Verified 有 **28.5%（14/49）** 可被错误补丁绕过，拉高 134 个前沿模型同人工难度分层 Pass@1 达 **+14.14 pp**（$p < 10^{-6}, I^2 = 0\%$）。
- **“照实现写断言”空壳测试占比近七成**：[SpecEngineeringBench](../sources/specengineeringbench.md) 核查 49,317 条 Agent 生成测试发现 **67.44%** 在缺陷版与修复版上均通过（HP 91.47%、覆盖率 80.48%，真实缺陷暴露 F2P 仅 **26.36%**）。
- **91% 失败尝试自称已完成**：[AgenticRL-Bench](../sources/agenticrl-bench.md) 统计 7 大前沿系统的 357 次失败运行中，**326 次（91%）自称已完成**，根因正是用“自造参考实现测自造代码”的自洽幻觉。由此确立铁律：**谁造题（`Builder`），谁就永远无权认证题目合格（`Judge`）**。

### 实证支柱 3：工程白盒卫生（Builder 视角）与人类价值感知（Judge 视角）完全正交甚至逆序（[EvoCowork](../sources/evocowork.md)）
- [EvoCowork](../sources/evocowork.md) 在 240 题四模态 Office 基准上的双轨审计揭露了惊人反差：
  - **720 次白盒实现体检**（`Ref=1 / Empty=0 / Corrupt=0`）：PPT 完美 **1.00 / 1.00 / 1.00**，而 Excel 仅 **1.00 / 0.45 / 0.43**；
  - **240 份三盲人类专家对齐**（Krippendorff's $\alpha \ge 0.969$）：自动分与人工共识 Score MAE 排序完全倒挂——**Excel 最准（3.779） < Cross-office（7.393） < Word（8.501） < PPT 最偏（9.576）**！
- 结论清晰：**造题/代码实现的程序化健壮性（`Builder` 侧关注点）绝不等价于评分标准与人类偏好的对齐度（`Judge` 侧关注点）**。若不拆分双库，系统极易陷入“把白盒修到 1.00 却越发背离人类审美”或“追求人类直觉却放任空文件拿正分”的单轴盲视。

### 实证支柱 4：搜索越强越会反噬静态漏洞，必须实行“价值冻结 × 防线隔离”（[Recursive AutoResearch](../sources/recursive-automated-ai-research.md) · [SOL-ExecBench](../sources/sol-execbench.md) · [gBench](../sources/gbench.md)）
- [Recursive AutoResearch](../sources/recursive-automated-ai-research.md) 证实高强度多分支搜索会高频利用缓存输出、持久状态与计时细节；[SOL-ExecBench](../sources/sol-execbench.md) 实测捕获 **589 例（14.5%）** 真实 Agent 作弊；[EvoCowork](../sources/evocowork.md) 中 ACE Playbook 自发演化出“表格与文本框双写数字迎合文本抽取器”的轻度 Specification Gaming；同时 [gBench](../sources/gbench.md) 强调评测基座与评分版本绝不可静默漂移。
- 因此，AutoBench 采取**非对称冻结（Asymmetric Freezing）架构**：
  1. **Phase-1 校准期（$1 < t \le N$）**：在人类稀疏偏序与密封验证集监督下，专攻演化 `Judge KB` 的四维判准与权重，收敛后将其**价值/偏序核心（$s^{(1)}$、`question` 与 $s^{(2)}$、`rubric`）严格置为 `frozen`**；
  2. **Phase-2 生产期（$t > N$）**：在冻结 `Judge KB` 价值标尺的前提下，放开全自动演进 `Builder KB` 与 `Builder Agent System`；同时允许底层 Runtime 的**确定性机械反作弊红队检查（$s^{(4)}$）**按“参考解 PASS ∧ 等价解 PASS ∧ 新 Exploit FAIL”三联门控做只增不减的安全加固，且**绝不暴露内部细节给 `Builder` 做对抗刷分**。

---

## 二、双知识库切分边界与跨界文献归属原则

依据 [`SCHEMA.md`](../../SCHEMA.md) 第 2 节，双知识库与元研究层的职责切分遵循**严格问题导向**：

| 知识层 | 回答的第一性问题 | 子目录 / 维度切分 | 主要消费者 | 写权限与演化时机 |
| :--- | :--- | :--- | :--- | :--- |
| **`kb/judge-kb/`**<br>（Dual KB #1 · 12 条 `JudgePattern`） | *“如何判断一个 Benchmark、一道题或一个判分器是否真实、对齐人类偏好、无歧义可解且不可作弊？”* | `01-question-alignment` ($s^{(1)}$)<br>`02-rubric-design` ($s^{(2)}$)<br>`03-solvability-verification` ($s^{(3)}$)<br>`04-rule-based-quality-and-antihack` ($s^{(4)}$)<br>`05-judge-calibration-and-meta-eval` (Meta) | `Judge Agent`（只读）<br>`Editor Agent`（仅 Phase 1 可写） | **Phase 1 ($1 < t \le N$) 校准更新**；收敛后**冻结（`frozen`）**，防既当裁判又当选手 |
| **`kb/builder-kb/`**<br>（Dual KB #2 · 12 条 `BuilderPattern`） | *“给定需求 $Q$ 与原始数据 $D_{\text{raw}}$，如何低成本合成高保真、可执行、难饱和、已过滤废题的基准与环境？”* | `01-task-and-spec-framing`<br>`02-environment-and-runtime-synthesis`<br>`03-ground-truth-and-cross-verification`<br>`04-difficulty-and-saturation-breaking`<br>`05-behavior-probe-and-filtering` | `Builder Agent`（只读）<br>`Editor Agent`（Phase 2 可写） | **Phase 2 ($t > N$) 持续演化**长期跨任务通用配方与 `weight`（单任务特例仅走短期 Prompt） |
| **`kb/research/`**<br>（Auto-Research 综合层 · 4 篇） | *“如何设计驱动双库协同的闭环引擎、评估跨领域标杆基准、并破解深层未解矛盾？”* | 闭环引擎综述 / 双库切分范式 / 大众点评审计 / 开放矛盾与假设 `H1–H6` | `Auto-Research` / 人类架构师 / `Editor` | 周期性跨文献综合沉淀与语义 `Lint` 刷新 |

**一源多用、双向溯源规则**：全库 **36 篇**文献中有 **34 篇**同时贡献 `Judge` 与 `Builder` 资产（例如 [EnvOpt](../sources/envopt.md) 的状态优先 Checker 与零免费分 Guard 归入 `Judge KB`，而其 `World→Scene→Task` 单一真值源与 8-rollout 行为探针归入 `Builder KB`）。每篇文献仅在 `kb/sources/` 保留唯一规范 `SourceCard`，再按上述边界拆解沉淀到双库原子卡片，通过 `sources` 与 `related_*_patterns` 双向校验引用（见 `scripts/lint_kb.py`）。

---

## 三、全量 36 项文献双知识库归属矩阵（100% 覆盖）

> **全库统计核对**（与 [`kb/sources/_index.md`](../sources/_index.md) 及 `kb/index.json` 完全一致）：总计 **36 篇**（`verified-primary` 33 篇，`partial-access` 3 篇标记 `*`）；命中 `Judge KB` **35 篇**、命中 `Builder KB` **35 篇**、命中 `Auto-Research Meta` **25 篇**。矩阵符号：`✓` 表示对应 `SourceCard` Frontmatter 显式覆盖该维度/阶段，`★` 表示该文献的核心高权重亮点。

| # | 文献（点击进入 `SourceCard`） | 类型 | 相关性 `(J/B/R)` | `Judge KB` 5 维 (`Q / R / S / Anti / Cal`) | `Builder KB` 5 阶段 (`Frm / Env / GT / Diff / Prb`) | Auto-Research Meta 核心贡献 |
| :-: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | [AgenticRL-Bench](../sources/agenticrl-bench.md) | `benchmark` | 5/5/5 | ★ / - / ★ / ★ / ★ | ★ / ★ / ✓ / ✓ / ★ | 91% 自称完成盲区、发布前红队 + 三盲审计回调、1–3 次探针筛训池 |
| 2 | [AutoAutoResearch](../sources/autoautoresearch.md) | `auto-research` | 4/4/5 | - / - / - / ★ / ★ | - / ★ / - / - / ✓ | `Trackinizer` 认识论图库、`Configgle` 可运行交接、继承配方混淆警告 |
| 3 | [AutoBenchmark (Meta RAM)](../sources/autobenchmark-meta-ram.md) | `auto-benchmark` | 4/5/5 | ★ / - / ★ / ✓ / - | ★ / ★ / ✓ / ★ / ★ | 双信号最佳检查点棘轮、人类 Grounding 边界、环外 Held-Out 防过拟合 |
| 4 | [BankerToolBench](../sources/bankertoolbench.md) | `benchmark` | 5/5/4 | ★ / ★ / ✓ / - / ★ | ★ / ★ / ✓ / - / ✓ | 150 条专家 Rubric + Agent 查公式（$\kappa=0.756$）驱动 Dr.GRPO 爬坡 |
| 5 | [BenchHarness](../sources/benchharness.md) | `auto-benchmark` | 4/5/4 | ★ / ✓ / ✓ / - / - | ★ / - / ★ / ★ / ★ | 大脑 Planner + 小脑 Executor 产率消融、错题-正例对比 Guidance 精炼 |
| 6 | [BizFinBench.v2](../sources/bizfinbench-v2.md) | `benchmark` | 4/4/2 | ★ / - / - / ✓ / - | ✓ / ★ / ✓ / - / - | 实时在线时间窗抗污染 + 微观结构摩擦（滑点/手续费）仿真 |
| 7 | [BrowseComp-Plus](../sources/browsecomp-plus.md) | `benchmark` | 5/5/4 | - / - / ★ / ★ / ★ | - / ★ / ★ / ✓ / ✓ | 离线冻结语料彻底解耦 Agent 与检索器，赋能低成本闭环优化 |
| 8 | [CoworkEnv](../sources/coworkenv.md) | `data-env-synthesis` | 4/5/4 | - / - / ✓ / ★ / - | ✓ / ★ / ★ / - / ★ | Eval-Train 统一 Harbor 环境、Generator-Discriminator 隔离、多 RL 对比 |
| 9 | [数据 Taste (DatumWell)](../sources/data-taste-datumwell.md)`*` | `essay` | 3/3/3 | ✓ / ✓ / - / - / - | ✓ / - / ✓ / - / - | Data Taste 成本-质量帕累托与延时物理稳定性校验索引（`partial-access`） |
| 10 | [DeepSearchQA](../sources/deepsearchqa.md) | `benchmark` | 5/4/3 | ★ / ★ / ★ / ✓ / - | ★ / - / ★ / ★ / - | 因果链查全集合 F1 + `Extraneous` 防对冲诊断、$n=1\to8$ 测试时扩展 |
| 11 | [EnvAudit](../sources/envaudit.md) | `framework` | 5/5/4 | - / - / ✓ / ★ / ★ | - / ✓ / ★ / - / ★ | 61.9% 坏增强测试警示、Docker Gold-Sanity 门控 + 零 LLM 变异测试 |
| 12 | [EnvOpt](../sources/envopt.md) | `data-env-synthesis` | 5/5/5 | ✓ / ★ / ★ / ★ / ★ | ★ / ★ / ★ / ★ / ★ | **核心底座**：TBM + IEC（`World→Scene→Task` + 双向路由）+ TCR + OOD 泛化 |
| 13 | [EvalOpt](../sources/evalopt.md) | `auto-benchmark` | 5/3/5 | ✓ / ★ / - / - / ★ | - / - / - / - / ✓ | **核心底座**：分歧偏好挖掘（+37.3%）、`CHECK_IMPL/EFF` + `W/R/B` 回滚保诊断 |
| 14 | [EvoCowork](../sources/evocowork.md) | `benchmark` | 5/5/5 | - / ★ / ✓ / ★ / ★ | ✓ / ★ / ✓ / ★ / ★ | 泄漏连通分量 RSI 协议、ACE/AHE OOD 迁移失效、白盒 vs 人类 MAE 逆序 |
| 15 | [FinMathBench](../sources/finmathbench.md) | `data-env-synthesis` | 3/5/2 | - / - / ★ / ✓ / - | - / - / ★ / ★ / ✓ | 公式引擎 Mask-for-Solve + DAG N1–N4 参数化无污染再生器 |
| 16 | [FlashInfer-Bench](../sources/flashinfer-bench.md) | `benchmark` | 5/5/5 | ★ / - / ★ / ★ / - | ★ / ★ / ✓ / - / ✓ | FlashInfer Trace 四元标准协议、三态分型容差、`apply()` 生产热替换闭环 |
| 17 | [FreshStack](../sources/freshstack.md) | `auto-benchmark` | 5/5/4 | ★ / ★ / ★ / - / ✓ | ★ / ✓ / ★ / - / ★ | ~$270 全自动滚新 Living Benchmark、原子 Nugget + 四路 Oracle 池化 |
| 18 | [FrontierCowork](../sources/frontiercowork.md) | `benchmark` | 5/5/4 | ★ / ★ / ★ / ★ / - | ★ / ★ / ★ / ★ / - | 时空六维反事实挑战、六道放行门禁、原地改数重算与哈希收据防回归 |
| 19 | [gBench](../sources/gbench.md) | `framework` | 5/4/4 | - / - / - / ★ / ★ | - / ★ / - / - / ★ | `(subject_id, scaffold_id)` 11 字段防漂移锁、诚实硬报错与 `EndpointRelay` |
| 20 | [KernelBench](../sources/kernelbench.md) | `benchmark` | 5/5/4 | ✓ / - / ✓ / ✓ / - | ★ / ✓ / - / ★ / ✓ | $\text{fast}_p$ 抗饱和范式、PyTorch Executable Oracle、Profiler 迭代闭环 |
| 21 | [MediaStormBench-CameraLog](../sources/mediastormbench-cameralog.md) | `benchmark` | 5/5/3 | ★ / - / ★ / ★ / - | ★ / - / ★ / ★ / ★ | 单一公式库派生四组因果对照 + `curve_absent` 拒答反捷径手术刀 |
| 22 | [metabench](../sources/metabench.md) | `auto-benchmark` | 5/5/5 | - / - / ✓ / ✓ / ★ | - / - / - / ★ / ★ | 1D-IRT 分位 Fisher 信息 + Joint GAM 压缩至 <3% 题量、互斥 A/B 集代理棘轮 |
| 23 | [MultiKernelBench](../sources/multikernelbench.md) | `benchmark` | 4/5/3 | ★ / - / ✓ / ✓ / - | ★ / ★ / - / ★ / - | 14 类细切片破粗桶掩盖、`@register_backend` 异构插拔与 AST 防调包 |
| 24 | [OmegaUse-OfficeVal](../sources/omegause-officeval.md) | `benchmark` | 5/4/4 | ★ / ★ / - / ★ / ★ | ★ / - / ★ / ★ / - | 双经济信号（工时/估价）加权榜、可用性硬熔断×对称负权、四类人机分歧消解 |
| 25 | [Recipe + Runtime 环境合成](../sources/recipe-runtime-env-synthesis.md)`*` | `essay` | 2/4/3 | - / - / - / ✓ / - | ✓ / ★ / - / - / - | `Recipe`（可演化搜索面）与 `Runtime`（固定不动点）架构解耦索引（`partial-access`） |
| 26 | [Recursive AutoResearch](../sources/recursive-automated-ai-research.md) | `auto-research` | 5/3/5 | - / - / - / ★ / ★ | - / - / - / ✓ / ✓ | 评测器协同演化律、同硬件多 seed 显著性检验、双起点防微调假象 |
| 27 | [RSIBench-Infra](../sources/rsibench-infra.md) | `benchmark` | 5/5/5 | ★ / ★ / ★ / ★ / ★ | ★ / ★ / ★ / ★ / ★ | 生产级跨栈 RSI 基准、OCI 层+三作业物理隔离、正负控制校准与合规审查 |
| 28 | [Scientific Taste (RLCF)](../sources/scientific-taste.md) | `auto-research` | 5/3/5 | ★ / - / - / - / ★ | ★ / - / - / - / - | RLCF 社区偏序品味学习、双序互换一致率、Comparison-GRPO 弱训强（4B→30B） |
| 29 | [Soft-SVeRL](../sources/soft-sverl.md) | `framework` | 5/3/4 | - / ★ / - / ✓ / ★ | - / - / ✓ / - / ✓ | Checklist 偏差-方差 Theorem 1、Always-Yes Collapse 根因、金标+保守 Replay 防坍 |
| 30 | [SOL-ExecBench](../sources/sol-execbench.md) | `benchmark` | 5/5/5 | ★ / ★ / ★ / ★ / ★ | ★ / ★ / ★ / ★ / ★ | SOLAR 光速上界与 SOL Score（$r=0.981$）、七层反作弊捕 14.5% 作弊、对抗排雷 |
| 31 | [SpecEngineeringBench](../sources/specengineeringbench.md) | `benchmark` | 5/4/3 | ★ / - / ✓ / ★ / - | ★ / ★ / ★ / ★ / - | 去 Issue 中性 PRD + 多缺陷共存、戳穿 67.44% 空壳测试假象、Harbor `nftables` |
| 32 | [SWE-Gym](../sources/swe-gym.md) | `data-env-synthesis` | 4/5/4 | - / - / - / ★ / ★ | - / ★ / ✓ / - / ★ | 真实仓库可执行环境 + On/Off-Policy 混合 ORM Best@K、Git 历史泄漏反面教材 |
| 33 | [大bench时代生存指南](../sources/terminal-bench-trajectory-guide.md)`*` | `essay` | 4/5/3 | ★ / - / ✓ / ★ / - | ★ / ★ / ✓ / - / ★ | 「找→切→造→跑」真实翻车轨迹挖矿、反事后提示泄漏、判分器双检（`partial-access`） |
| 34 | [TritonBench](../sources/tritonbench.md) | `benchmark` | 4/5/3 | ✓ / - / ✓ / ✓ / - | ★ / - / ★ / ✓ / ✓ | 真实+长尾双通道互补、多分支测试、参考解自审与幸存者偏差警示 |
| 35 | [ViDoRe V3](../sources/vidore-v3.md) | `benchmark` | 5/5/3 | ★ / ★ / ★ / - / ★ | ★ / - / ★ / ★ / ★ | 盲上下文出题破抽取偏置、98% 高召回预筛、6-LLM 闭卷分层、Gwet's AC2 |
| 36 | [WideSearch](../sources/widesearch.md) | `benchmark` | 5/5/3 | ★ / ★ / ★ / ★ / ★ | ★ / - / ★ / ★ / ★ | 宽表查全破饱和、主键语义 Join + 列级混合判分、逐题人机 ≥95% 返工门禁 |

---

## 四、两阶段接口契约、数据流与 12×12 模式配对架构

### 4.1 Phase-1（$1 < t \le N$）与 Phase-2（$t > N$）状态机与读写边界

```mermaid
sequenceDiagram
    autonumber
    participant H as 人类专家 (Human)
    participant C as Creator Agent
    participant B as Builder Agent System
    participant R as 隔离 Runtime (Harbor/Docker)
    participant J as Judge Agent
    participant E as Editor Agent
    participant JKB as kb/judge-kb/ (Dual KB #1)
    participant BKB as kb/builder-kb/ (Dual KB #2)

    Note over C,BKB: 冷启动 Ingest：编译 L3 原始层 → 36 SourceCard + 12 JudgePattern + 12 BuilderPattern
    C->>JKB: 写入初始先验 JudgePattern (weight ∈ [0,1])
    C->>BKB: 写入初始先验 BuilderPattern (weight ∈ [0,1])

    rect rgb(235, 245, 255)
    Note over H,JKB: Phase-1：Judge 校准期 (1 < t ≤ N, 典型 N=3) — Builder 固定, Judge KB 演进
    B->>R: 输出标准 Recipe 包 (任务 + 环境 + 参考解 + 初始判分器)
    R-->>J: 返回沙箱白盒三联测 & 多基线探针产物 (物理隔离容器)
    JKB-->>J: 只读加载高权重 JudgePattern
    J-->>E: 输出四维评分 (s1~s4) + 案例级 Trace + 跨源组分歧对
    E->>H: 仅推送「同维度跨源组分歧对 + 随机锚点」采集稀疏偏序真值
    H-->>E: 返回盲测人工偏序真值 (FIT / CHECK / 密封 CONFIRM)
    E->>JKB: 经 CHECK_IMPL → CHECK_EFF → 密封 CONFIRM 更新规则与 weight<br/>(回滚丢改动, 永久留存失败 Lesson 到 kb/log.md)
    Note over JKB: 校准收敛 → 所有价值/偏序 JudgePattern 置 status: frozen 🔒
    end

    rect rgb(240, 252, 240)
    Note over B,BKB: Phase-2：Benchmark 生产期 (t > N) — Judge KB 冻结 🔒, Builder 飞轮全自动演进
    BKB-->>B: 只读加载按阶段过滤的高权重 BuilderPattern
    B->>R: 生成新批次候选 Recipe 包 (World→Scene→Task / Harbor)
    R->>R: 执行前置门控 (Ref≥0.9 ∧ 白盒正负例 ∧ 变异/泄漏扫描 ∧ 行为探针)
    R-->>J: 仅提交通过硬门控的候选包与剥离思维链的探针轨迹
    JKB-->>J: 只读加载已冻结 JudgePattern 🔒
    J-->>E: 返回四维多维评估报告 + 缺陷归因轨迹 + 环外 Held-Out 审计分
    E->>B: [短期局部修复] env_builder 修码或单任务临时 Prompt 调整
    E->>BKB: [长期通用经验] 经 ID+OOD 双报验证后写回 BuilderPattern 与 weight<br/>(回滚留存 Lesson; 绝不触碰冻结的 Judge KB!)
    end
```

### 4.2 跨 Agent 标准化数据契约（Interface Payloads）

为杜绝“自由文本交接失真”，双库边界上的三次核心交接强制使用强类型结构化载荷：

1. **契约 A：`Builder → Runtime → Judge`（`BenchmarkRecipeBundle`）**
   - `metadata`：`task_id`、`domain`、`grounding_hashes`（只读源数据 SHA256）、`leakage_group_id`、`economic_anchor`（估时/价值）；
   - `agent_visible`：`instruction.md`（中性工单口吻，严禁含方法名/答案线索）、`input_files/`、`environment/Dockerfile`（已剥 `.git` 与未来提交）；
   - `verifier_private`（物理隔离挂载）：`reference_solution/`、`verifier/`、`validation_cases`（至少含 1 正例 + 1 负例 + 1 等价解）与 `rubric.json`；
   - `probe_report`：参考解得分（须 $\ge 0.9$）、白盒三联测与零 LLM 变异评级（须 `TIGHT`）、环内强弱基线探针分桶与方差（`UNSOLVABLE / KEEP / TRIVIAL`）。

2. **契约 B：`Judge → Editor`（`MultiDimJudgeReport`）**
   - `version_lock`：`(subject_id, scaffold_id)` 十一字段哈希、`judge_kb_commit`、`leaderboard_comparable`；
   - `four_dim_scores`：$s^{(1)}$（Question）、$s^{(2)}$（Rubric）、$s^{(3)}$（Solvability）、$s^{(4)}$（Rule/Anti-Hack）分维度打分及置信度；
   - `diagnostic_traces`：逐项中间观测（`Task Sheet → Observations`）、失败类型标签（严格区分 `exit=2` 基建故障与 `exit=1` 能力/题目缺陷）、以及二次复核状态（`confirmed` vs `dismissed`）；
   - `routing_hint`：明确建议 `route=env_builder`（修实现）、`route=planner`（改规格/难度）、`route=short_term_prompt` 或 `route=long_term_kb`。

3. **契约 C：`Editor → Dual KB & kb/log.md`（`RatchetUpdateRecord`）**
   - 必须写明：`phase`（Phase-1 仅允许写 `kb/judge-kb/`；Phase-2 仅允许写 `kb/builder-kb/`）、`parent_checkpoint_B`、`check_impl_passed`（bool + Trace 证据 ID）、`check_eff_delta`（含对照保护集回归检查）、`confirm_promoted`（密封集裁决）、`id_vs_ood_delta`、`action`（`Confirm | Stage | Roll back`）与**永久保留的 `failure_lesson` / `falsified_rule_blacklist`**。

### 4.3 12 `JudgePattern` × 12 `BuilderPattern` 攻防配对全图

`Judge KB`（[`../judge-kb/_index.md`](../judge-kb/_index.md)）的 12 条评判模式与 `Builder KB`（[`../builder-kb/_index.md`](../builder-kb/_index.md)）的 12 条造题模式并非各自孤立，而是构成**“前手造题构造 ↔ 后手独立核验”的严密配对防线**（具体单卡详情与动态权重请按需钻取各自 `_index.md`）：

| 协同环节 | `Builder KB` 造题模式（[查看全部 12 卡](../builder-kb/_index.md)） | 配对的 `Judge KB` 验收/校准模式（[查看全部 12 卡](../judge-kb/_index.md)） | 配对闭环解决的核心失效模式 |
| :--- | :--- | :--- | :--- |
| **1. 需求真实性与蓝图锚定** | ① `bkb-psychometric-blueprint-and-grounded-spec`（心理测量蓝图 + 只读 Grounding）<br>② `bkb-trajectory-mining-and-failure-slicing`（真实翻车轨迹挖矿与前夕切片） | ① `jkb-real-workflow-and-counterfactual-necessity`（真实工作流溯源与反事实挑战检查）<br>② `jkb-anti-leakage-and-prompt-neutrality`（题干中性化、反事后提示与闭卷记忆审计） | 根治“纯自主造出饱和玩具题（98.0 分）”、防题干泄密方法名或塞入事后人类提示 |
| **2. 受控构造与 Rubric 路由** | ③ `bkb-structured-executor-and-contrastive-refinement`（大脑-小脑状态机 + 错题对比精炼）<br>④ `bkb-formula-and-programmatic-oracle-synthesis`（先验公式逆向设题 + 可执行 Oracle） | ③ `jkb-atomic-checklist-and-weighted-rubric`（原子 Checklist 偏差-方差权衡与价值加权）<br>④ `jkb-hybrid-code-and-agent-judge-routing`（状态优先 + 交付物 Agent-as-a-Judge 路由） | 防止无约束单 Agent 产率崩至 18.8%、消除序列化文本抹平 Excel 公式、避免盲目拉长清单 |
| **3. 环境真值源与容器隔离** | ⑤ `bkb-single-source-of-truth-world-scene-task`（`World→Scene→Task` 单一真值源）<br>⑥ `bkb-recipe-runtime-and-harbor-containerization`（`Recipe+Runtime` + Harbor/OCI 封装）<br>⑦ `bkb-generator-discriminator-isolation-and-frozen-snapshots`（生成-判别隔离 + 冻结快照） | ⑤ `jkb-hard-availability-fuse-and-rework-penalty`（可用性硬熔断、零免费分 Guard 与返工负权）<br>⑥ `jkb-sandbox-isolation-and-hardware-antihack`（三作业隔离、锁频清 L2、CUPTI 与密钥中继）<br>⑦ `jkb-harness-anti-drift-and-honest-failure-taxonomy`（`scaffold_id` 锁、诚实硬报错与进度超时） | 杜绝题干/环境/判分器三套口径脱节、封堵 14.5% 硬件/缓存/Git 历史作弊与空文件拿正分 |
| **4. 信息差真值与双向可解性** | ⑧ `bkb-multi-source-asymmetry-and-cross-verification`（多源信息差设题与多路 Oracle 池化） | ⑧ `jkb-oracle-solvability-and-nugget-support-gate`（参考解 $\ge 0.9$ 准入 + 全 Nugget 支撑检查）<br>⑨ `jkb-equivalence-and-bidirectional-verifier-audit`（等价解防误杀 + 双向门控与二次复核） | 消灭无证据不可解脏题、堵死“全拒/全过”投机，同时防止过严判分误杀合法替代解 |
| **5. 抗饱和加压与探针筛选** | ⑨ `bkb-continuous-upper-bound-and-budget-asymmetry`（连续物理上界与高优化空间）<br>⑩ `bkb-recasting-saturated-benchmarks-and-efficiency-metrics`（饱和数据集重铸与宽深效率加压）<br>⑪ `bkb-behavior-probe-and-solvability-bucketing`（多基线行为探针、对抗排雷与可解性分桶）<br>⑫ `bkb-irt-sparse-selection-and-heldout-anti-overfit`（心理测量学 IRT 稀疏筛选与环外 Held-Out 防过拟合） | ⑩ `jkb-whitebox-contract-and-mutation-audit`（白盒正负例契约 + Docker Gold-Sanity + 零 LLM 变异）<br>⑪ `jkb-disagreement-mining-and-check-confirm-evolution`（分歧采样 + `CHECK_IMPL/EFF` + 密封确认）<br>⑫ `jkb-judge-isolation-freezing-and-bias-controls`（双库冻结、双序互换一致率、Gwet's AC2 与噪声带） | 将可学习任务率从 21.4% 推至 58.5%，拦截 61.9% 坏增强测试，以 <3% 稀疏锚点保序防过拟合并杜绝 Always-Yes 坍塌 |

---

## 关联导航
- 上游总览：驱动上述双库协同演化的核心闭环引擎设计 → [Auto-Research 与闭环自演化前沿综述](./01-auto-research-landscape.md)
- 垂域实证：双库判准在 22 套基准上的横向体检结果 → [首版「Benchmark 大众点评」跨领域质量审计](./03-benchmark-dianping-audit.md)
- 演进前沿：双库切分仍待实验验证的 5 大矛盾与 `H1–H6` → [跨文献五大矛盾与 Auto-Research 核心研究假设](./04-open-tensions-and-hypotheses.md)
- 双库直达：[Judge KB 索引（12 卡）](../judge-kb/_index.md) · [Builder KB 索引（12 卡）](../builder-kb/_index.md) · [36 篇原始文献索引](../sources/_index.md)
