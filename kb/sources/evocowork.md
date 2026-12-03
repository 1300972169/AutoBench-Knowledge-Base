---
object_type: SourceCard
id: src-evocowork
title: "EvoCowork: A Benchmark for Real-World Office Tasks"
short_name: "EvoCowork"
year: 2026
authors_or_org: "PKU (OpenDCAI), SYSU, SJTU, MUC, Beihang, USTC (Zhou Liu, Xingyan Chen, Wentao Zhang et al.)"
source_type: benchmark
domains:
  - cowork
  - office
  - auto-research
raw_categories:
  - "07-Cowork-和多轮交互-Benchmark"
  - "14-Office-Task-Benchmark"
kb_target:
  - judge
  - builder
  - meta
judge_dimensions:
  - rubric
  - solvability
  - rule-based-quality
  - calibration
builder_stages:
  - task-framing
  - env-runtime
  - ground-truth
  - difficulty-scaling
  - probe-filtering
relevance_scores:
  judge: 5
  builder: 5
  autoresearch: 5
verification_paradigm: hybrid-rule-plus-rubric
evidence_level: verified-primary
primary_urls:
  paper: "https://arxiv.org/abs/2610.14828"
  code: "https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark"
  blog: ""
  dataset: ""
  social: ""
one_liner: "240 题四模态原生 Office 交付物与 Harness 递归自进化（RSI）评测基准，揭露“单模态进化增益无法自动迁移到跨文件协同”及“代码白盒检查与人类对齐排序完全相反”两大核心实证。"
status: active
ingested_at: "2026-12-03"
---

# EvoCowork: A Benchmark for Real-World Office Tasks

> **Agent 速览**：北大 OpenDCAI 等团队（2026-10，仓库名 `CoworkEvoBench` v0.5）构建的 240 题办公交付物与 Harness 级递归自进化（RSI）基准，涵盖 PPT / Word / Excel / 跨文件协同四模态（各 60 题、59 任务家族、11 个开源上游来源），以 Harbor 0.21.0 容器封装、确定性原生文件校验 + VLM 视觉 Rubric（70/30）打分，并按泄漏组严格切分 Feedback(90) / Selection(30) / Final ID(60) / Final OOD Cross-office(60)。核心发现：ACE 与 AHE 虽在单模态域内提分 +4.90/+2.64，但跨文件迁移仅 +0.03/-1.72；且白盒正负例检查与盲审人类一致率在四模态上呈完全逆序。

## 1. 核心问题与方法设计

- **核心科学问题**：在冻结模型权重的前提下，Agent Harness 递归自进化（修改上下文 Playbook 或重写 Harness 代码）在单模态办公反馈任务上获得的提分，究竟是可复用的通用工作流能力，还是针对反馈任务的局部过拟合？能否迁移到要求多文件口径一致、原生可编辑的跨文件办公协同（Cross-office）任务？
- **四模态均衡矩阵与工作为中心（Work-Centered）设计**：
  - 共 **240 题**（60 Presentation + 60 Document + 60 Spreadsheet + 60 Cross-office），涵盖 59 个去重任务家族、11 个许可兼容公开来源、**625 个输入文件**与 **532 个要求交付物**（其中 60 道 Cross-office 独占 343 个交付物，平均 5.7 个协同输出文件/题）。
  - 强调最终交付物必须同时满足**内容准确**、**原生可编辑**（如保留活公式、原生图表/表格对象而非静态截图/硬编码常量）与**跨文件一致**。
- **防泄漏三向演化协议（Controlled RSI Protocol）**：
  - 按**泄漏连通分量（leakage groups）**（共享来源文档、模板、实体或近重复工作流强制归入同一分区）切分为：
    - **Feedback（90 题）**：PPT/Word/Excel 各 30 题、Cross-office 0 题——向演化器暴露轨迹、交付物、得分与 Rubric 诊断；
    - **Selection（30 题）**：三单模态各 10 题——仅暴露计量后的汇总验证分（限 4 次查询、最多 3 个候选、24 小时、100M 更新 Token 预算）；
    - **Final ID（60 题）**：三单模态各 20 题（测试域内泛化）；
    - **Final OOD（60 题）**：全部 60 道 Cross-office 题（测试组合协同迁移）。
  - 选定版本在进入 Final 前严格冻结，与初始共享种子 Harness $H_0$（mini-SWE-agent 2.4.6 办公适配版）在同模型（GLM 5.3）、同预算（80 API calls、2M tokens/题、600–3,600s 超时）下配对评测。

## 2. 评测机制与验证设计（Judge 视角）

- **交付物感知混合判分架构（Artifact-Aware Judge）**：
  - 所有任务采用任务专属确定性程序判分器检查文件合法性、原生可编辑结构、事实数值、活公式、跨文件一致性、来源溯源与保护区完整性。
  - 对涉及视觉排版质量的 PPTX/PDF 任务（全部 60 题 PPT 与 36/60 题 Cross-office），叠加固定 Codex–VLM 视觉 Rubric 评估层级、间距、平衡、保真与专业度（精确复刻类任务提供参考渲染图，开放生成类不提供），按 $r_{i,a,s} = 0.7\,r^{\mathrm{det}}_{i,a,s} + 0.3\,r^{\mathrm{vis}}_{i,a,s}$ 合成总分并独立留存两分量；Word、Excel 与其余 24 道 Cross-office 为纯确定性打分（$r = r^{\mathrm{det}}$）。
  - **基础设施故障严格隔离**：渲染器、VLM 或 Provider 故障单独标记为评估基建故障，绝不静默转成 Agent 0 分。
- **720 次全量白盒实现审计（Ref / Empty / Corrupt）**：在断网冻结 Docker 镜像中对 240 题逐一重放三类用例（容差 $10^{-6}$）：
  - **参考解（期望 1.0）**：四模态全部 **1.00（240/240）** 通过；
  - **空输出目录 / 损坏字节包（期望 0.0）**：PPT 与 Cross-office 均为 **1.00**；但 Document 仅 **0.88 / 0.88**（7 题残留正分：6 题因“未修改保护区”得 0.10、1 题因无占位符得 0.25）；Spreadsheet 仅 **0.45 / 0.43**（15/16 题因无害项残留 0.05–0.20 正分，另有 18 题因惩罚项落入 -0.20 至 -0.10 负分）。此外抽查 7 道修订 Excel 题验证“常量替换活公式”会将得分压降至 0.75–0.79。
- **240 样本盲审人工对齐实验（Human Audit）**：从 1,440 份静态模型输出中按模态×难度×自动分四区间（0 / (0,33] / (33,67] / (67,100]）分层抽样 240 份（每模态 60 份），每模态 3 名独立办公专家双盲按三档有序尺度（satisfied / partially / not）逐项打分并由第三人仲裁（480 份独立评分）：
  - 人工内部一致性极高：有序 Krippendorff's $\alpha$ 达 **0.969（PPT） / 0.994（Word） / 0.981（Excel） / 0.983（Cross-office）**；
  - 自动判分 vs 人工共识的 Score MAE（百分制）：**Excel 3.779 < Cross-office 7.393 < Word 8.501 < PPT 9.576**——**与上述白盒实现检查表现完全相反**！实证说明“程序化正负例自检”与“贴合人类业务判准”是正交维度，互不可替代。
- **任务包本身的分层人工审查（96 题，Appendix E）**：每模态按难度与上游来源分层抽取 24 题，由独立三人组双盲评估“指令无歧义、参考解正确完备、完全满足要求”（192 份独立评审，Krippendorff's $\alpha = 0.86$，双人一致率 92/96），检出 10 Flag + 2 Reject（7 题指令歧义、5 题参考解漏要求），全部修订复验后才放行。

## 3. 任务/环境与数据构造机制（Builder 视角）

- **11 个公开来源的深度重构（Source-Grounded Adaptation）**：
  - 来源覆盖 PPTArena(31)、OfficeBench(61)、AutomationBench(50)、OmegaUse-OfficeVal(32)、SpreadsheetBench-2(19)、Cowork-Bench(20)、Spreadsheet-RL(12)、TheAgentCompany(6)、Workspace-Bench-Lite(4)、llm-docx-editing(3)、FORTE(2)。
  - 并非简单搬运 Prompt，而是逐题执行五步改造：冻结输入文件并记录哈希与上游 Commit（`metadata/provenance.json`）、将隐式请求显式化为可验证交付契约、去网络/应用易变状态、AI 辅助生成后经人工逐项核验参考解与原子 Rubric、并重构或加固上游过弱的判分器。
- **标准化 Harbor 0.21.0 任务包结构**：每题封装为独立目录（`instruction.md`, `task.toml`, `rubric.json`, `environment/Dockerfile`, `data/input_files/`, `solution/`, `tests/`, `metadata/`），并配 `validate-public-tasks`、`freeze_benchmark_release.py --check`（校验内容锁、分区与泄漏组）及 JSONL 流式清单；运行时 Agent 仅可见指令与输入目录，参考解与 Judge 内部严格隔离。
- **双轨结构分类 + 共享探针难度标定（Empirical Difficulty Calibration）**：
  - 结构分类（S1–S4 / D1–D4 / X1–X4 / C1–C4）刻画工作流复杂度（不以页数/行数论难度），仅作边界平局裁决；
  - 难度等级由冻结校准面板（Sonnet 5 × Claude Code / OpenCode / OpenHands 三 Harness）实测平均分 $\bar{r}_i$ 排序，按预承诺的 **20/30/30/20** 分位强制划分为每模态 **12 Easy / 18 Medium / 18 Hard / 12 Expert**（全库 48/72/72/48），并以未参与标定的 GLM 5.3 四 Harness 验证跨模型单调迁移性（唯一倒挂出现在 Document Hard–Expert 边界，原因正是 20/60 题在标定面板全得 0 分被迫按平局规则硬切）。

## 4. 关键实验结论与局限 / 边界

- **静态评测（Table 3，240 题，100×mean reward）**：
  - 最佳静态配置为 **GLM 5.3 + Claude Code**（Overall **42.25**，PPT 49.16 / Word 42.48 / Excel 46.76 / Cross-office **30.62**）；Sonnet 5 下最佳为 MSA（38.08），OpenHands（36.73），Claude Code（33.85），OpenCode（32.47）。所有配置在 Cross-office 均显著低于单模态；48 题 Expert 切片上五款前沿模型（含 GPT6 Astra、Kimi K3 等）在 Cross-office 仅得 **3.54–6.06**。
  - 同一模型换 Harness 波动极大（GLM 5.3 从 Claude Code 的 42.25 暴跌至 OpenHands 的 22.21，且 OpenHands/OpenCode 交付缺失率飙升至 56.3%/55.2%），说明 Harness 工程与模型能力高度耦合。
- **Harness 递归自进化与跨模态迁移（Table 4，GLM 5.3 + MSA $H_0$，120 题 Final）**：
  - **Frozen $H_0$**：Selection 47.44，Final ID 45.83，Final OOD Cross-office 28.68，All 37.25（单次复跑噪声尺度为 0.37 分）；
  - **ACE**（仅更新 `playbook.md` 至 72 条规则 / 48.9 KB，更新消耗 **2.75M** tokens）：Selection **+7.55**，Final ID **+4.90**，但 Cross-office 仅 **+0.03**（落在噪声内），All +2.46；
  - **AHE**（修改 `agent.py`/`environment.py`/`systemprompt.md`，更新消耗 **12.66M** tokens，为 ACE 的 4.6 倍）：Selection **-7.03**，Final ID **+2.64**，Cross-office **-1.72**，All +0.46。
- **失败根因解剖（Table 6 & Appendix H）**：
  - 静态与演化全线最大错误源是**事实/计算错误**（占比 15.4%–55.8%），其次为**原生结构损坏**（5.0%–22.1%，如丢活公式、图像裁剪残留促销水印）与**交付文件缺失**。
  - AHE 负迁移的直接工程元凶：其新增的完成检测代码对列表型消息调用 `content.split("\n")` 触发 `AttributeError`，导致 **31/120（25.8%，含 17 道 Cross-office）** 次运行直接崩溃（崩溃样本均分仅 6.04、Cross-office 0.45）；而在未崩溃的 89 次洁净子集上，事后诊断显示 AHE 反而比 $H_0$ 高 **+6.41**（ID +7.84 / OOD +4.87）！但该事后诊断仅作归因，不代表修复后成绩。
  - 此外 ACE 的 72 条 Playbook 规则中甚至出现针对判分器文本抽取机制的“在表格和文本框双写关键数字”技巧，已触及轻度 Specification Gaming 边缘。
- **局限与边界**：
  1. 全离线沙箱文件评测，不包含真实在线协作应用状态与外网交互；
  2. 多数配置每题仅跑 1 次，缺乏跨重复种子与泄漏组聚类的置信区间；
  3. 电子表格与文档判分器在空/损坏输出上尚未完全收敛到 0 分（惩罚项与未修改保护区奖励并存），且 Document Expert 存在 20 题全 0 地板效应。

## 5. 对 AutoBench 双知识库的定向拆解

### 对 Judge KB 的可迁移资产
- **“白盒三联测 × 盲审人工 MAE”双轴校准范式（`rule-based-quality` + `calibration`）**：EvoCowork 用硬数据证明“Ref=1/Empty=0/Corrupt=0 全过”并不等于“与人类评分一致”（PPT 白盒 1.00 但 MAE 9.58；Excel 白盒 0.43 但 MAE 3.78）。AutoBench Judge KB 必须把**实现健壮性检查（防负例给分/负分偏移）**与**分层盲审对齐度检查（含零分带分层采样 + 三人仲裁 Krippendorff's $\alpha$）**列为两条独立必检项。
- **原生可编辑性与反静态化核验（`rubric` / `rule-based-quality`）**：针对 Office 交付物明确查验“活公式不被常量替换（实测可扣减 21%–25% 分值）、保护区不被误改、嵌入图片无多余遮挡、多文件汇总口径一致”，且基建/VLM 故障绝不计入 Agent 0 分。
- **防 Playbook 钻空子审计（`rule-based-quality`）**：ACE 演化出的“同时往表格和文本框冗余写数字以迎合文本抽取器”警示 Judge KB：需要检查是否存在“靠冗余堆砌或格式双写刷高抽取命中率”的 Rubric 漏洞。

### 对 Builder KB 的可迁移资产
- **按泄漏连通分量（Leakage Group）强制分区（`probe-filtering` / `task-framing`）**：共享源文档、模板或近重复工作流的题目必须锁死在同一 Split（Feedback / Selection / Final），避免构造或演化过程中隐性数据泄漏。
- **上游迁移五件套与资产锁定（`env-runtime` / `ground-truth`）**：复用开源题源时，必须沉淀 `provenance.json`（精确 Commit、许可、哈希）、独立 `Dockerfile`、显式输出契约、重构判分器与 `freeze_benchmark_release` 不可变锁。
- **探针标定警惕“零分平局地板效应”（`difficulty-scaling` / `probe-filtering`）**：预承诺分位（20/30/30/20）依赖标定面板具有区分度；若某子集大量题目被标定面板打成 0 分（如 Document 20/60 题），Hard/Expert 分界会退化为随机平局切分并在新模型上发生单调性倒挂——提示 Builder 必须通过更强/更多样化探针消除地板平局。

### 对 Auto-Research 闭环的启示
- **必须设置 OOD 协同保留集以防“单维过拟合假进步”**：在 AutoBench 生产期演化 `Builder KB` 或 Agent Harness 时，不能只看单一验证集或总平均分，必须拆开报告“域内泛化（ID）”与“跨组件协同迁移（OOD）”。
- **代码级自进化必须前置回归单元测试与异常容错门禁**：AHE 花费 4.6 倍更新 Token 却因一个未测边界类型（`list` vs `str`）的 `AttributeError` 导致 25.8% 运行崩溃、拖垮全盘收益；Auto-Research 任何涉及代码/Prompt 逻辑改动的棘轮更新，入库前必须过异构消息格式与错误恢复烟雾测试，否则宁可回退到低风险的规则层（Playbook）更新。
- **Selection 分与 Final 分可能反向背离**：小规模验证集（30 题）噪声会导致像 AHE 这样在 Selection 跌 -7.03 而在 Final 微涨 +0.46 的选型失真，提示棘轮判定需结合噪声尺度测量与崩溃归因诊断。

## 6. 原始资料与溯源

- 论文：[arXiv:2610.14828 — EvoCowork: A Benchmark for Real-World Office Tasks](https://arxiv.org/abs/2610.14828)
- 代码仓库：[DeepThinkingZhouLiu/cowork-evolution-benchmark](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)（Release `cowork-evo-240-v0.5`）
- 原始收集表溯源：
  - [`Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md`](../../Benchmark-Collection/07-Cowork-和多轮交互-Benchmark.md)
  - [`Benchmark-Collection/14-Office-Task-Benchmark.md`](../../Benchmark-Collection/14-Office-Task-Benchmark.md)
