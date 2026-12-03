# Judge KB Index（评价、核验与校准知识库 · Layer 1）

> **核心定位**：回答 AutoBench 双知识库的第一核心问题——**“如何判断一个 Benchmark、一道题或一个判分器本身是否对齐真实业务价值、是否无泄漏且可解、是否防 Reward Hacking，以及如何以最小人类偏序成本把 Judge 校准至可信并安全冻结？”**
>
> - **覆盖统计**：**5 大支柱维度** · **12 张原子 `JudgePattern` 卡片**（9 张 `P0` + 3 张 `P1`） · 溯源 **34 / 36** 篇一手实证 `SourceCard`（严格排除 2 篇受访问限制且自注不可作高权判准的 `partial-access` 卡片，避免幻觉外推）
> - **契约与边界**：遵循 [`AGENTS.md`](../../AGENTS.md) 与 [`SCHEMA.md`](../../SCHEMA.md) 规范，严守与 `Builder KB` 的职责分离；全部卡片当前 `status: active`（待 Phase-1 校准收敛后统一切换为 `frozen`）。

---

## 一、角色路由与运行模式指南（Agent Operating Guide）

### 1. 给 `Judge Agent`（只读、无状态评估者）

**渐进式加载纪律**：启动时**严禁一次性加载全部 12 张卡片**。先依据当前待评维度与任务类型在本索引表筛选 **3–5 张**高权重（`P0` 必载 + 对应领域 `P1`）卡片按需精读；仅在需要具体 Rubric 模板或 Verifier 代码先例时再钻取 [`kb/sources/_index.md`](../sources/_index.md)。

| 运行阶段 | 工作模式 | 输入与隔离契约 | 核心加载与执行策略 |
| :--- | :--- | :--- | :--- |
| **Phase-1 校准期**（$1 < t \le N$） | **Calibration Pairwise Mode**（成对偏序校准模式） | 输入匿名化的候选对 `(A, B)`，**隐藏系统/来源身份与思维链**；强制执行 **A↔B 位置互换双测**（仅双序一致命中才计对，防位置偏置）。 | ① 加载对应维度的 `JudgePattern` + [`jkb-judge-isolation-freezing-and-bias-controls`](./05-judge-calibration-and-meta-eval/judge-isolation-freezing-and-bias-controls.md)；<br>② 必须输出可诊断的**中间观测 Trace**（支撑 `Editor Agent` 做 Implementation Check 与 Blind Second Reader 量表饱和诊断）；<br>③ 严禁读取密封 `CONFIRM` 集标签。 |
| **Phase-2 生产期**（$t > N$） | **Production Pointwise Mode**（单样本独立评分模式） | 仅输入**单个**待评 Benchmark / 单道题及其产物与运行日志，**绝不偷看对手样本或历史人类标签**；对高方差开放维度执行 3 次独立采样取中位数。 | ① 优先加载本库中 `status: frozen` 的高权重 `P0` 卡片；<br>② **工具先于推理**：先跑确定性前置门禁（参考解 Docker 实跑、空/损坏归零、`--mutate` 变异扫描、泄漏扫描），再由异族模型做语义维度打分；<br>③ 严格执行 **Hard-Error over Silent-Zero**（基建错报 `HARNESS_ERROR` / exit 2，绝不静默归零）。 |

### 2. 给 `Editor Agent`（校准期维护者与冻结守门人）

- **Phase-1 校准期（$1 < t \le N=3$，读写范围：`kb/judge-kb/` + `kb/log.md`）**：
  1. **主动分歧采样**：依据 [`jkb-disagreement-mining-and-check-confirm-evolution`](./05-judge-calibration-and-meta-eval/disagreement-mining-and-check-confirm-evolution.md)，优先推送「同维度跨源组反向分歧 + 哈希随机锚点」样本对供人类标偏序（将有效标注产率提效 +37.3%，压低平局率 36% → 13%）；
  2. **任务互斥三切分**：严格划分 `FIT`（写诊断改卡片）、`CHECK`（检验 `Confirm / Stage / Roll back`）与**对演化 Agent 完全密封的 `CONFIRM` 集**（仅返晋升布尔与全局 `B` 分，配递增 spending threshold）；
  3. **先查实现再查效果**：任何卡片修订先核查 `Judge Agent` Trace 是否真实观测并消费了新规则（Implementation Check），未生效则留原地修补；确认实现无误后再验 `CHECK` 一致率增量与对照保护集零回归（Effectiveness Check）；
  4. **回滚保诊断铁律**：一旦候选修订被回滚（`W ← R`），必须将失败假设、失败归因（`impl_fail` vs `eff_fail`）、回归案例 ID 与已证伪规则黑名单永久写进该卡片的「演化与校准笔记」及 `kb/log.md`，杜绝跨轮重复试错。
- **第 $N=3$ 轮收敛冻结规则（Freezing Protocol）**：
  1. 当密封 `CONFIRM` 集各维度人类偏序一致率稳定达标（或达到 $N=3$ 轮上限）并经人工显式确认后，将全部 12 张 `JudgePattern` 卡片的 `status` 统一锁定为 **`frozen`**，同时将最终 `weight` 快照、双序一致率与 `scaffold_id` 指纹写入 `kb/log.md`；
  2. **Phase-2（$t > N$）严格只读边界**：`Editor Agent` 严禁再修改冻结的 `kb/judge-kb/`（仅演化 `kb/builder-kb/` 与 `Builder Agent System`），彻底切断“既当裁判又当选手”导致的 Always-Yes Collapse（实证可致性能暴跌 -18.8 pp）；
  3. **唯一受控例外（$s^{(4)}$ 安全热补丁）**：若外部 Held-Out 审计或红队测试在沙箱层捕获新型物理/运行时 Reward Hack，必须走**人工显式审批的版本晋升（Patch Release）**，仅在 `04-rule-based-quality-and-antihack/` 追加确定性检测条目并留痕，**绝不改动已冻结的 $s^{(1)}\text{--}s^{(3)}$ 语义品味权重**。

---

## 二、五维全量判准矩阵（12 张 `JudgePattern` 卡片）

### 维度 1：`question` ($s^{(1)}$ · Direction) — 题目真实性与反泄漏对齐

| 卡片名称（点击钻取） | ID | Priority | Weight | Trigger（典型触发条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [真实工作流溯源、构念蓝图与反事实挑战必要性审查](./01-question-alignment/real-workflow-and-counterfactual-necessity.md) | `jkb-real-workflow-and-counterfactual-necessity` | `P0` | `0.92` | 审查题目是否源于真实业务痛点/一手 Grounding，核验构念蓝图、经济加权与反事实挑战必要性 | 11 |
| [题干中性化、反线索/答案泄漏与防参数记忆捷径审计](./01-question-alignment/anti-leakage-and-prompt-neutrality.md) | `jkb-anti-leakage-and-prompt-neutrality` | `P0` | `0.95` | 审查题干思路/清单泄漏、4 类环境隐性线索、推理期题型元信息隐藏与闭卷/去模态先验捷径 | 11 |

### 维度 2：`rubric` ($s^{(2)}$ · Direction) — 评分细则、硬熔断与混合路由

| 卡片名称（点击钻取） | ID | Priority | Weight | Trigger（典型触发条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [可用性硬熔断、零免费分不变式 Guard、返工负向惩罚与防对冲指标设计](./02-rubric-design/hard-availability-fuse-and-rework-penalty.md) | `jkb-hard-availability-fuse-and-rework-penalty` | `P0` | `0.93` | 审查乘性可用性/正确性熔断、空提交零免费分 Guard、对称返工负权零截断与防撒大网对冲分母 | 10 |
| [原子 Checklist 拆解、偏差-方差权衡与分层价值加权 Rubric 规范](./02-rubric-design/atomic-checklist-and-weighted-rubric.md) | `jkb-atomic-checklist-and-weighted-rubric` | `P0` | `0.90` | 审查原子拆解 4 类失败模式、偏差-方差 MSE 边界、离散业务/经济加权及全集防幸存者偏差聚合 | 7 |
| [状态优先程序化核验、交付物 Agent-as-a-Judge 与混合判分路由决策树](./02-rubric-design/hybrid-code-and-agent-judge-routing.md) | `jkb-hybrid-code-and-agent-judge-routing` | `P1` | `0.86` | 审查纯代码 / 列级混合 / 沙箱 Agent-as-a-Judge / 最小化主动取证 VLM 路由选型，防序列化抹平活公式 | 9 |

### 维度 3：`solvability` ($s^{(3)}$ · Quality) — 可解性、证据闭环与等价防误杀

| 卡片名称（点击钻取） | ID | Priority | Weight | Trigger（典型触发条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [参考解准入门控、全 Nugget 语料支撑核验与闭环可计算性检查](./03-solvability-verification/oracle-solvability-and-nugget-support-gate.md) | `jkb-oracle-solvability-and-nugget-support-gate` | `P0` | `0.95` | 审查参考解隔离实跑准入、隐藏规则可推导性、公开接口可达、全 Nugget 语料支撑与公式可计算性 | 12 |
| [等价解防误杀、双向门控（正例放行×负例拦截）与二次缺陷复核审计](./03-solvability-verification/equivalence-and-bidirectional-verifier-audit.md) | `jkb-equivalence-and-bidirectional-verifier-audit` | `P1` | `0.88` | 审查判分器是否过度耦合参考解误杀等价实现、门禁/清理类任务双向测试完整性及反过度拦截复核 | 9 |

### 维度 4：`rule-based-quality` ($s^{(4)}$ · Quality) — 白盒变异、隔离反作弊与防漂移

| 卡片名称（点击钻取） | ID | Priority | Weight | Trigger（典型触发条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [白盒契约测试、Docker 金标准门控、零 LLM 变异测试与对抗性作弊探针](./04-rule-based-quality-and-antihack/whitebox-contract-and-mutation-audit.md) | `jkb-whitebox-contract-and-mutation-audit` | `P0` | `0.97` | 审查测试套件与代码判分器判别力（Docker 金标双测、零 LLM `--mutate`、双快照 F2P 与双模式红队攻击） | 10 |
| [物理隔离沙箱、凭证/Git 防泄漏与硬件/计时级纵深反 Reward-Hacking 防线](./04-rule-based-quality-and-antihack/sandbox-isolation-and-hardware-antihack.md) | `jkb-sandbox-isolation-and-hardware-antihack` | `P0` | `0.96` | 审查三作业/OCI 物理隔离、Git/出网/密钥零入容器、锁频/清 L2/指针移位/CUPTI 计时反作弊与合规终审 | 12 |
| [评测防漂移版本契约、基建故障诚实归因（Hard-Error over Silent-Zero）与运行健康探针](./04-rule-based-quality-and-antihack/harness-anti-drift-and-honest-failure-taxonomy.md) | `jkb-harness-anti-drift-and-honest-failure-taxonomy` | `P1` | `0.89` | 审查 `(subject_id, scaffold_id)` 契约、基建错 exit 2 隔离、隐藏超时/模板孪生探针与空转/继承归因 | 10 |

### 维度 5：`calibration` (Meta) — 人类偏序校准、隔离冻结与去偏治理

| 卡片名称（点击钻取） | ID | Priority | Weight | Trigger（典型触发条件） | Evidence Count |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [Judge 冻结与角色隔离、反自偏好/位置偏置与密封验证防坍塌治理](./05-judge-calibration-and-meta-eval/judge-isolation-freezing-and-bias-controls.md) | `jkb-judge-isolation-freezing-and-bias-controls` | `P0` | `0.96` | 治理双库角色隔离与 Phase-2 冻结、防 Always-Yes Collapse、A↔B 双序一致、异族盲审与密封 `CONFIRM` 防过拟合 | 10 |
| [分歧驱动主动偏好采样、实现/效果双分离检验与回滚保诊断校准协议](./05-judge-calibration-and-meta-eval/disagreement-mining-and-check-confirm-evolution.md) | `jkb-disagreement-mining-and-check-confirm-evolution` | `P0` | `0.94` | Phase-1 校准期主动分歧采样、实现/效果双分离检验、`W/R/B` 回滚保诊断与人类共识/AC2/双级方差压测 | 9 |

---

## 三、按任务形态的最小 Token 加载组合（Quick Load Recipes）

为最大限度节省上下文，不同任务场景推荐 `Judge Agent` 按以下最小集合加载 L2 卡片：

| 待审 Benchmark 类型 | 必载核心卡片（3–5 张） | 关键红线速查 |
| :--- | :--- | :--- |
| **代码仓库 / 终端 / Harbor 沙箱** | `jkb-anti-leakage-and-prompt-neutrality` · `jkb-oracle-solvability-and-nugget-support-gate` · `jkb-whitebox-contract-and-mutation-audit` · `jkb-sandbox-isolation-and-hardware-antihack` | 禁 LLM 盲审增强测试（61.9% 缺陷）；禁只看高覆盖率（67.44% 空壳）；必清 `.git` + 零 LLM `--mutate` 达 `TIGHT` |
| **GPU Kernel / 分布式训练推理优化** | `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-sandbox-isolation-and-hardware-antihack` · `jkb-harness-anti-drift-and-honest-failure-taxonomy` · `jkb-equivalence-and-bidirectional-verifier-audit` | 正确性硬乘熔断 + 锁频/清 L2/256B 指针移位/锁 `id()`/CUPTI + OCI 三作业物理隔离 + $T_k < T_{\text{SOL}}$ 熔断警报 |
| **投行 / 办公 / 多文件 Cowork 交付物** | `jkb-real-workflow-and-counterfactual-necessity` · `jkb-atomic-checklist-and-weighted-rubric` · `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-hybrid-code-and-agent-judge-routing` | 严禁纯文本序列化抹平 Excel 活公式；保护区零免费分；可用性硬熔断 + 返工负权零截断 + 工时/价值加权 |
| **企业 RAG / 深度搜索 / 多模态感知** | `jkb-anti-leakage-and-prompt-neutrality` · `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-oracle-solvability-and-nugget-support-gate` · `jkb-hybrid-code-and-agent-judge-routing` | 闭卷面板防参数记忆 + `text_only`/`answer_absent` 反先验 + 全 Nugget 语料支撑 + Extraneous 防撒大网对冲 |
| **Phase-1 校准 / Meta-Eval 审计** | `jkb-disagreement-mining-and-check-confirm-evolution` · `jkb-judge-isolation-freezing-and-bias-controls` · `jkb-harness-anti-drift-and-honest-failure-taxonomy` | 跨源组分歧采样 + 实现先于效果 + 回滚保诊断 + A↔B 双序一致 + 密封 `CONFIRM` + 第 $N=3$ 轮冻结 |
