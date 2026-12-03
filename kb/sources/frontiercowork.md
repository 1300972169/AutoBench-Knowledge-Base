---
object_type: SourceCard
id: src-frontiercowork
title: "FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work"
short_name: "FrontierCowork"
year: 2026
authors_or_org: "Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)"
source_type: benchmark
domains:
  - cowork
  - office
  - long-horizon
  - multimodal
raw_categories:
  - "07-Cowork-和多轮交互-Benchmark"
  - "08-Long-Horizon-Benchmark"
  - "14-Office-Task-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - question
  - rubric
  - solvability
  - rule-based-quality
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 4
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2611.41685"
  code: "https://github.com/nf202/FrontierCowork"
  blog: ""
  dataset: ""
  social: ""
one_liner: "清华大学 120 题六大专业领域 Harbor 协同基准，以时空六大 Cowork 挑战与六道专家放行门禁构造真实交付物任务，十款前沿系统最高仅 58.2 分。"
status: active
ingested_at: "2026-12-03"
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

> **Agent 速览**：清华大学（2026-11）发布的 120 题专业协同基准，从**时间轴**（工作接续、长程执行、动态适应）与**空间轴**（需求发现、跨资源依赖、多模态接地）系统刻画六大 Cowork 挑战（每题平均交织 3.9 项挑战），覆盖 Office / 沟通 / 科研 / 工程 / 商业运营 / 媒体设计 6 领域 21 种任务形态，全部封装为 Harbor 容器包并通过六道专家构造门禁，十款前沿模型-Harness 系统中最强者（GPT-6.2 Astra + Codex）均分仅 **58.2 / 100**。

## 1. 核心问题与方法设计

- **核心问题**：现有 Agent 基准大多从空白状态出发、单轮结束、前置写死全部需求、局限在单一应用或短答案输出，且开放交付物往往依赖未经校准的 LLM/人工偏好打分；它们未能刻画真实职场中“接手同事半成品、在需求中途变更下跨多系统保持口径一致并交付可继续编辑的专业产物”的核心难度。
- **时空六维 Cowork 挑战框架（附反事实判定准则）**：只有当“移除该挑战后任务明显变简单”时才标注该标签：
  - **时间轴（Temporal）**：
    1. **工作接续（Work continuation，55% / 66 题）**：在继承的半成品上扩展/修复且不破坏需保留部分（反事实：从零开始）；
    2. **长程执行（Long-horizon execution，95% / 114 题）**：跨阶段维护有效中间结果，如某商业任务在 14 阶段的第 3 阶段撤回临时数据源，后续全依赖前期留存证据（反事实：随时重拉原始输入）；
    3. **动态适应（Dynamic adaptation，46% / 55 题）**：在基准提交后响应中途到达的新政策、纠偏或环境突变并修订已完成工作（反事实：开头一次性给全要求）。
  - **空间轴（Spatial）**：
    4. **需求发现（Requirement discovery，58% / 69 题）**：从模糊委托与可能冲突、过期或越权的分散材料中推理实际生效规则与范围（反事实：完全写明的单指令）；
    5. **跨资源依赖（Cross-resource dependency，97% / 116 题）**：在独立文件、应用与交付物间保持同步一致（单工作簿内跨 Sheet 不算）（反事实：合并为单文件）；
    6. **多模态接地（Multimodal grounding，38% / 45 题）**：解析视觉输入（图表几何方向、截图批注、视频帧）并重新渲染自检视觉交付物（反事实：以纯文本替代图像）。
- **形式化任务模型**：$\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$，Agent 在时间预算 $B$（单阶段 20–180 分钟，商业多阶段按阶段界定）内产出终态 $s_T$ 与历史 $h_T$，由隔离容器中的隐藏判分器给出 $r = V(s_T, h_T) \in [0,1]$。总分采用**六领域等权均值**，避免题量不均扭曲总榜。

## 2. 评测机制与验证设计（Judge 视角）

- **按交付物本质分域的差异化验证体系（5 域程序化 + 1 域独立 VLM 评审）**：
  - **Office（22 题，程序化 Pass/Fail）**：在原生应用（如 LibreOffice）打开交付物，**原地修改输入值并重算公式**以验证活公式逻辑，同时核验数值、结构、排版与受保护区域；全项通过才得 1。
  - **Engineering（16 题，程序化 Pass/Fail）**：在原生工具链（布局流、EnergyPlus 仿真器、CAD 内核、构建系统）中重放交付物；含检查点哈希收据防篡改，若最终重放后仍改动工作区或破坏冻结草稿则判 0。
  - **Research（16 题，1–2 阶段，程序化）**：多数为全项 Pass/Fail，少数按通过检查项比例计分（若某项在交付证据中无法判定则从分母排除）；多阶段任务仅取最终阶段得分（因终版必须吸收前序结论修正）。
  - **Communication（26 题，5–9 轮，连续行级匹配）**：每轮须保存结构化表快照与不少于 200 字符的交接简报（缺一判 0）。主键经大小写/空白/别名归一化后匹配参考行：全字段一致得满分、仅关键字段一致得半分、漏行/重复行 0 分；按类型比对（枚举容忍同义词、UTC 时间戳、Commit 前缀）；**“留白防幻觉”机制**——未知值记空且仅空匹配空，奖励诚实留白而非猜测；多余未匹配行计入分母（$\text{credit} / (N_{\text{ref}} + N_{\text{unmatched}})$），跨轮取均。
  - **Business（20 题，3–16 阶段，分阶段 Pass/Fail 取均）**：每阶段独立核验分析工作簿、交接件与 ERP 记录；某阶段失败不终止后续流程，允许后续阶段继续得分。
  - **Media（20 题，无参考解，独立模型 Rubric 评审）**：保留给无法程序化判定的艺术/设计品质。每题专属 5 维 Rubric（每维 0–3 分、总分 15 分归一化，其中**严格包含 1 维“忠实于委托与源事实”**，其余覆盖视觉完成度、原生项目可续编辑性等）。由独立评审模型 GPT-6.1 Sol（high 推理强度、每次新上下文、盲审隐藏被测系统身份）直接读取导出成品，**自行渲染证据帧**，并**亲自打开、编辑、保存再重开原生项目副本**测可编辑性；缺失/损坏/打不开直接判 0。
- **六道专家放行门禁（Construction Gates）**，发布前全量强制通过：
  1. **Authenticity Gate**：记录全部真实源材料溯源，并对人为叠加的变更/审批事件显式标注为 constructed；
  2. **Challenge Presence Gate**：每项标注的挑战必须通过反事实变体检验；
  3. **Completeness Gate**：每一条隐藏检查项与允许等价解都必须能从委托书、契约或该阶段可见材料中推导，严禁隐藏未声明的额外义务；
  4. **Solvability Gate**：参考解须仅凭 Agent 可见输入与工具在预算内跑通；
  5. **Verifier Validity Gate**：四联测试——参考解得满分、未改动工作区的空提交得 0、**允许的等价输出（permitted equivalents）必须通过**、**刻意破坏的负样本变体必须拒收**，且多阶段判分器逐阶段单独验证；
  6. **Reproducibility Gate**：锁定镜像 Digest、初始状态逐次完全一致、隐藏材料（`tests/`, `solution/`, `private/`）与 Agent 容器物理隔离。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **四阶段构造流水线**：收集领域专家日常高频痛点与交付物预期 → 基于公开真实素材（统计/财报发布、Enron 破产邮件归档、Apache Kafka 邮件列表、EIA 2024 天然气实测流向图、ITDP/UN-Habitat CC BY 4.0 指南、开源 3D 动画与 CAD 零件等）改写为同事/客户视角委托书与完整验收契约 → Harbor 容器打包 → 专家过六道门禁。
- **六领域 21 种任务形态分布**：
  - Office(22)：O1 决策分析(11)、O2 模板填报(4)、O3 文档修复(4)、O4 报告构建(3)；
  - Communication(26)：C1 交易协调(15)、C2 开源发布协调(7)、C3 跨项目承诺追踪(4)；
  - Research(16)：R1 统计断言审计(6)、R2 规则指标计算(4)、R3 记录链接去重(3)、R4 管线迁移复现(3)；
  - Engineering(16)：E1 约束变更设计闭环(6)、E2 控制辨识调参(5)、E3 工程系统修复(5)；
  - Business(20)：B1 财务对账与 ERP 审计(7)、B2 政策审批决策(5)、B3 评审后仪表盘修订(4)、B4 产能规划(4)；
  - Media(20)：M1 影视/动效制作(13)、M2 出版物排版(3)、M3 设计修订(4)。
- **隔离运行与多阶段注入架构**：
  - 全部采用 Harbor 目录规范（`task.toml`, `instruction.md`, `environment/`, `tests/`, `solution/`，多阶段增设 `steps/<stage>/`），下一阶段指令与材料仅在进入该阶段时才挂载入工作区；
  - 领域专属本地服务：Communication 内置按轮投递归档的本地 Email Workbench，Engineering 内置发布变更通知与接收放行决策的 Operator Service，Business 内置跨阶段持久化的电子表格/ERP 系统；
  - 除 Communication 外外网全封禁，仅经 `environment/model-relay/` 白名单中继访问模型网关；容器配额从 Communication 的 1 CPU / 1 GB 扩展至 Media（视频与 3D 渲染）的 4 CPU / 16 GB，镜像通过内容 Digest 锁定。

## 4. 关键实验结论与局限 / 边界

- **十款前沿系统主榜（Table 2，每题 1 次，各系统最高推理强度）**：
  - **GPT-6.2 Astra (Codex)** 以 **58.2** 居首（Office 59.1 / Comm 44.4 / Research 73.3 / Eng 62.5 / Business 57.0 / Media 53.0），仍在 6 域中 4 域低于 60，全榜无任何系统在任何领域超 74；
  - 其余头部依次为 **Claude Opus 5.5**（49.5）、**Claude Fable 5.1**（44.9）、**Claude Sonnet 5.5**（41.8）、**DeepSeek V4.1 Flash**（39.7）、Tencent Hy4（30.5）、Kimi K3.1 Pro（30.2）、GLM-5.3 Flash（27.6）、Doubao Seed Evolving（25.4）、Qwen3.8 Max（18.1）；
  - **领域分化与均值难度**：Communication 全榜均值最低（24.5，单笔长事务邮件协调最难仅 21.3），Research 均值最高（51.7）且区分度最大（极差 53.5 分，Office 极差 50.0 分）；系统跨领域排序剧烈洗牌（如 Opus 在四域第二但在 Media 仅列第四，落后 Fable 45.3 与 DeepSeek 39.3）。
- **Token 与成本帕累托前沿（Section 3.5 & Table 7）**：
  - Token 消耗不单调对应高分：Astra/Opus/Sonnet/Qwen 均值 4.4–4.8M tokens/题，而 DeepSeek/GLM/Kimi 达 14.6–18.5M tokens/题；
  - 推理成本帕累托前沿为 **DeepSeek V4.1 Flash**（39.7 分 / **$0.34/题**）→ **Sonnet 5.5**（41.8 / $2.13）→ **Opus 5.5**（49.5 / $3.78）→ **Astra**（58.2 / **$8.58/题**，120 题全测约 $1,029）；Fable 花费与 Astra 相当（$8.60）但低 13.3 分。
- **四项深度案例揭示的典型长程失效模式**：
  1. **状态更新滞后于文本备注（`cd036`）**：第 9 轮新邮件重新打开已定案议题时，Opus 与 Sonnet 把新疑问写进自由文本备注，却将结构化状态字段锁死在第 5 轮旧值（37 次修订中留 5/9 条陈旧值），导致下游按字段筛选失效；
  2. **盲信脚本提取不核对渲染成品（`streets_team_reading_edition`）**：8/10 系统在事实保真维度得 0 分——Opus 按行高拼串混排三栏、Sonnet 裁掉图侧尺寸条、Kimi 错配图文说明却自检汇报“0 missing”；
  3. **“收尾全量重跑”反毁冻结基线（`engineering 33`）**：GLM 在检查点修改代码后，临交卷执行“确认新旧两版均能跑通”命令意外重写了已被哈希收据锁定的 15/28 个草稿文件，反从 100 分归零；
  4. **过度臆测推翻视觉证据（`CB4-MM-012`）**：EIA 流向图分支方向只存在于图像几何中、文本层缺失；DeepSeek 已正确读出负向流出却自行脑补“残差为 0 显得工单无意义”而删项，Qwen 计划写减号但代码写错加号，双双归零。
- **局限与边界**：
  1. 评测对象为“完整模型 + Harness 系统”（Astra 用 Codex、其余 9 个用 Claude Code），未拆解模型与 Harness 的独立贡献；
  2. 每题仅单次运行，未估计多轮采样的方差；
  3. Media 域无确定性参考解，依赖单一闭源 VLM（GPT-6.1 Sol）评审且公开论文未给出 Media 评审模型与人类专家的一致率统计；部分预构建镜像以占位符 Registry 发布，复现需自建镜像与 Model Relay。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **六道放行门禁（尤其 Completeness Gate 与 Verifier 四联测）（`question` / `solvability` / `rule-based-quality`）**：比常见“参考解+空提交”更进一步，强制验证**允许等价解不误杀（anti-false-negative）**与**刻意篡改变体必拒收（anti-false-positive）**，且每一条隐藏验收条件必须能在可见材料中溯源，杜绝出题人“暗藏潜规则”。
- **原地改数重算与“修改后复检”防伪机制（`rule-based-quality`）**：Office 判分通过原地篡改输入值并调用原生应用重算彻底封堵硬编码结果；Engineering 通过收据哈希锁定前置阶段产物并禁改终态，防止后期破坏性操作。
- **“留白优于瞎猜”结构化匹配与多余行惩罚（`rubric`）**：在信息抽取/协调类任务中，将未匹配多余行加入分母、空值仅匹配空值，天然压制模型靠穷举或编造字段刷召回的作弊动机。
- **VLM 评审的“最小化保留原则 + 主动取证交互”（`rubric` / `calibration`）**：仅把确实无法程序化判定的设计维度交给独立盲审模型，且让评审模型自行渲染帧、实际执行“打开→编辑→保存→重开”测试，并强制将“忠实于源事实”列为五维之一。

### 对 Builder KB 的可迁移资产
- **时空六维挑战清单 + 反事实必要性测试（`task-framing` / `difficulty-scaling`）**：Builder 在设计长程困难题时，可用“移去该特征是否明显变简单”作为造题自检尺，刻意组合**继承半成品 + 中途需求变更 + 跨系统同步 + 视觉专属信息（文本层缺失）**来打破单步问答与纯文本捷径。
- **分阶段按需挂载与本地工作台仿真（`env-runtime`）**：通过 `steps/<stage>/` 动态释放中途变更材料，搭配本地邮件服务器/Operator 服务/持久化 ERP，在完全断网的可复现 Harbor 容器中还原真实多轮职场动态。
- **成本-性能帕累托感知的多域等权聚合（`difficulty-scaling`）**：在多领域混合基准中按领域等权汇总，并统一拆解 uncached input / cache read / output 计价，为后续 Benchmark 区分度与评测性价比评估提供模板。

### 对 Auto-Research 闭环的启示
- **揭示了自主研究 Agent 的四大“工作管理”硬伤**：前沿模型失败常非知识不足，而是不会做**跨修订状态同步**、**交付前渲染视觉回检**、**修改后保护已冻结基线（防回归覆盖）**以及**不篡改原始实证证据**——这些均是 Auto-Research 闭环中 `Builder` 与 `Editor` Agent 极易踩中的同构陷阱，应固化为系统级护栏（如 Git/哈希基线写保护、修改后强制双端核验）。

## 6. 原始资料与溯源

- 论文：[arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- 代码仓库：[nf202/FrontierCowork](https://github.com/nf202/FrontierCowork)（含 120 题 Harbor 包索引 `tasks.csv` 与领域任务结构）
- 原始收集表溯源：
  - [`Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md`](../../Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md)
  - [`Benchmark-Collection/08-Long-Horizon-Benchmark.md`](../../Benchmark-Collection/08-Long-Horizon-Benchmark.md)
  - [`Benchmark-Collection/14-Office-Task-Benchmark.md`](../../Benchmark-Collection/14-Office-Task-Benchmark.md)
