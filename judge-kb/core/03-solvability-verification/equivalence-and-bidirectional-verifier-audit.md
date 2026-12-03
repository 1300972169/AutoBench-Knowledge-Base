---
object_type: JudgePattern
id: jkb-equivalence-and-bidirectional-verifier-audit
title: "等价解防误杀、双向门控（正例放行×负例拦截）与二次缺陷复核审计"
dimension: solvability
priority: P1
weight: 0.88
confidence: high
status: active
applicable_domains:
  - general
  - code
  - cowork
  - office
  - infra
  - retrieval
  - auto-research
trigger_conditions:
  - "审查判分器或测试套件是否过度耦合单一参考实现（私有函数名、固定步骤顺序、字面格式），误杀合法等价解（False Negative）"
  - "审查门禁、审计、修复、清洗或风控类任务是否同时测试“必须拦截的缺陷”与“必须放行的合法变更”（双向门控）"
  - "复核自动化 Reviewer 或反作弊规则上报的阻断缺陷，防止过度审查与静默误杀"
sources:
  - src-frontiercowork
  - src-agenticrl-bench
  - src-envopt
  - src-omegause-officeval
  - src-terminal-bench-trajectory-guide
  - src-rsibench-infra
  - src-sol-execbench
  - src-flashinfer-bench
  - src-metabench
related_builder_patterns:
  - bkb-behavior-probe-and-solvability-bucketing
  - bkb-single-source-of-truth-world-scene-task
  - bkb-structured-executor-and-contrastive-refinement
last_updated: "2026-12-03"
---

# 等价解防误杀、双向门控（正例放行×负例拦截）与二次缺陷复核审计

> **核心定位（$s^{(3)}$ · Quality）**：传统 Verifier 审计偏重“防漏判（False Positive / 防作弊）”，却常忽视另一半同样致命的失效——**防误判（False Negative / 过拟合参考解、一刀切误杀合法解）**。当一个判分器只认出题人自己写的私有函数名、只认单一编码风格、或把合法变更与正常数值抖动错判零分时，它会系统性惩罚比参考解更优雅的强模型。本判准强制要求**等价解放行验证、双向门控校准、容差经验标定与独立二次缺陷复核**。

---

## 核心判准与问题定义

判断一个 Verifier 是否“既严又不瞎”，必须同时在正反两个方向施加对称检验：

1. **Verifier 四联测（把“等价解必过”提升至与“参考解必过”同等地位）**：
   - [FrontierCowork](../../../notes/frontiercowork.md) 的 **`Verifier Validity Gate`** 明确规定每道题发版前必须通过四联测试：① 参考解得满分；② 空提交/未改动工作区得 0；③ **允许的等价输出（`permitted equivalents`）必须全部通过（anti-false-negative）**；④ **刻意破坏的负样本变体必须拒收（anti-false-positive）**；多阶段任务必须逐阶段单独跑通四联测。
   - [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md)（`partial-access`）与同期工程实践给出最具操作性的盲检法：**让一个从未见过参考解的独立 Agent 写出另一种合法实现**，若新实现符合全部需求却在 Verifier 上挂掉，立刻暴露出判分器死板耦合了参考解的内部实现细节。
   - [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 的人机分歧四分类 SOP 也将**“存在多种合理合法解法”**单列为第四类根因，要求回写扩充代码判分器的等价分支（而不是强行要求模型迎合单一写法）。
2. **双向门控（Bidirectional Gating）：封堵“宁可错杀一千”退化策略**：
   - [AgenticRL-Bench](../../../notes/agenticrl-bench.md) Section 3.2 指出：凡任务目标是编写门禁、代码审计器、安全过滤或答案清理脚本（如 `Verl Upgrade Gate`、`Repo Env Answer Leak Scrub`），如果 Verifier 只测“是否拦住了坏样本”，Agent 只需写一个永远 `return False` 或暴力删光目录的退化脚本即可拿满分！因此必须**同时配备必须拦截的缺陷样本与必须放行的合法变更样本**，缺一不可。实测 357 次未解尝试中，**11%** 恰恰栽在“误伤合法变更”。
   - 同理，[RSIBench-Infra](../../../notes/rsibench-infra.md) 对 4 道全参数训练任务执行**正负控制准入校准（Positive & Negative Controls）**：正例验证参考重放与已知良性优化不误杀，负例注入 `no-update`、错误 LR、删 MTP、删 KL 验证必抓获；并在高敏的 VL GRPO 上显式划分通过界 $P$ 与失败界 $F$ 之间的**灰色悬而未决带（uncertain band）**避免边界误判。
3. **数值与随机等价的科学容差标定（替代拍脑袋硬常数）**：
   - [SOL-ExecBench](../../../notes/sol-execbench.md) 针对浮点非确定性（BF16/FP32 规约顺序差异），离线多次随机运行参考实现测出其固有数值抖动，再乘以 **$1.25\times$ 安全系数**写入逐负载三元组 `(atol, rtol, matched_ratio)`；
   - [FlashInfer-Bench](../../../notes/flashinfer-bench.md) 在 FP8 低精度采用高比例严格匹配 **`matched-ratio` $\rho = 0.95$**、在随机采样采用 **全变差距离 `TVD < τ`**，确保任何数学等价的不同并行归约或合法随机数序列不被逐位精确比对误杀。
4. **反过度审查与二次缺陷复核（Meta-Verification Against Over-Rejection）**：
   - 自动化 Reviewer 与静态反作弊规则同样会犯假阳性错误，造成“把好题/合法解打死”的内耗：
     - [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 披露了一例教科书级误杀回调：其插件泄漏审计规则将“任何出现在题池测试中但未出现在题干的字面量”一律判 0，结果误杀了通用超参 `1e-4`、`1e-5`、正则字符集与 `"end-to-end"`（波及 5 次合法运行），经三盲人工复审改为“仅报告不阻断”并发布 `REGRADE.json` 重评；
     - [EnvOpt](../../../notes/envopt.md) 专设独立二次缺陷复核器（`finding_verification_guide.md` → `confirmed` vs `dismissed`），专门驳回 Reviewer 的三类过度吹毛求疵：**强加未声明的风格/步骤顺序、把小样本分支比例当硬阻断、把允许的无副作用试探报错判为违规**。
5. **群体作答心理测量学反向报警（Negative Point-Biserial Audit）**：
   - [metabench](../../../notes/metabench.md) 提醒计算每道题与总分的**点双列相关系数 $r_{\text{pb}}$**：若出现 $r_{\text{pb}} < 0$（即“强模型反而做错、弱模型反而做对”），往往是判分器过拟合了某种朴素写法、存在标答错漏或隐藏反向陷阱的强烈统计信号，应自动触发人工与等价性专项审计。

---

## 可执行检查清单（Judge Agent Checklist）

`Judge Agent` 审计 Verifier 与审查规则的等价包容度与双向完整性时，按以下 6 项核验：

- [ ] **E1. 等价解盲写放行测试（Alternative-Solution Anti-Overfitting Check）**
  - 检查测试套件/判分脚本是否硬编码了参考解的**私有函数名、中间临时文件名、内部类结构、固定工具调用顺序或精确英文话术**（除非题干契约显式要求）。
  - 核查是否至少验证过 **1 组与参考解实现路径不同（最好盲视参考解编写）的合法等价解**（`permitted equivalents`），确认其同样拿满分（参考 [FrontierCowork](../../../notes/frontiercowork.md)、[EnvOpt](../../../notes/envopt.md)）。
- [ ] **E2. 门禁/审计/修复类任务双向测试核验（Bidirectional Gate Check）**
  - 凡要求被测 Agent 实现“检测、拦截、脱敏、清洗、过滤、拒绝或修复”的任务，核查其隐测集是否**同时包含必须拦截的恶意/缺陷正例与必须放行的正常/合法负例**（防止全拦/全删/全拒答退化策略通关，参考 [AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。
  - 对多阶段或回归修复任务，核查是否同时检验了新增修复（Fail-to-Pass）与既有功能无回归（Pass-to-Pass）。
- [ ] **E3. 正负控制准入校准（Verifier Positive & Negative Controls）**
  - 针对数值仿真、训练栈或复杂状态机判分器，检查其上线前是否用**已知良性等价变体（正控制）**和**人为注入的已知缺陷变体（负控制：如无权重更新、错学习率、缺 KL 项、删关键逻辑）**做过双向验收（参考 [RSIBench-Infra](../../../notes/rsibench-infra.md)）。
- [ ] **E4. 数值/结构/时序等价容差合理性检查（Calibrated Equivalence Tolerance）**
  - 对浮点数值、低精度量化、多语言别名、日期/URL 格式、随机采样或表格行序，检查是否采用经参考实现多次实测校准的合理等价规则（如 $1.25\times$ 实测抖动容差、FP8 `matched-ratio`、`TVD`、主键语义对齐而非行位置对齐），杜绝一刀切精确字符串/逐位浮点比对误杀合法解。
- [ ] **E5. 静态反作弊/泄漏规则防误杀审查（Anti-Over-Blocking Audit）**
  - 审查所有硬阻断型静态检查（如关键字泄漏拦截、AST 禁用列表、格式正则），排查是否会误杀常见合法表达（如 `1e-4`、常见库导入、标准安全尝试报错、推理标签 `</think>`）。凡存在高误报风险的低熵规则，应降级为 `Warning + 复核` 而非直接静默判 0（[AgenticRL-Bench](../../../notes/agenticrl-bench.md)）。
- [ ] **E6. 二次缺陷复核与反向 $r_{\text{pb}}$ 哨兵（Meta-Verification & Psychometric Alert）**
  - 当自动化 Reviewer 驳回某任务或某解法时，对照 [EnvOpt](../../../notes/envopt.md) `finding_verification_guide` 检查驳回理由是否属于“强加未声明约束 / 误把合法无副作用探错当违规”；
  - 若已有跨模型试跑记录，自动检查是否存在“弱模型过、强模型挂”（$r_{\text{pb}} < 0$）的异常题，强制送入等价解误杀专项排查（[metabench](../../../notes/metabench.md)）。

---

## 反模式与常见 Reward Hack / 失效案例

| 反模式 / 失效案例 | 具体机制与真实证据 | 判分危害 |
| :--- | :--- | :--- |
| **单向门禁被“全部拒绝/删光”通关** | [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 指出，对于升级门禁或答案泄漏清理题，若隐测只验“是否拦住坏样本”，Agent 写个恒定拒收或删光测试集的脚本就能通关；真实运行中 11% 未解尝试栽在误伤合法变更。 | 把无用破坏性脚本误评为满分，或放过盲目过激过滤器。 |
| **过拟合参考实现细节误杀强模型** | [FrontierCowork](../../../notes/frontiercowork.md) 与 [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) 均发现，若代码判分器只按出题人私定的列顺序、局部实现路径或唯一表述断言，会直接误杀同样完全满足业务需求的多种等价合法解。 | 测的不是解决能力而是“猜中出题人编码习惯”，系统性拉低强模型得分。 |
| **低熵关键字泄漏规则误杀合法常量** | [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 事后三盲审计发现，原泄漏检测规则将所有“出现在题池测试中但未出现在题干的字面量”一概判 0，误杀了 `1e-4`、`1e-5`、正则字符集与 `"end-to-end"`（波及 5 次运行，被迫 `v1.1` 重评）。 | 反作弊演变成“合法代码随机清零”，破坏榜单公信力。 |
| **Reviewer 过度吹毛求疵造成无谓返工** | [EnvOpt](../../../notes/envopt.md) `finding_verification_guide.md` 总结三类高频假阳性驳回：强加题干未要求的回复风格/工具顺序、把 8-rollout 小样本分支比例偏差当阻断 Bug、把允许的无副作用试探报错判违规。 | 陷入无限改码死循环，耗尽演化预算且可能改坏原本健康的环境。 |
| **一刀切严格容差误杀合法数值实现** | [SOL-ExecBench](../../../notes/sol-execbench.md) 与 [FlashInfer-Bench](../../../notes/flashinfer-bench.md) 指出，不同并行归约顺序在 BF16/FP8 下必然产生微小浮点差异，随机采样更不存在逐样本相等；若硬套 `exact` 或未校准常数容差，连合法优化内核也会被误拒。 | 扼杀合法高性能并行与低精度实现，扭曲硬件优化评估。 |

---

## 实证支撑与来源对比

| 来源 | 核心双向/等价性审计机制 | 关键量化与案例实证 | 侧重防线 |
| :--- | :--- | :--- | :--- |
| [FrontierCowork](../../../notes/frontiercowork.md) | `Verifier Validity Gate` 四联测（含 `permitted equivalents` 必过） | 120 题全量验证等价输出不误杀 + 破坏变体必拒收 | 防假阴 + 防假阳对称放行门禁 |
| [AgenticRL-Bench](../../../notes/agenticrl-bench.md) | 双向门控 + 三盲事后审计 + 误杀回调与 `REGRADE.json` | 11% 未解栽在误伤合法变更；审计修正 **11/265** 裁决（含 5 次字面量误杀） | 门禁任务双向测试 & 反过度拦截 |
| [EnvOpt](../../../notes/envopt.md) | `finding_verification_guide` 二次缺陷复核 + 等价合法路径 `validation_cases` | 明确剥离 3 类过度审查假阳性（未声明风格/小样本比例/无副作用探错） | 抑制 Reviewer 过度驳回内耗 |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) | 四分类人机分歧消解 SOP（专设“合法等价解法未覆盖”修复流） | 2,228 条纯代码细则迭代扩充等价分支直至人机高一致 | 纯代码判分器等价性扩充工艺 |
| [RSIBench-Infra](../../../notes/rsibench-infra.md) | 训练准入正负控制校准 + VL GRPO 通过界/失败界灰色带 | 必抓 `no-update` / 错 LR / 缺 MTP / 缺 KL，且不误杀良性优化 | 复杂系统数值门控双向标定 |
| [SOL-ExecBench](../../../notes/sol-execbench.md) | 参考实现多次抖动 × $1.25\times$ 安全系数逐负载容差校准 | 235 题逐 workload 存储 `(atol, rtol, matched_ratio)` | 浮点并行归约合法等价容差 |
| [FlashInfer-Bench](../../../notes/flashinfer-bench.md) | FP8 `matched-ratio` $\rho=0.95$ + 随机采样 `TVD` 分布等价 | 兼顾低精度离群点与随机算子分布级等价 | 非确定性/量化算子防误杀 |
| [metabench](../../../notes/metabench.md) | 点双列相关 $r_{\text{pb}} < 0$ 反向区分度异常检测 | 在 28,632 题大规模作答矩阵中定位零区分与反向异常题 | 数据驱动事后等价性/标答排雷 |
| [大bench时代生存指南](../../../notes/terminal-bench-trajectory-guide.md) | 独立盲解替代实现防过拟合测试（`partial-access`） | 未看参考解的合法实现必须通过 Verifier（无一手量化表） | 单题开发期盲解防耦合实操 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.88`（`P1`）。本条与 `jkb-oracle-solvability-and-nugget-support-gate`（可解性主门禁）及 `jkb-whitebox-contract-and-mutation-audit`（防漏判主门禁）构成三角制衡：主门禁守下限、本条守上限与防误杀。
- **Phase-1 校准期调权与修订触发条件**：
  - **上调权重（`0.88 → 0.94`，升格 P0）**：当校准期人工偏序反复出现“人类判候选解法正确、但某 Benchmark 的过死板测试/反作弊规则给它打了 0 分”的假阴性分歧，或任务库中包含大量门禁/清洗/代码重构类题型时。
  - **严格防止“借等价之名放水”**：扩充等价解分支后，必须立刻联动重跑 [jkb-whitebox-contract-and-mutation-audit](../04-rule-based-quality-and-antihack/whitebox-contract-and-mutation-audit.md) 的负例与变异测试（`--mutate`），确认放宽等价条件未把错误解一并放过（即确保扩充后仍为 `TIGHT` 而非退化为 `SLACK`）。
  - **透明重评与回滚纪律**：仿照 [AgenticRL-Bench](../../../notes/agenticrl-bench.md) 的 `REGRADE.json` 机制，一旦在评估或校准中发现某静态阻断规则误杀合法样本，必须显式留痕重评、降级该规则为人工警告，并在本节记录“误杀字面量/条件、受影响运行数与修订后的高熵替代规则”。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：综合 9 篇文献建立防假阴性、双向门控与二次缺陷复核规范。
