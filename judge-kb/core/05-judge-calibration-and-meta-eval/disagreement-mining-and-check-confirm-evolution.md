---
object_type: JudgePattern
id: jkb-disagreement-mining-and-check-confirm-evolution
title: "分歧驱动主动偏好采样、实现/效果双分离检验与回滚保诊断校准协议"
dimension: calibration
priority: P0
weight: 0.94
confidence: high
status: active
applicable_domains:
  - general
  - office
  - finance
  - cowork
  - multimodal
  - retrieval
  - auto-research
trigger_conditions:
  - "AutoBench Phase-1（1 < t <= N）Judge KB 校准期：选择最具信息量的 Benchmark/样本对提交人工偏序标注"
  - "复盘更新模块 修订 JudgePattern 规则或权重后，验证修改是否真正生效（Implementation Check）并提升人类偏序一致率（Effectiveness Check）"
  - "评估任意自动化判分器/LLM-as-a-Judge 与人类专家共识的一致率、稳定性方差与心理测量区分度"
sources:
  - src-evalopt
  - src-bankertoolbench
  - src-widesearch
  - src-omegause-officeval
  - src-evocowork
  - src-vidore-v3
  - src-autoautoresearch
  - src-swe-gym
  - src-metabench
related_builder_patterns:
  - bkb-structured-executor-and-contrastive-refinement
  - bkb-irt-sparse-selection-and-heldout-anti-overfit
last_updated: "2026-12-03"
---

# 分歧驱动主动偏好采样、实现/效果双分离检验与回滚保诊断校准协议

> **核心定位（Meta · Calibration）**：本判准是 AutoBench Phase-1（前 $N=3$ 轮）**`Judge KB` 校准与 复盘更新 Agent 演化的核心元协议**。面对极度昂贵的人类偏序标注，盲目随机抽样既充斥大量平局废标签，又易把“规则没被正确执行”错当成“方向本身无效”过早放弃。本判准整合 [EvalOpt](../../../notes/evalopt.md) 与 8 项顶级 Meta-Eval 实证，确立**“同维度跨源组分歧采样 + 实现/效果双分离检验 + `W/R/B` 回滚保诊断 + 多维一致性标尺”**的完整校准闭环。

---

## 核心判准与问题定义

把稀疏人类偏好转化为高一致率、可复现的 `Judge KB`，必须跨越五道科学门槛：

1. **同维度跨源组分歧挖掘 + 随机锚点（把有限人工预算效率放大 +37.3%）**：
   - [EvalOpt](../../../notes/evalopt.md) 指出，随机挑对让人类盲评往往产生海量平局（SV1 幻灯片实测平局率高达 **36%**）。改进方案有三要素：① **同源去重（Source Grouping）**：共享同一基座模型或底层指标的裁判信号归入同一源组，每组在同一维度 $q$ 上至多投 1 票（组内自相矛盾即弃权），防相关代理合谋刷票；② **同维度冲突排序**：仅对不同源组在**同一质量维度 $q$** 上给出相反偏好的样本对累加冲突分 $P(r) = \sum_q I_{\mathrm{within}, q}(r)$（严禁跨维度比冲突）；③ **随机锚点（Random Anchor）**：按输入 ID 哈希在排序前留出固定比例随机对（同输入候选对同进同出防跨集泄漏），专捕“所有现有裁判一致犯错”的共性盲区。
   - **实证产率**：同等 900 次人工评分预算下，有效决断标签数从 236 增至 **324（+37.3%**，决断率 **59% → 81%**），平局率从 **36% 暴降至 13%**，最终测试一致率再升 **+1.8 pp**（70.3% → 72.1%）。
2. **深度优先诊断演化：严格分离“实现检查”与“效果检查”（[EvalOpt](../../../notes/evalopt.md)）**：
   - 一次规则改写未带来一致率提升，常见根因并非“判准想法错”，而是 **`Judge Agent` 在执行 Trace 中根本没观测到该特征，或计分逻辑未消费该观测，或量表档位塌缩饱和**。
   - **Implementation Check（实现检查）**：先查执行 Trace 与引用样例（配合**盲审第二阅读者 Blind Second Reader**同时看两份产出而不看胜负，若盲审能区分而单点裁判打成同档，立即诊断为 **Scale Saturation 量表饱和**）。实现未通过 → **留在同一方向修补实现，暂不以分数否决想法**！
   - **Effectiveness Check（效果检查）**：仅在实现通过后，在任务互斥的 `FIT / CHECK / CONFIRM` 切分上检验人类偏序一致率增益（单侧符号检验 + 按原分差层化的 Cochran–Mantel–Haenszel 检验）且声明的**对照保护集（Contrast Cases）零回归**。正确实现仍无收益 → 果断终止该方向并从最优基线 `B` 重启新方向。
   - **消融铁证**：在跨 19 领域达到 **69.6%**（超 Seed **+8.0 pp**、超 GEPA **+5.5 pp**）的背后，消融量化了每个组件的不可替代性——一错即切方向掉 **-5.0 pp**、历史自由切方向掉 **-4.7 pp**、**不保留失败历史掉 -4.5 pp**、去掉案例级 Trace 掉 **-4.1 pp**、禁用暂存态掉 **-4.0 pp**、固定耐心替代诊断延续掉 **-3.9 pp**！
3. **`W / R / B` 三态版本机与“回滚保诊断”（证据寿命独立于候选寿命）**：
   - 维护三态指针：**`W`（Working）**、**`R`（方向内 Reference）**、**`B`（仅由密封 `CONFIRM` 选出的全局 Best）**；
   - **铁律**：当候选修改因退化或机制失败被 `Roll back`（`W ← R`）丢弃时，**其执行 Trace、对比变化、CMH 检验与结构化 Lessons（含支撑案例、适用语境、例外与保护案例）必须永久写进卡片的「演化与校准笔记」**；若后续迭代原样重提已被证伪的规则，控制器直接拒绝（[EvalOpt](../../../notes/evalopt.md)）；
   - [AutoAutoResearch](../../../notes/autoautoresearch.md) 的认识论图谱 `Trackinizer` 以 Trigram 战役印证了同一原则：**绝不可把单次具体实现失败（窄投影 Trigram）泛化为否定高层方向（全宽 Trigram 90 分钟内翻盘成为 6 战役新基线）**。
4. **双轴对齐与逐题出厂校准协议（白盒 ≠ 人类对齐）**：
   - [EvoCowork](../../../notes/evocowork.md) 用 240 样本分层盲审（含 0 分带四区间，3 专家仲裁 $\alpha \in [0.969, 0.994]$）给出震撼实证：**代码白盒三联测得分与人类共识 MAE 排序完全逆序**（PPT 白盒 1.00 但 MAE **9.576**；Excel 白盒 0.43 但 MAE **3.779**），证明人工对齐校准绝不可被纯程序自检替代。
   - **三套互补工业级校准标尺**：
     1. **专家共识黄金标尺（[BankerToolBench](../../../notes/bankertoolbench.md)）**：2 名专家独立盲评 + 第 3 名仲裁共识（1,356 条标准），要求 Judge 对共识一致率不低于人类专家间一致率（Gandalf **88.22% / $\kappa=0.756$** > 人类间 **84.6% / $\kappa=0.692$**），且跨 3 次重跑 $\sigma \le 0.5\text{ pp}$；
     2. **逐题出厂 ≥95% 闭环门禁（[WideSearch](../../../notes/widesearch.md) + [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)）**：不等全库造完再算相关性，每题定稿前跑真实 Agent 并行人工与自动判分，凡单题一致率 **< 95%** 即按四类根因（代码 Bug / 细则歧义 / 人工尺度漂移 / 合法等价解法未覆盖）打回重修，最终跨 4 裁判一致率达 **97.8%–98.3%**；
     3. **双级方差压测 + 偏斜池 Gwet's AC2（[ViDoRe V3](../../../notes/vidore-v3.md)）**：固定输出重跑 5 次算 Judge 内在方差（$\sigma = 0.22\%, \alpha = 0.91$）+ 全链路重跑 5 次算端到端信噪比（$\sigma = 0.94\%, \alpha = 0.80$）；**当审核样本经高召回预筛形成严重类别偏斜时，必须联合报告 `Gwet's AC2`（0.760）**，防止传统 Krippendorff's $\alpha$（0.469）因患病率悖论坍缩。
5. **学习型裁判训练与心理测量学校准原则**：
   - 若微调专用 ORM / Judge 模型，[SWE-Gym](../../../notes/swe-gym.md) 实证**严禁仅用强教师 off-policy 轨迹训练**（22% 即饱和），必须 1:1 正负平衡混合 **on-policy + off-policy** 轨迹并优先使用 LoRA 正则化（29.8%@8 > 全参 27.2%@8），以 `Pass@K − Best@K`（42.8% − 32.0% = 10.8%）直接量化裁判瓶颈；
   - 对全题库区分度体检，[metabench](../../../notes/metabench.md) 证明应采用 **1D-IRT 区分度 $a_i$ / 难度 $\delta_i$ 与 Fisher 信息**而非 PCA/FA（PCA 协方差 $O(d^2)$ 崩溃、偏向中等难度丢掉前沿难题、线性假设在 0/1 下失效）。

---

## 可执行检查清单（Judge Agent Checklist）

在 Phase-1 校准期（$1 < t \le N$）及任意 Benchmark Meta-Eval 审核中，评判与校准流程中的 Agent 按以下 7 项执行：

- [ ] **C1. 主动分歧采样与随机锚点配比检查（Disagreement Sampling Protocol）**
  - 采集人工偏序前，先对多路裁判信号按基座模型族做**同源分组**（每组每维至多 1 票），按**同维度内反向分歧数** $P(r)$ 排序挑选待标对；
  - 排序前按原始任务 ID 哈希强制预留 **随机锚点子集**（同任务样本同进同出，严防 Train/CHECK/CONFIRM 跨集泄漏），并监控人工盲评平局率是否压降至合理区间（参考 [EvalOpt](../../../notes/evalopt.md) 36% → 13%）。
- [ ] **C2. 实现检查先于效果检查（Implementation-Before-Effectiveness Gate）**
  - 修改任一 `JudgePattern` 规则或权重后，先在触发该改动的典型错例上审查 `Judge Agent` 的**中间执行 Trace**：① 所需特征是否被真实观测？② 评分聚合是否真实消费该观测？③ 若用 Blind Second Reader 检查出现“双看可分、单点同档”，是否先做量表细分解决 **Scale Saturation**？
  - 仅在实现检查通过后，才在任务互斥的 `CHECK` 集上统计人类偏序一致率增量（含显著性检验与对比保护集零回归）。
- [ ] **C3. `W / R / B` 状态机与回滚保诊断强制落盘（Rollback-With-Diagnostics）**
  - 严禁“直接覆盖原规则且不留失败记录”；凡在 `CHECK` 或密封 `CONFIRM` 集未晋升而回滚的修订，必须将**失败假设、实现 vs 效果归因、回归案例 ID、已证伪规则黑名单与待保护正例**写入对应 `JudgePattern` 卡片的「演化与校准笔记」及 `experiences/`（按时间后缀记录）；
  - 明确区分“否定一次有 Bug 的实现”与“否定高层评估方向”（[AutoAutoResearch](../../../notes/autoautoresearch.md)）。
- [ ] **C4. 人类共识黄金标尺与分层抽样审计（Stratified Human-Consensus Meta-Eval）**
  - 抽样校准人工一致率时，按**领域/模态 × 难度 × 自动得分四区间（必须包含 0 分带）**分层抽取，采用“2 名专家独立盲评 + 第 3 名仲裁”形成共识；
  - 校验 Judge 对人类共识的准确率 / $\kappa$ 是否达到或超越人类专家间一致率，并分维度输出 Precision / Recall / FPR（拦截局部高误报短板，参考 [BankerToolBench](../../../notes/bankertoolbench.md)）。
- [ ] **C5. 逐题分歧四分类回炉检查（Per-Task Discrepancy Triage）**
  - 对自动分与人工分一致率低（如 <95% 或高 MAE）的样本，强制按四类根因路由修复：① 判分代码 Bug；② 细则/题干歧义；③ 人类尺度漂移；④ 合法等价解法未覆盖（[WideSearch](../../../notes/widesearch.md)、[OmegaUse-OfficeVal](../../../notes/omegause-officeval.md)）。
- [ ] **C6. 双级方差压测与偏斜分布稳健一致率指标（Variance & Skew-Robust Agreement）**
  - 对非确定性 LLM/VLM/Agent 裁判，执行固定输出 5 次重跑测 Judge 内在 $\sigma$ 与 $\alpha$，并在高难子集做全链路重跑测端到端信噪比；
  - 若送审样本经过模型高召回预筛导致正负例严重倾斜，必须同时报告 **`Gwet's AC2`**，禁止仅凭坍缩的 Krippendorff's $\alpha$ 误判标注失效（[ViDoRe V3](../../../notes/vidore-v3.md)）。
- [ ] **C7. 下游外部无参考客观指标交叉验证（Downstream Anti-Overfit Sanity Check）**
  - 遵循 [EvalOpt](../../../notes/evalopt.md) C2/C3 警示：离线偏序一致率上升不自动等价于下游无 Reward Hacking——条件允许时用校准后的 Judge 指导一次小规模 Critique 修正或对比未入环外部客观指标（如功能通过率、AlignScore、VQAScore）确认真实效用提升。

---

## 反模式与常见 Reward Hack / 失效案例

| 反模式 / 校准失误 | 具体机制与真实实证 | 导致的校准失效 |
| :--- | :--- | :--- |
| **一未提分就换方向（广度瞎试）** | [EvalOpt](../../../notes/evalopt.md) 消融实证：“首次未确认即立刻切换方向”掉 **-5.0 pp**；仅保留历史但每步可切方向掉 **-4.7 pp**；固定盲目重试（不看诊断）掉 **-3.9 pp**。 | 真正有价值的规则因初次 Prompt 未写透或量表饱和而被永久抛弃。 |
| **回滚时连同失败诊断一起抹除** | [EvalOpt](../../../notes/evalopt.md) 消融实证：“不保留失败历史”掉 **-4.5 pp**，“去掉案例级 Trace 仅留总分”掉 **-4.1 pp**；[AutoAutoResearch](../../../notes/autoautoresearch.md) 揭示抛弃负结果会令多智能体反复重踩已证伪死胡同。 | 复盘更新 Agent 在 3 轮校准内不断绕圈重提已被证伪的同质改法。 |
| **把白盒通过当成人类对齐** | [EvoCowork](../../../notes/evocowork.md) 实证白盒 `Ref/Empty/Corrupt` 检查最优的 PPT（1.00）恰是人类共识误差最大的一域（MAE **9.576**），与 Excel（白盒 0.43 / MAE **3.779**）完全逆序。 | 判分代码“零语法错、空提交得 0”，却给人类眼里的劣质产物打高分。 |
| **偏斜预筛样本池盲信 Krippendorff's $\alpha$** | [ViDoRe V3](../../../notes/vidore-v3.md) 经 98% Recall VLM 预筛后正例高度偏斜，传统 $\alpha$ 因期望随机一致率虚高悖论性跌至 **0.469**，而抗偏斜 **Gwet's AC2 达 0.760**。 | 误把高质量专家标注判定为“一致率崩塌”，错误推翻校准流程。 |
| **用纯强教师 Off-Policy 轨迹训裁判** | [SWE-Gym](../../../notes/swe-gym.md) 消融显示，仅用 Claude/GPT 强教师轨迹训练的 32B ORM 在 SWE-Bench Verified 约 **22%** 即早熟饱和；混入 on-policy 轨迹 + LoRA 跃升至 **29.8%@8**（32.0%@16）。 | 裁判看不懂被测策略自身的真实错法分布，在线排序失灵。 |
| **用 PCA/FA 代替 IRT 做区分度校准** | [metabench](../../../notes/metabench.md) Appendix D.3 证明 PCA 方差最大化天然偏向 50% 通过率的中等题，会丢弃区分顶尖前沿模型的高难锚点题。 | 校准出的评价集在头部模型区间失去分辨力。 |

---

## 实证支撑与来源对比

| 来源 | 核心校准与 Meta-Eval 机制 | 关键量化实证 | 核心迁移价值 |
| :--- | :--- | :--- | :--- |
| [EvalOpt](../../../notes/evalopt.md) | 跨源组分歧挖掘 + 随机锚点 + 实现/效果双分离 + `W/R/B` 回滚保诊断 + 密封 Val | 标注产率 **+37.3%**（平局 36%→13%）；19 域 **69.6%**（超 Seed **+8.0 pp**、GEPA **+5.5 pp**）；留失败史 **+4.5 pp**；C2 胜率 **60.8%** / C3 **59.1%** | AutoBench Phase-1 校准引擎本体蓝图 |
| [BankerToolBench](../../../notes/bankertoolbench.md) | 2 专家盲评 + 第 3 仲裁共识 + 维级 FPR + 重复方差 + 成本前沿 | 1,356 标准准确率 **88.22%**（$\kappa=0.756$ > 人类间 84.6% / $\kappa=0.692$），重跑 $\sigma=0.4\text{ pp}$，**$0.50/题** | 复杂交付物 Judge 认证黄金标尺 |
| [WideSearch](../../../notes/widesearch.md) | Stage 5 逐题 ≥95% 对齐出厂门禁 + 4 模型跨裁判一致率检验 | 200 题人工单元格精标，4 裁判一致率 **97.8%–98.3%** | 把评判歧义消灭在入库之前 |
| [OmegaUse-OfficeVal](../../../notes/omegause-officeval.md) | 四步迭代编译 + 四分类人机分歧消解 SOP | 2,228 条细则分流至代码 Bug / 歧义 / 人工漂移 / 等价解法 | 主观 Rubric 编译纯代码的校准 SOP |
| [EvoCowork](../../../notes/evocowork.md) | 240 样本四区间分层盲审（含 0 分带）× 白盒三联测双轴对照 | 人工 $\alpha \in [0.969, 0.994]$；揭露白盒 vs 人类 MAE **完全逆序** | 证明实现稳健性与人类对齐正交 |
| [ViDoRe V3](../../../notes/vidore-v3.md) | 双级 5 次方差压测 + 偏斜池 `Gwet's AC2` | Judge 内在 $\sigma=0.22\%, \alpha=0.91$；全链路 $\sigma=0.94\%, \alpha=0.80$；AC2 **0.760** vs $\alpha$ 0.469 | 稳定性信噪比与偏斜一致率纠偏 |
| [AutoAutoResearch](../../../notes/autoautoresearch.md) | `Trackinizer` 认识论图谱（正/反证据边，区分实现失败与方向失败） | Trigram 保留负结果后 90 分钟翻盘成为 6 战役新基线 | 结构化演化记忆设计范式 |
| [SWE-Gym](../../../notes/swe-gym.md) | On-policy + Off-policy 1:1 平衡混合 + LoRA ORM + `Pass@K − Best@K` | 混合+LoRA **29.8%@8**（32.0%@16）击败纯 off-policy（22% 饱和）与全参（27.2%） | 学习型验证器分布校准规律 |
| [metabench](../../../notes/metabench.md) | 1D-IRT 区分度 $a_i$ / 难度 $\delta_i$ + 分位 Fisher 信息 + 点双列 $r_{\text{pb}}$ | <3% 题量（858/28,632）以 **0.582% RMSE**（Spearman **0.998**）还原总榜 | 心理测量学区分度量化体检 |

---

## 演化与校准笔记（供后续实战修订）

- **初始先验权重依据**：`weight: 0.94`（`P0`）。本条直接决定了 AutoBench Phase-1（前 $N=3$ 轮）校准能否在极少人工标注预算下快速收敛至高一致率并安全冻结。
- **Phase-1（$1 < t \le N$）具体校准操作规程**：
  1. **每轮采样**：优先由多家族 Judge 信号（或同 Judge 在新旧 KB 规则下）产出各维度 $s^{(1)}\text{--}s^{(4)}$ 排序，用 `C1` 同维度跨源组分歧排序 + 20% 随机锚点选出本轮人类偏序标注集；
  2. **三切分严守**：将人类偏序样本按原始 Benchmark/任务 ID 互斥划分为 `FIT`（写诊断改规则）、`CHECK`（局部验证是否 `Confirm`）、`CONFIRM`（严格密封，仅用于选出全局 `B` 及决定第 $N=3$ 轮是否达标冻结）；
  3. **深度优先单方向迭代**：每轮 复盘更新 Agent 只针对 1 个核心分歧方向修改 1–2 张 `JudgePattern` 卡片，先跑 `Implementation Check` 确认 Trace 生效，再跑 `CHECK` 集验证增益与对照集无回归；
  4. **回滚不丢记忆**：若回滚 `W ← R`，必须立即在目标卡片的本节追加 `[YYYY-MM-DD | round-t | ROLLBACK]` 结构化诊断（包含 `hypothesis`、`check_type: impl_fail | eff_fail`、`regressed_pairs`、`banned_edit_signature`），防止后续轮次重复试错。
- **收敛与冻结判定**：当 `CONFIRM` 集（密封）各维度人类偏序一致率连续稳定达标（或达到 $N=3$ 轮校准上限）时，由人工/控制器显式将全部 `JudgePattern` 的 `status` 置为 `frozen`，并将最终校准指标写入 `experiences/`（按时间后缀记录）。
- **待追踪演化日志**：
  - `[2026-12-03 | init]`：基于 `EvalOpt` 及 8 篇 Meta-Eval 文献编译 Phase-1 核心校准元协议。
