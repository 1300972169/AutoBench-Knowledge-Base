---
object_type: SourceCard
id: src-evalopt
title: "EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)"
short_name: "EvalOpt (Microsoft AgentOpt)"
year: 2026
authors_or_org: "Microsoft, Fudan, USC, XJTU, SJTU, Yale (Muzhao Tian, Anzhe Cheng, Zezi Zeng, Yifan Yang, Yan Li, Xin Gao, Zisu Huang, Jingwen Xu, Mingxi Cheng, Bei Liu, Kai Qiu, Qi Dai, Dong Chen, Yue Dong, Xiaoqing Zheng, Chong Luo)"
source_type: auto-benchmark
domains:
  - general
  - multimodal
  - auto-research
raw_categories:
  - "19-Auto-Benchmark-相关工作"
kb_target:
  - judge
  - meta
judge_dimensions:
  - calibration
  - rubric
  - question
builder_stages:
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 3
  autoresearch: 5
verification_paradigm: preference-evolution
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2612.02431"
  code: "https://github.com/microsoft/EvalOpt"
  blog: "https://microsoft.github.io/EvalOpt/"
  dataset: ""
  social: ""
one_liner: "Microsoft AgentOpt 团队提出面向开放域任务的固定权重裁判自动演化框架（EnvOpt 姊妹篇）：以「同维度跨源组分歧采样 + 随机锚点」将有效人类标注产率提升 37.3%，再通过「实现检验/效果检验双分离 + W/R/B 三态回滚保诊断 + 密封 Val 验证」深度优先演化可执行评估程序，跨 19 领域达到 69.6% 一致率（超 Seed +8.0 pp、超 GEPA +5.5 pp）且显著提升下游 Critique 与 RL 训练。"
status: active
ingested_at: "2026-12-03"
---

# EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)

> **Agent 速览**：EvalOpt（`arXiv:2612.02431`，Microsoft AgentOpt 系列中与 `EnvOpt` 并列的姊妹篇）直击开放域评测最根本的难题：**人类很容易判断两个产出谁更好，却难以直接写出可执行评分程序；而在有限标注预算下盲目改 Prompt 既浪费人力，又容易把“尚未正确实现的修补”误判为“无效想法”而过早放弃**。EvalOpt 在**冻结基座模型权重**前提下，通过两大支柱将稀疏人类成对偏好转化为可复用的单点评分程序（Task Sheet → Observations → Preference Program）：① **同维度跨源组分歧偏好挖掘**（加随机锚点防共性盲区，在 PPT 实测中有效决断标签产率提升 **+37.3%**，平局率从 36% 压至 13%）；② **深度优先诊断式演化**（严格分离「实现检查 Implementation Check」与「效果检查 Effectiveness Check」、维护 `W / R / B` 三态、**回滚丢代码但永久保留执行诊断与结构化 Lessons**、且 Val 验证集对演化 Agent 保持密封防过拟合）。跨 4 大任务族 19 个领域，EvalOpt 将 held-out 人类偏好一致率从 Seed 的 61.5% 提升至 **69.6%（+8.0 pp）**，领先最强基线 GEPA **+5.5 pp**，并在下游 Critique 修正（60.8% 人类胜率）与 Qwen3.5-9B 奖励训练（59.1% 胜率）中得到独立外部验证。它是 AutoBench **Judge KB 校准闭环与 Editor Agent 回滚保诊断机制**的第一号核心方法论底座。

## 1. 基本信息与来源溯源

| 字段 | 内容 |
| :--- | :--- |
| **完整标题** | EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback |
| **作者 / 机构** | Muzhao Tian, Anzhe Cheng, Zezi Zeng, Yifan Yang, Yan Li, Xin Gao, Zisu Huang, Jingwen Xu, Mingxi Cheng, Bei Liu, Kai Qiu, Qi Dai, Dong Chen, Yue Dong, Xiaoqing Zheng, Chong Luo（Microsoft, Fudan, USC, XJTU, SJTU, Yale） |
| **发布时间** | 2026 年 12 月（`arXiv:2612.02431v1`, 2026-12-01；同步 MIT 协议开源完整 Python 框架） |
| **来源类型** | `auto-benchmark`（开放域 Evaluator 自动演化与人类偏好校准框架） |
| **证据等级** | `verified-primary`（直接全文精读 `arXiv:2612.02431v1` HTML，以及 `microsoft/EvalOpt` 官方仓库 `README.md` 与 `docs/overview.md`） |
| **主要链接** | [Paper](https://arxiv.org/abs/2612.02431) · [Code](https://github.com/microsoft/EvalOpt) · [Project Page](https://microsoft.github.io/EvalOpt/) |
| **原始调研溯源** | [19-Auto-Benchmark-相关工作.md](../../Benchmark-Collection/19-Auto-Benchmark-相关工作.md) |

---

## 2. 核心架构与方法论（How It Works）

EvalOpt 将待优化的评估器表示为**可编辑、可执行、单点部署（Pointwise at Deployment）的结构化程序** $E_\theta$：部署时仅输入单个任务 $x$ 与单个候选产出 $y$（支持纯文本、图像或图文混合），不看对手产出也不看人类标签，独立输出中间观测与标量分数 $\bar{s}_\theta(x, y)$（重复执行取中位数）。开源参考实现将其固化为三层 JSON 规范：
1. **Task Sheet（任务规格表）**：仅由任务 $x$ 生成一次（同任务所有候选共享），抽取类别、目标风格、必需元素等上下文条件；
2. **Observations（结构化观测）**：用明确定义的离散等级（如 `missing_major_elements: 0 / 1 / 2 / 3+`）逐项描述单个产出（支持全分辨率或一瞥级观测）；
3. **Preference Program（条件偏好计分程序）**：将各观测值映射为效用分，支持全局规则与**任务条件规则**（如 `saturation when category in [landscape_nature]: 0 -1 ... 4 +1`）。

### 2.1 支柱一：同维度跨源组分歧偏好挖掘（Disagreement-Based Preference Mining）
- **同源去重（Source Grouping）**：共享同一基座模型或底层指标的评估信号归入同一源组；在同一质量维度 $q$ 上每个源组**至多投 1 票**，组内自相矛盾则弃权——避免高度相关的代理信号合谋刷票。
- **同维度冲突排序**：仅比较**不同源组在同一质量维度 $q$ 上的相反偏好**（绝不拿“清晰度”与“完整性”跨维度比冲突，也不将平局或缺失算作冲突）：
  $$P(r) = \sum_q I_{\mathrm{within}, q}(r)$$
- **随机锚点（Random Anchor）**：在排序前按原始输入 ID 哈希抽留一批随机锚点对（确保同一输入下的候选对同进同出，严格避免 Train/Val/Test 跨集泄漏），专门捕获「所有现有信号一致犯错」的共同盲区。
- **严格分工原则**：评估信号仅决定**问哪几对（which pairs）**，绝不决定谁赢；目标序标签来自盲测人工标注或经严格审计复用的同协议历史标签。

### 2.2 支柱二：深度优先诊断式演化（Depth-First Evaluator Evolution）
核心洞察：**单次改动未提分，可能是“想法本身没用”，更可能是“Prompt/规则没真正被裁判执行或未被计分程序消费”**。若一遇挫折就切换方向（广度试错），所有复杂修补都会半途而废。

#### (1) 双分离检验机制（Implementation Check vs. Effectiveness Check）
每个改进方向（Direction = 目标误差模式 + 拟议修正方案）启动时必须先明确定义两道独立检验：
- **Implementation Check（实现检查）**：核查**执行记录 Trace**而非仅看代码改没改——裁判是否在引用样例上准确记录了目标区分特征？计分规则是否按约定消费了该观测？（开源最新版进一步引入**盲审第二阅读者 Blind Second Reader**同时看两份产出但不知胜负，若盲审能区分而单点裁判打成同档，系统立即诊断为**量表饱和 Scale Saturation**，指导 Agent 细分档位而非放弃方向！）
- **Effectiveness Check（效果检查）**：仅在实现检查通过后，在训练/CHECK 对比集上检验人类偏好排序一致率是否提升，并强制检查预先声明的**对照保护集（Contrast Cases）**不发生回归（开源版在 `FIT / CHECK / CONFIRM` 任务互斥切分上采用单侧符号检验 + 按现有分差层化的 Cochran-Mantel-Haenszel 检验，检验新观测是否提供超出当前分差的增量预测力）。

| Implementation Check | Effectiveness Check | 方向控制动作 |
| :---: | :---: | :--- |
| **未通过** | —（暂不以分数否决想法） | **留在同一方向继续修补实现**（如补工具调用、修正观测定义、细分饱和量表） |
| **通过** | **通过** | 方向有效，按 `Confirm / Stage` 状态机推进 |
| **通过** | **未通过** | 正确实现仍无收益 → **果断终止该方向**，记录失败证据，从 `B` 重启新方向 |

#### (2) 三态版本机（`W / R / B`）与“回滚保诊断”
- **`W`（Working）**：当前正在修改的工作版，允许在共享步数与损失限额内形成临时探索链（Provisional Staged Chain）；
- **`R`（Reference）**：当前方向内的局部确认与回滚基准；
- **`B`（Best）**：仅由独立密封验证集 `Val / CONFIRM` 选出的全局最优版（跨方向唯一继承入口，新方向一律重置 `W = R = B`）。
- **候选裁决规则**：
  - **`Confirm`**：对 `R` 有支撑增益 ∧ 相对父节点非负 ∧ 机制与对照检查全过 → `R ← C, W ← C`；
  - **`Stage`**：可执行且未触发拒绝条件、在暂存限额内 → `W ← C`，`R` 不变；
  - **`Roll back`**：触发显著退化、机制失败或暂存耗尽 → `W ← R`。
- **核心设计：证据寿命独立于候选寿命**：即使候选 `C` 被回滚丢弃，其执行 Trace、对比变化、CMH 检验结果与提炼出的结构化 **Lessons**（含支撑案例、适用语境、例外情况、需保留的正确判例）均永久留存进历史 $H$；**若 Agent 之后原样重新提出已被证据证伪的规则，控制器直接拒绝**。
- **Ladder 风格受限验证反馈**：`Val / CONFIRM` 的案例与 Trace 对演化 Agent **完全密封**，仅返回“是否晋升 + 当前最优分”；开源版进一步对同一 CONFIRM 集的多次晋升引入递增严格阈值（spending threshold）以抑制自适应选择过拟合。

---

## 3. 关键实验设置与实证结论（Verified Empirical Results）

### 3.1 C1 评测一致率主实验（Table 1：4 任务族 × 19 领域，GPT-5.6 Sol，5 次独立搜索）
覆盖 19 个等权领域：**Structured Visuals (SV1–5)**（PPT 幻灯片/整套 Deck、网页 Design2Code/WebDev Arena）、**Images & 3D (IG1–6)**（图像描述/生成/编辑/3D）、**Text Generation (TG1–5)**（摘要/长文 QA/WMT MQM 翻译/指令遵循/对话）、**Automated Research (AR1–3)**（研究构想/消融方案/审稿判断）。主指标为**决断对准确率（Decisive-Pair Accuracy，预测平局计错）**，Val/Test 取 3 次独立执行中位数：

| 优化方法（同 Seed、同人类反馈与搜索预算） | SV (5) | IG (6) | TG (5) | AR (3) | **19 域总体均值 (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Seed Evaluator（初始领域基线） | 61.7 | 58.6 | 67.6 | 57.0 | 61.5 |
| Learned Signal Fusion（仅重加权固定信号） | 63.7 | 60.2 | 69.0 | 57.5 | 63.0 (+1.5) |
| Meta-Harness | 64.2 | 60.9 | 69.9 | 57.8 | 63.7 (+2.2) |
| SkillOpt | 64.8 | 60.7 | 70.3 | 58.3 | 63.9 (+2.4) |
| GEPA（最强程序优化基线） | 64.7 | 61.6 | 69.4 | 59.3 | 64.1 (+2.6) |
| **EvalOpt** | **70.6** | **67.2** | **74.6** | **64.2** | **69.6 (+8.0 vs Seed, +5.5 vs GEPA)** |

- **全领域普适增益**：在全部 19 个领域上均超过 Seed，单领域涨幅 **+3.6 至 +11.3 pp**（其中 SV4 PresentBench +11.3 pp、AR3 AAAR 审稿 +11.2 pp、IG3 图像编辑 +10.9 pp、IG2 HPDv2 +10.5 pp、SV3 WebDev +10.2 pp）。

### 3.2 搜索策略与组件消融（4 域均值：SV3 网页、IG1 描述、TG1 摘要、AR1 研究构想，预算 100 单位）

| 策略 / 单组件消融 | 4 域测试准确率 (%) | 相对完整版变化 | 每方向平均修改轮数 |
| :--- | :---: | :---: | :---: |
| **Full EvalOpt（诊断式延续）** | **72.1%** | — | **3.8** |
| Fixed Patience（固定耐心轮数） | 68.2% | **-3.9 pp** | 3.6 |
| History-based Search（留历史但每步可切方向） | 67.4% | **-4.7 pp** | 1.6 |
| 消融：首次未确认即立刻切换方向 | 67.1% | **-5.0 pp** | — |
| 消融：不保留失败历史（No Retained History） | 67.6% | **-4.5 pp** | — |
| 消融：去案例级 Trace 反馈（仅留总分） | 68.0% | **-4.1 pp** | — |
| 消融：禁用暂存态（No Staging） | 68.1% | **-4.0 pp** | — |

- 关键证明：EvalOpt 与 Fixed Patience 平均深度几乎相同（3.8 vs 3.6），却高出 **+3.9 pp**，说明收益来自**基于诊断的智能延续**而非单纯多改几轮。

### 3.3 偏好挖掘标注效率实证（SV1 幻灯片人工标注实验 + 4 域回放）
- **SV1 真实标注实验**（同预算：100 对幻灯片、400 个问题 [100 综合 + 300 分维度]、900 次单人评分，双人盲评 + 第三人仲裁）：
  - 有效决断标签数：**324 vs 236（+37.3%**，决断率 **81% vs 59%**）；
  - 平局数暴降：**52 vs 144**（平局率从 **36% 降至 13%**）；
  - 每百次评分产出有效标签：**36.0 vs 26.2**（综合偏好 78 vs 54，分维度偏好 246 vs 182）。
- **4 域已有标签回放（100 组预算）**：分歧挖掘较随机采样将 EvalOpt 测试准确率从 **70.3% 提升至 72.1%（+1.8 pp）**（总成本 106 vs 102 单位）。

### 3.4 下游任务独立验证（C2 Critique 修正 & C3 RL 奖励训练，4 域均值）
- **盲测人工偏好胜率（计平局为 0.5 胜）**：
  - **C2 Critique-Guided Revision（GPT-5.6 Sol 生成器）**：EvalOpt 指导版对 Seed 指导版胜率 **60.8%**，对无 Critic 自我修正胜率 **58.9%**；
  - **C3 Reward-Guided Training（冻结裁判训练 Qwen3.5-9B）**：EvalOpt 奖励训练版对 Seed 奖励训练版胜率 **59.1%**。
- **完全未入环的独立外部客观指标（Tables A14–A15）**：
  - 网页功能需求通过率：C2 `79.1% → 84.5% (+5.4 pp)`，C3 `68.4% → 74.3% (+5.9 pp)`；
  - 图像描述 VQAScore：C2 `76.4 → 79.5 (+3.1)`，C3 `70.5 → 75.5 (+5.0)`；
  - 摘要忠实度 AlignScore：C2 `82.5 → 85.1 (+2.6)`，C3 `75.5 → 79.1 (+3.6)`。

---

## 4. 对 AutoBench 双知识库的可迁移启示

### 4.1 Judge KB（评价、核验与校准）
- **`calibration`（AutoBench 前 $N=3$ 轮校准期的核心执行引擎）**：
  1. **同维度跨源组分歧采样 + 随机锚点**：在人工标注预算极度稀缺的 Judge 校准期，优先向人类专家推送「不同模型家族裁判在**同一评价维度**（如 $s^{(1)}$ 真实性或 $s^{(2)}$ Rubric 质量）上结论相反」的基准对比对，并固定保留随机锚点捕捉共性盲区，可直接提效 ~37%。
  2. **任务互斥的 `FIT / CHECK / CONFIRM` 三切分 + 密封验证集**：校准 Judge KB 时，绝不把用于最终决定冻结版本的 Val 案例细节泄露给 `Editor Agent`，仅反馈晋升结果与总分，并在多轮对比中提高晋升门槛以防验证集过拟合。
  3. **先查“实现”再查“效果” + 盲审检测量表饱和**：修改一条 `JudgePattern` 后，先在典型错例 Trace 上核验 `Judge Agent` 是否真正观测并使用了该规则（必要时用盲审双看检测评分档位是否塌缩饱和），再在 CHECK 集上统计人类偏序一致率与对比保护集无回归。
- **`rubric`（三层解耦评估规格：Task Sheet → Observations → Conditional Preference Program）**：
  - 替代笼统打分 Prompt，将开放域评价拆为「基于题目先验的条件抽取 → 离散可观测事实记录 → 任务条件化效用加权」，使 Judge 既能单点打分又保留高度可调试的中间证据。

### 4.2 Builder KB（造题、环境与数据合成）
- **`probe-filtering`（分歧样本即高信息量边界样本）**：跨异构基线/评判信号在同维度出现最大分歧的样本对，天然是暴露评测盲区与模型能力边界的高价值探针；此外 C2/C3 证实一个校准良好的开放域 Evaluator 可直接转化为 Builder 生成产物的 Critique 修正器与后训练 Reward。

### 4.3 Auto-Research 闭环与演化机制
- **直接支撑 AutoBench 的「棘轮 + 回滚保诊断（`演化与校准笔记`）」协议**：
  - EvalOpt 消融量化证明了「不保留失败历史」会掉 **-4.5 pp**、「没有案例级 Trace」会掉 **-4.1 pp**、「一错就切方向」会掉 **-5.0 pp**；
  - 因此 AutoBench `Editor Agent` 在每次因指标未升而回滚 `kb/judge-kb/` 或 `kb/builder-kb/` 修改时，**必须强制保留结构化失败 Lesson（触发案例、失败类型是实现未生效还是假设无效、已证伪规则黑名单与待保护正例）**，避免跨轮循环踩同一个坑。

---

## 5. 局限性、失败模式与边界条件

1. **强依赖可诊断的中间执行 Trace**：若评估器为黑盒单次打分而不记录观测与计分链路，实现检查无从下手（消融去 case-level trace 直接掉 4.1 pp）。
2. **演化 Agent 自身归因可能误判**：诊断与“继续/结束方向”裁决仍属 LLM 主观判断而非确定性定理，可能错误解读失败原因，需配合独立轨迹审查与硬性连续拒绝/步数熔断上限。
3. **跨领域迁移尚未验证**：19 领域均为**逐领域独立优化**一个专用评估器，论文明确未评估把某个领域演化出的 Evaluator 迁移到另一领域的效果。
4. **验证集自适应过拟合残余风险与下游覆盖范围**：即便对演化 Agent 密封 Val 案例，多次晋升比较仍存在自适应选择风险（开源版已引入 spending threshold 缓解）；下游 C2/C3 实证仅覆盖 4 个领域与固定模型组合，且论文提醒「离线偏好一致率提升并不自动等价于下游无 Reward Hacking」，仍需外部无参考客观指标交叉验收。

---

## 6. 关联知识图谱与检索线索

- **本批核心方法横向关联**：
  - 与 `EnvOpt`（`src-envopt`）为 Microsoft AgentOpt 同系列姊妹篇——`EnvOpt` 闭环演化可执行训练环境，`EvalOpt` 闭环演化开放域评估程序，二者合体即构成 AutoBench「Builder × Judge 双飞轮」最完整的工业界对应；
  - 与 [EnvAudit](./envaudit.md) 形成评测质量的「两翼」：EnvAudit 专攻确定性代码/Harbor 沙箱的反作弊与执行门控，EvalOpt 专攻开放主观任务的人类偏序对齐与诊断演化；
  - 与 [Soft-SVeRL](./soft-sverl.md) 互补：EvalOpt 的条件偏好计分程序（Conditional Preference Program）超越了 Soft-SVeRL 的等权线性 Checklist 平均，解决了开放域跨维度权衡问题；
  - 与 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) 形成直接补位：可用来演化并校准 AutoBenchmark 中的五维 LLM 审查器。
- **其他跨库关联 ID**：`src-envopt`、`src-scientific-taste`、`src-autoautoresearch`、`src-bankertoolbench`、`src-omegause-officeval`。
- **检索关键词**：`EvalOpt`, `Microsoft AgentOpt`, `disagreement-based preference mining`, `source grouping`, `random anchor`, `depth-first evaluator evolution`, `implementation check`, `effectiveness check`, `scale saturation`, `W/R/B states`, `rollback with diagnostics`, `sealed validation`, `CMH test`。
