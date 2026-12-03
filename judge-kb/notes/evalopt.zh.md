---
title: 'EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)'
short_name: EvalOpt (Microsoft AgentOpt)
year: 2026
authors: Microsoft, Fudan, USC, XJTU, SJTU, Yale (Muzhao Tian, Anzhe Cheng, Zezi Zeng, Yifan Yang, Yan Li, Xin Gao, Zisu Huang, Jingwen Xu, Mingxi Cheng, Bei Liu, Kai Qiu, Qi Dai, Dong Chen, Yue Dong, Xiaoqing Zheng, Chong Luo)
tags:
- Judge 校准与对齐
- Rubric 设计
- 开放域与交付物评审
category: 19-auto-benchmark
one_liner: 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
links:
  paper: https://arxiv.org/abs/2612.02431
  code: https://github.com/microsoft/EvalOpt
  blog: https://microsoft.github.io/EvalOpt/
---

# EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)

[English](./evalopt.md) | **中文**

> **论文总览**：EvalOpt（`arXiv:2612.02431`，Microsoft AgentOpt 系列中与 [EnvOpt](./envopt.zh.md) 并列的姊妹篇）直面开放域评测的核心瓶颈：**人类能快速比较两份产出孰优孰劣，却很难直接写出可执行评分程序；在标注预算有限时，随机抽对会浪费大量算力于平局，而广度试错改 Prompt 又常把“尚未正确落实的修补”误判为“思路无效”而提前放弃**。EvalOpt 在**冻结基座模型权重**前提下，将稀疏人类成对偏好转化为可单点部署的三层结构化评估程序（`Task Sheet → Observations → Preference Program`），依托两大支柱实现高效校准：① **同维度跨源组分歧偏好挖掘**（加随机锚点捕获共性盲区，在 PPT 实测中将有效决断标签产率提升 **+37.3%**，平局率由 **36% 降至 13%**）；② **深度优先诊断式演化**（严格分离「实现检查」与「效果检查」、维护 `W / R / B` 三态、**回滚丢代码但永久保留执行诊断与结构化 Lessons**、并对演化 Agent 密封验证集）。横跨 4 大任务族 19 个领域，EvalOpt 将 held-out 人类偏好一致率由 Seed 的 61.5% 提至 **69.6%（+8.0 pp）**，领先最强基线 GEPA **+5.5 pp**，且在下游 Critique 修正（60.8% 人类胜率）与 Qwen3.5-9B 奖励训练（59.1% 胜率）中得到独立外部验证。

## 1. 论文 / 工作总览

- **核心问题**：在幻灯片、网页设计、图像/3D 生成、长文文本生成与自动化科研等开放域任务中，既缺乏确定性单测，又难以低成本获取大规模人类标注；现有 Prompt/程序优化方法普遍存在两处结构性短板——随机采样人类偏好对时平局居高不下，且一旦某次规则改动未立刻涨分就直接切换方向，导致复杂但正确的诊断修补半途夭折。
- **总体框架**：EvalOpt 将评估器形式化为可编辑、可单点部署（Pointwise at Deployment）的白盒评分程序 $E_\theta$：输入单个任务 $x$ 与单个候选产出 $y$（纯文本、图像或图文混合），不参考对手产出与人工标签，经「任务规格表 → 离散结构化观测 → 条件偏好计分程序」输出中间 Trace 与标量分 $\bar{s}_\theta(x,y)$（多次独立执行取中位数）；外层通过跨源分歧采样获取高信息量人工偏序，再由深度优先诊断式演化闭环持续迭代。

### 关键实验结果与局限

- **19 域主实验（Table 1，4 大任务族，GPT-5.6 Sol，5 次独立搜索）**：覆盖 **Structured Visuals（SV1–5）**（单页幻灯片/整套 Deck、网页 Design2Code/WebDev Arena）、**Images & 3D（IG1–6）**（图像描述/生成/编辑/3D）、**Text Generation（TG1–5）**（摘要/长文 QA/WMT MQM 翻译/指令遵循/对话）与 **Automated Research（AR1–3）**（研究构想/消融方案/审稿判断）。主指标为**决断对准确率（Decisive-Pair Accuracy，预测平局计错）**，Val/Test 取 3 次独立执行中位数：

| 优化方法（同 Seed、同人工反馈与搜索预算） | SV (5) | IG (6) | TG (5) | AR (3) | **19 域总体均值 (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Seed Evaluator（初始领域基线） | 61.7 | 58.6 | 67.6 | 57.0 | 61.5 |
| Learned Signal Fusion（仅重加权固定信号） | 63.7 | 60.2 | 69.0 | 57.5 | 63.0 (+1.5) |
| Meta-Harness | 64.2 | 60.9 | 69.9 | 57.8 | 63.7 (+2.2) |
| SkillOpt | 64.8 | 60.7 | 70.3 | 58.3 | 63.9 (+2.4) |
| GEPA（最强程序优化基线） | 64.7 | 61.6 | 69.4 | 59.3 | 64.1 (+2.6) |
| **EvalOpt** | **70.6** | **67.2** | **74.6** | **64.2** | **69.6 (+8.0 vs Seed, +5.5 vs GEPA)** |

- **全领域普适增益**：在全部 19 个领域均实现正向提升，单域涨幅 **+3.6 至 +11.3 pp**（其中 SV4 PresentBench +11.3 pp、AR3 AAAR 审稿 +11.2 pp、IG3 图像编辑 +10.9 pp、IG2 HPDv2 +10.5 pp、SV3 WebDev +10.2 pp）。
- **搜索策略与核心组件消融（4 域均值：SV3 网页、IG1 图像描述、TG1 摘要、AR1 研究构想，预算 100 单位）**：

| 策略 / 单组件消融 | 4 域测试准确率 (%) | 相对完整版变化 | 每方向平均修改轮数 |
| :--- | :---: | :---: | :---: |
| **Full EvalOpt（诊断式延续）** | **72.1%** | — | **3.8** |
| Fixed Patience（固定耐心轮数） | 68.2% | **-3.9 pp** | 3.6 |
| History-based Search（留历史但每步可切方向） | 67.4% | **-4.7 pp** | 1.6 |
| 消融：首次未确认即立刻切换方向 | 67.1% | **-5.0 pp** | — |
| 消融：不保留失败历史（No Retained History） | 67.6% | **-4.5 pp** | — |
| 消融：去案例级 Trace 反馈（仅留总分） | 68.0% | **-4.1 pp** | — |
| 消融：禁用暂存态（No Staging） | 68.1% | **-4.0 pp** | — |

- **消融核心结论**：EvalOpt 与 Fixed Patience 的单方向平均修改轮数几乎一致（3.8 vs 3.6），准确率却高出 **+3.9 pp**，证明核心收益源自**基于执行诊断的精准延续**，而非机械延长试错步数。
- **偏好挖掘标注效率实证（SV1 幻灯片人工标注 + 4 域回放）**：
  - **SV1 真实标注实验**（同预算：100 对幻灯片、400 个问题 [100 综合 + 300 分维度]、900 次单人评分，双人盲评 + 第三人仲裁）：有效决断标签数 **324 vs 236（+37.3%**，决断率 **81% vs 59%**），平局数由 **144 暴降至 52（平局率 36% → 13%）**，每百次评分产出有效标签 **36.0 vs 26.2**（综合偏好 78 vs 54，分维度偏好 246 vs 182）；
  - **4 域已有标签回放（100 组预算）**：跨源分歧挖掘较随机采样将测试准确率由 **70.3%** 提升至 **72.1%（+1.8 pp）**（总成本 106 vs 102 单位）。
- **下游任务独立验证（C2 Critique 修正 & C3 奖励训练，4 域均值）**：
  - **盲测人类偏好胜率（平局记 0.5 胜）**：C2 Critique 修正（GPT-5.6 Sol 生成器）中，EvalOpt 指导版相对 Seed 指导版胜率 **60.8%**、相对无 Critic 自修正胜率 **58.9%**；C3 冻结裁判训练 Qwen3.5-9B 中，EvalOpt 奖励训练版相对 Seed 奖励训练版胜率 **59.1%**；
  - **未入环外部客观指标同步改善（Tables A14–A15）**：网页功能需求通过率 C2 `79.1% → 84.5% (+5.4 pp)` / C3 `68.4% → 74.3% (+5.9 pp)`；图像描述 VQAScore C2 `76.4 → 79.5 (+3.1)` / C3 `70.5 → 75.5 (+5.0)`；摘要忠实度 AlignScore C2 `82.5 → 85.1 (+2.6)` / C3 `75.5 → 79.1 (+3.6)`。
- **局限与边界**：
  1. **强依赖可诊断中间 Trace**：去掉案例级 Trace 直接跌 4.1 pp，黑盒单次打分裁判无法直接复用实现检查机制；
  2. **演化 Agent 归因仍属 LLM 推理**：失败诊断与“继续/终止方向”裁决并非确定性定理，可能误判根因，需配独立复核与步数/连续拒绝熔断上限；
  3. **尚未验证跨领域迁移**：19 个领域均为逐域独立演化专用评估器，论文未评估跨域复用效果；
  4. **验证集残余自适应过拟合与下游 Hacking 风险**：即使密封 Val 案例，多轮晋升选择仍有过拟合风险（开源版以递严 spending threshold 缓解），且离线偏好一致率提升不等价于下游天然免疫 Reward Hacking，仍须外部客观指标交叉验收。

## 2. 评测与验证机制

- **三层解耦的单点结构化评估规格（开源参考实现 JSON 规范）**：
  1. **Task Sheet（任务规格表）**：仅由任务 $x$ 生成一次并在同任务候选间共享，抽取任务类别、目标风格、必需元素等上下文先验；
  2. **Observations（结构化观测）**：用显式离散等级（如 `missing_major_elements: 0 / 1 / 2 / 3+`）逐项记录单个产出的可观测事实，支持全分辨率与一瞥级观测；
  3. **Preference Program（条件偏好计分程序）**：将各离散观测映射为效用分，支持全局规则与**任务条件规则**（如 `saturation when category in [landscape_nature]: 0 -1 ... 4 +1`），部署期完全单点评分并重复取中位数。
- **支柱一：同维度跨源组分歧偏好挖掘（Disagreement-Based Preference Mining）**：
  - **同源去重（Source Grouping）**：共享同一基座模型或底层指标的评估信号归入同一源组；在单个质量维度 $q$ 上每个源组**至多投 1 票**、组内自相矛盾则弃权，杜绝相关代理合谋刷票；
  - **同维度冲突排序**：仅比较**不同源组在同一质量维度 $q$ 上**的相反偏好（严禁跨维度比较冲突，平局与缺失不计冲突）：

    $$P(r) = \sum_q I_{\mathrm{within}, q}(r)$$

  - **随机锚点（Random Anchor）与互斥切分**：排序前按原始输入 ID 哈希抽留一批随机锚点对（保证同输入下的候选对整体归入同一集合，严防 Train/Val/Test 跨集泄漏），专门捕捉「所有现有信号一致犯错」的共性盲区；
  - **严格边界**：自动评估信号只决定**挑选哪些对给人类标**，绝不替代人类决定胜负；目标偏序来自盲测人工标注或经严格审计复用的同协议历史标签。
- **支柱二：深度优先诊断式演化（Depth-First Evaluator Evolution）**：
  - **双分离检验（Implementation Check vs Effectiveness Check）**：每个优化方向（目标误差模式 + 拟议方案）启动前即锁定两道独立门禁——
    - *实现检查（Implementation Check）*：审计**执行 Trace** 而非只读代码改动，核实裁判是否在目标错例上准确记下了区分特征、计分程序是否按设计消费了该观测；开源版进一步引入**盲审第二阅读者（Blind Second Reader）**同时对比两份产出而不知人工胜负——若盲审能区分高下但单点裁判打成同档，系统立即诊断为**量表饱和（Scale Saturation）**并指示细分档位，而非错误抛弃方向；
    - *效果检查（Effectiveness Check）*：仅在实现检查通过后，在训练/CHECK 对比集检验人类偏序一致率是否提升，并强制校验预设**对照保护集（Contrast Cases）**无回归（开源版在任务互斥的 `FIT / CHECK / CONFIRM` 切分上结合单侧符号检验与按既有分差层化的 Cochran-Mantel-Haenszel 检验，确认新观测带来超出当前分差的增量预测力）。

| Implementation Check | Effectiveness Check | 方向控制动作 |
| :---: | :---: | :--- |
| **未通过** | —（暂不以分数否决想法） | **留在同一方向修补实现**（补观测字段、修规则消费或细分饱和量表） |
| **通过** | **通过** | 方向有效，按 `Confirm / Stage` 状态机继续推进 |
| **通过** | **未通过** | 正确实现仍无收益 → **果断终止该方向**，记录失败证据并从 `B` 重启新方向 |

- **三态版本机（`W / R / B`）与“回滚保诊断”**：
  - `W`（Working）：当前修改中的工作版，允许在共享步数与损失限额内形成临时探索链；
  - `R`（Reference）：当前优化方向内的局部确认与回滚基准；
  - `B`（Best）：仅由独立密封验证集 `Val / CONFIRM` 选出的全局最优版，新方向一律重置 `W = R = B`；
  - 候选裁决：`Confirm`（对 `R` 有支撑增益 ∧ 相对父节点非负 ∧ 机制与对照检查全过 → `R ← C, W ← C`）、`Stage`（可执行、未触拒绝条件且在暂存限额内 → `W ← C`，`R` 不变）、`Roll back`（显著退化、机制失败或暂存耗尽 → `W ← R`）；
  - **证据寿命独立于候选寿命**：即使候选 `C` 被回滚丢弃，其执行 Trace、对比变化、CMH 检验结果与提炼的结构化 **Lessons**（含支撑案例、适用语境、例外情况与需保留的正确判例）均永久留存进历史 $H$；**若后续原样重提已被证伪的规则，控制器直接拒绝**；
  - **Ladder 风格密封验证**：`Val / CONFIRM` 的案例与 Trace 对演化 Agent **完全密封**，仅返回“是否晋升 + 当前最优分”；开源版对同一 CONFIRM 集的多次晋升引入递增严格阈值（spending threshold）以抑制自适应选择过拟合。

## 3. 对评价数据集（Judge）的可借鉴经验

- **用“同维度跨源组分歧采样 + 随机锚点”提升有限人工校准效费比**：人工标注预算紧缺时，优先把不同模型家族裁判在**同一评价维度**上结论相反的样本对推送专家盲标，并按输入 ID 哈希留出随机锚点捕捉共性盲区，可直接把有效决断标签产率提升约 37%、大幅削减平局浪费。
- **用三层白盒规格替代黑盒综合打分 Prompt**：将开放域评审拆解为 `Task Sheet`（任务先验）→ `Observations`（离散客观观测）→ `Preference Program`（任务条件化效用加权），既保持单点部署效率，又保留可做实现检查与增量统计检验的中间 Trace。
- **将“先实现检查、后效果检查”与盲审量表检测纳入裁判迭代**：修改评分规则后，先看典型错例 Trace 确认裁判是否真正观测并消费了新规则（并用盲审双看排查评分档位塌缩饱和），再在 CHECK 集上检验人类偏序一致率与对照保护集无回归，避免把“没实现好”误判成“想法没用”（首次未确认即切方向直接掉 **-5.0 pp**）。
- **坚持任务互斥三切分与密封验证集**：构建 `FIT / CHECK / CONFIRM` 时按原题 ID 互斥分组防止同题候选跨集泄漏，对负责迭代改规则的 Agent 严格密封最终验证集案例细节（仅回传晋升与总分），并在多轮晋升中抬高统计门槛。
- **回滚代码但永久保留失败诊断与结构化 Lessons**：消融量化表明“不留失败历史”掉 **-4.5 pp**、“去掉案例级 Trace”掉 **-4.1 pp**；每次因指标不升回滚裁判修改时，都应持久化保存触发样例、失败归因（未落实 vs 假设证伪）与已否决规则，阻止后续轮次反复重踩旧坑。

### 对闭环与校准的延伸启示

- **离线偏序一致率须配独立未入环指标交叉验收**：EvalOpt 在下游 C2/C3 实证中同时报告盲测人类胜率与未参与搜索的客观指标（功能通过率、VQAScore、AlignScore），提示自动化裁判演化闭环绝不能只盯内部一致率，必须挂载独立外部探针校验真实泛化并防隐蔽 Reward Hacking。

## 4. 原始资料与溯源

- 原始收集表：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 8）
- 论文：[arXiv:2612.02431 — EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback](https://arxiv.org/abs/2612.02431)
- 开源仓库：[microsoft/EvalOpt](https://github.com/microsoft/EvalOpt)（MIT 协议）
- 项目主页：[microsoft.github.io/EvalOpt](https://microsoft.github.io/EvalOpt/)
- 查阅范围：已核验一手原文（直接全文精读 `arXiv:2612.02431v1` HTML，以及 `microsoft/EvalOpt` 官方仓库 `README.md` 与 `docs/overview.md`）。
