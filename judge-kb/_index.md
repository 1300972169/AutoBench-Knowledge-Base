# Judge KB Index（评判、核验与校准知识库）

> 聚焦**“如何判断一个 Benchmark、一道题或一个判分器本身是否真实有效、无泄漏可解、防 Reward Hacking，以及如何将 Judge 对齐人类偏好”**。
> 本库由两部分组成：**`core/`**（跨任务复用的 12 篇核心判准专题）与 **`experiences/`**（每次评判/构建 Benchmark 后按时间后缀追加的实战经验总结）。

---

## 一、实战经验总结（按时间倒序 · 可持续追加）

- 完整时间线与提交说明见 [`experiences/_index.md`](./experiences/_index.md)，新增总结请参照 [`experiences/TEMPLATE.md`](./experiences/TEMPLATE.md) 以 `<topic-or-benchmark>_YYYY-MM-DD.md` 命名提交。
- **最新总结**：[`kb-bootstrap-judge-summary_2026-12-03.md`](./experiences/kb-bootstrap-judge-summary_2026-12-03.md) — 冷启动建库总结：36 项前沿工作中的 Judge 与评测核验核心经验（`2026-12-03`）

---

## 二、核心判准专题（`core/` · 5 维度 × 12 篇）

### 维度 1：`question` — 题目真实性与反泄漏对齐

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [真实工作流溯源、构念蓝图与反事实挑战必要性审查](./core/01-question-alignment/real-workflow-and-counterfactual-necessity.md) | `jkb-real-workflow-and-counterfactual-necessity` | `P0` | `0.92` | 审查题目是否源于真实业务痛点/一手 Grounding，核验构念蓝图、经济加权与反事实挑战必要性 | 11 |
| [题干中性化、反线索/答案泄漏与防参数记忆捷径审计](./core/01-question-alignment/anti-leakage-and-prompt-neutrality.md) | `jkb-anti-leakage-and-prompt-neutrality` | `P0` | `0.95` | 审查题干思路/清单泄漏、4 类环境隐性线索、推理期题型元信息隐藏与闭卷/去模态先验捷径 | 11 |

### 维度 2：`rubric` — 评分细则、硬熔断与混合路由

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [可用性硬熔断、零免费分不变式 Guard、返工负向惩罚与防对冲指标设计](./core/02-rubric-design/hard-availability-fuse-and-rework-penalty.md) | `jkb-hard-availability-fuse-and-rework-penalty` | `P0` | `0.93` | 审查乘性可用性/正确性熔断、空提交零免费分 Guard、对称返工负权零截断与防撒大网对冲分母 | 10 |
| [原子 Checklist 拆解、偏差-方差权衡与分层价值加权 Rubric 规范](./core/02-rubric-design/atomic-checklist-and-weighted-rubric.md) | `jkb-atomic-checklist-and-weighted-rubric` | `P0` | `0.90` | 审查原子拆解 4 类失败模式、偏差-方差 MSE 边界、离散业务/经济加权及全集防幸存者偏差聚合 | 7 |
| [状态优先程序化核验、交付物 Agent-as-a-Judge 与混合判分路由决策树](./core/02-rubric-design/hybrid-code-and-agent-judge-routing.md) | `jkb-hybrid-code-and-agent-judge-routing` | `P1` | `0.86` | 审查纯代码 / 列级混合 / 沙箱 Agent-as-a-Judge / 最小化主动取证 VLM 路由选型，防序列化抹平活公式 | 9 |

### 维度 3：`solvability` — 可解性、证据闭环与等价防误杀

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [参考解准入门控、全 Nugget 语料支撑核验与闭环可计算性检查](./core/03-solvability-verification/oracle-solvability-and-nugget-support-gate.md) | `jkb-oracle-solvability-and-nugget-support-gate` | `P0` | `0.95` | 审查参考解隔离实跑准入、隐藏规则可推导性、公开接口可达、全 Nugget 语料支撑与公式可计算性 | 12 |
| [等价解防误杀、双向门控（正例放行×负例拦截）与二次缺陷复核审计](./core/03-solvability-verification/equivalence-and-bidirectional-verifier-audit.md) | `jkb-equivalence-and-bidirectional-verifier-audit` | `P1` | `0.88` | 审查判分器是否过度耦合参考解误杀等价实现、门禁/清理类任务双向测试完整性及反过度拦截复核 | 9 |

### 维度 4：`rule-based-quality` — 白盒变异、隔离反作弊与防漂移

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [白盒契约测试、Docker 金标准门控、零 LLM 变异测试与对抗性作弊探针](./core/04-rule-based-quality-and-antihack/whitebox-contract-and-mutation-audit.md) | `jkb-whitebox-contract-and-mutation-audit` | `P0` | `0.97` | 审查测试套件与代码判分器判别力（Docker 金标双测、零 LLM `--mutate`、双快照 F2P 与双模式红队攻击） | 10 |
| [物理隔离沙箱、凭证/Git 防泄漏与硬件/计时级纵深反 Reward-Hacking 防线](./core/04-rule-based-quality-and-antihack/sandbox-isolation-and-hardware-antihack.md) | `jkb-sandbox-isolation-and-hardware-antihack` | `P0` | `0.96` | 审查三作业/OCI 物理隔离、Git/出网/密钥零入容器、锁频/清 L2/指针移位/CUPTI 计时反作弊与合规终审 | 12 |
| [评测防漂移版本契约、基建故障诚实归因（Hard-Error over Silent-Zero）与运行健康探针](./core/04-rule-based-quality-and-antihack/harness-anti-drift-and-honest-failure-taxonomy.md) | `jkb-harness-anti-drift-and-honest-failure-taxonomy` | `P1` | `0.89` | 审查 `(subject_id, scaffold_id)` 契约、基建错 exit 2 隔离、隐藏超时/模板孪生探针与空转/继承归因 | 10 |

### 维度 5：`calibration` — 人类偏序校准、隔离冻结与去偏治理

| 专题文档 | ID | Priority | Weight | 典型触发条件 | 溯源数 |
| :--- | :--- | :---: | :---: | :--- | :---: |
| [Judge 冻结与角色隔离、反自偏好/位置偏置与密封验证防坍塌治理](./core/05-judge-calibration-and-meta-eval/judge-isolation-freezing-and-bias-controls.md) | `jkb-judge-isolation-freezing-and-bias-controls` | `P0` | `0.96` | 治理 Judge 与 Builder 隔离防 Always-Yes Collapse、A↔B 双序一致、异族盲审与密封验证防过拟合 | 10 |
| [分歧驱动主动偏好采样、实现/效果双分离检验与回滚保诊断校准协议](./core/05-judge-calibration-and-meta-eval/disagreement-mining-and-check-confirm-evolution.md) | `jkb-disagreement-mining-and-check-confirm-evolution` | `P0` | `0.94` | 开放域 Judge 校准期主动分歧采样、实现/效果双分离检验、`W/R/B` 回滚保诊断与人类共识/AC2/方差压测 | 9 |

---

## 三、按任务形态快速组合参考

| 待审 Benchmark 类型 | 建议优先加载的核心专题 | 关键红线速查 |
| :--- | :--- | :--- |
| **代码仓库 / 终端 / Harbor 沙箱** | `jkb-anti-leakage-and-prompt-neutrality` · `jkb-oracle-solvability-and-nugget-support-gate` · `jkb-whitebox-contract-and-mutation-audit` · `jkb-sandbox-isolation-and-hardware-antihack` | 禁 LLM 盲审增强测试（61.9% 缺陷）；禁只看高覆盖率（67.44% 空壳）；必清 `.git` + 零 LLM `--mutate` 达 `TIGHT` |
| **GPU Kernel / 分布式训练推理优化** | `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-sandbox-isolation-and-hardware-antihack` · `jkb-harness-anti-drift-and-honest-failure-taxonomy` · `jkb-equivalence-and-bidirectional-verifier-audit` | 正确性硬乘熔断 + 锁频/清 L2/256B 指针移位/锁 `id()`/CUPTI + OCI 三作业物理隔离 + $T_k < T_{\text{SOL}}$ 熔断警报 |
| **投行 / 办公 / 多文件交付物** | `jkb-real-workflow-and-counterfactual-necessity` · `jkb-atomic-checklist-and-weighted-rubric` · `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-hybrid-code-and-agent-judge-routing` | 严禁纯文本序列化抹平 Excel 活公式；保护区零免费分；可用性硬熔断 + 返工负权零截断 + 工时/价值加权 |
| **企业 RAG / 深度搜索 / 多模态感知** | `jkb-anti-leakage-and-prompt-neutrality` · `jkb-hard-availability-fuse-and-rework-penalty` · `jkb-oracle-solvability-and-nugget-support-gate` · `jkb-hybrid-code-and-agent-judge-routing` | 闭卷面板防参数记忆 + `text_only`/`answer_absent` 反先验 + 全 Nugget 语料支撑 + Extraneous 防撒大网对冲 |
| **开放域 Judge 校准与 Meta-Eval** | `jkb-disagreement-mining-and-check-confirm-evolution` · `jkb-judge-isolation-freezing-and-bias-controls` · `jkb-harness-anti-drift-and-honest-failure-taxonomy` | 跨源组分歧采样 + 实现先于效果 + 回滚保诊断 + A↔B 双序一致 + 密封验证防过拟合 |
